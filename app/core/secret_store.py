"""OS-protected credentials. Fail closed; never fall back to plaintext storage."""
import base64
import ctypes
import hashlib
import json
import os
from pathlib import Path
import shutil
# Fixed libsecret argv; no shell; credentials use stdin, never command-line arguments.
import subprocess  # nosec B404
import sys


class AppleStore:
    """Generic-password items in macOS/iOS Keychain, without subprocess arguments."""
    def __init__(self):
        self.cf = ctypes.CDLL('/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation')
        self.sec = ctypes.CDLL('/System/Library/Frameworks/Security.framework/Security')
        p = ctypes.c_void_p
        self.cf.CFStringCreateWithCString.argtypes = [p, ctypes.c_char_p, ctypes.c_uint32]
        self.cf.CFStringCreateWithCString.restype = p
        self.cf.CFDataCreate.argtypes = [p, ctypes.c_char_p, ctypes.c_long]
        self.cf.CFDataCreate.restype = p
        self.cf.CFDictionaryCreate.argtypes = [p, ctypes.POINTER(p), ctypes.POINTER(p), ctypes.c_long, p, p]
        self.cf.CFDictionaryCreate.restype = p
        self.cf.CFRelease.argtypes = [p]
        self.cf.CFDataGetLength.argtypes = [p]
        self.cf.CFDataGetLength.restype = ctypes.c_long
        self.cf.CFDataGetBytePtr.argtypes = [p]
        self.cf.CFDataGetBytePtr.restype = p
        self.sec.SecItemCopyMatching.argtypes = [p, ctypes.POINTER(p)]
        self.sec.SecItemAdd.argtypes = [p, p]
        self.sec.SecItemUpdate.argtypes = [p, p]

    def _constant(self, name):
        return ctypes.c_void_p.in_dll(self.sec, name).value

    def _query(self, identity, data=None, returning=False):
        cf, allocated = self.cf, []
        def string(value):
            item = cf.CFStringCreateWithCString(None, value.encode(), 0x08000100)
            allocated.append(item)
            return item
        pairs = [('kSecClass', self._constant('kSecClassGenericPassword')),
                 ('kSecAttrService', string('com.fitlife.personal')),
                 ('kSecAttrAccount', string(identity))]
        if returning:
            pairs.append(('kSecReturnData', ctypes.c_void_p.in_dll(cf, 'kCFBooleanTrue').value))
        if data is not None:
            blob = data.encode()
            value = cf.CFDataCreate(None, blob, len(blob))
            allocated.append(value)
            pairs += [('kSecValueData', value),
                      ('kSecAttrAccessible', self._constant('kSecAttrAccessibleWhenUnlockedThisDeviceOnly'))]
        p = ctypes.c_void_p
        keys, values = (p * len(pairs))(*[self._constant(k) for k, _ in pairs]), (p * len(pairs))(*[v for _, v in pairs])
        query = cf.CFDictionaryCreate(None, keys, values, len(pairs),
                                     ctypes.addressof(ctypes.c_char.in_dll(cf, 'kCFTypeDictionaryKeyCallBacks')),
                                     ctypes.addressof(ctypes.c_char.in_dll(cf, 'kCFTypeDictionaryValueCallBacks')))
        for item in allocated:
            cf.CFRelease(item)
        return query

    def get(self, identity):
        query, result = self._query(identity, returning=True), ctypes.c_void_p()
        try:
            status = self.sec.SecItemCopyMatching(query, ctypes.byref(result))
            if status == -25300:
                return None
            if status != 0:
                raise RuntimeError('No se pudo acceder al llavero del sistema')
            return ctypes.string_at(self.cf.CFDataGetBytePtr(result), self.cf.CFDataGetLength(result)).decode()
        finally:
            self.cf.CFRelease(query)
            if result.value:
                self.cf.CFRelease(result)

    def set(self, identity, value):
        # This method creates a new item only; overwriting keys is never implicit.
        query = self._query(identity, data=value)
        try:
            if self.sec.SecItemAdd(query, None) != 0:
                raise RuntimeError('No se pudieron conservar las claves en el llavero')
        finally:
            self.cf.CFRelease(query)


class WindowsStore:
    def __init__(self, directory):
        self.directory = Path(directory)

    def _crypt(self, data, decrypt=False):
        from ctypes import wintypes
        class Blob(ctypes.Structure):
            _fields_ = [('size', wintypes.DWORD), ('data', ctypes.POINTER(ctypes.c_char))]
        buffer = ctypes.create_string_buffer(data)
        source, target = Blob(len(data), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_char))), Blob()
        ctypes.windll.kernel32.LocalFree.argtypes = [ctypes.c_void_p]
        ctypes.windll.kernel32.LocalFree.restype = ctypes.c_void_p
        function = ctypes.windll.crypt32.CryptUnprotectData if decrypt else ctypes.windll.crypt32.CryptProtectData
        if not function(ctypes.byref(source), None, None, None, None, 1, ctypes.byref(target)):
            raise RuntimeError('No se pudo acceder a las claves protegidas por Windows')
        try:
            return ctypes.string_at(target.data, target.size)
        finally:
            ctypes.windll.kernel32.LocalFree(target.data)

    def get(self, identity):
        path = self.directory / (identity + '.dpapi')
        return self._crypt(path.read_bytes(), decrypt=True).decode() if path.exists() else None

    def set(self, identity, value):
        from app.database.vault import atomic_write
        atomic_write(self.directory / (identity + '.dpapi'), self._crypt(value.encode()))


class LinuxStore:
    def __init__(self):
        self.command = shutil.which('secret-tool')
        if not self.command:
            raise RuntimeError('Instala libsecret-tools y habilita un llavero Secret Service para abrir FitLife')

    def get(self, identity):
        result = subprocess.run([self.command, 'lookup', 'application', 'fitlife', 'identity', identity],
                                capture_output=True, timeout=15)  # nosec B603
        if result.returncode == 1:
            return None
        if result.returncode:
            raise RuntimeError('El llavero Secret Service no está disponible')
        return result.stdout.decode().rstrip('\n')

    def set(self, identity, value):
        result = subprocess.run([self.command, 'store', '--label=FitLife local keys', 'application', 'fitlife',
                                 'identity', identity], input=value.encode(), capture_output=True, timeout=15)  # nosec B603
        if result.returncode:
            raise RuntimeError('No se pudieron conservar las claves en Secret Service')


class AndroidStore:
    def __init__(self):
        from java import jclass
        self.native = jclass('com.fitlife.offline.NativeSecrets')

    def get(self, identity):
        value = self.native.load(identity)
        return str(value) if value is not None else None

    def set(self, identity, value):
        self.native.save(identity, value)


def default_store(directory):
    if sys.platform == 'android' or 'ANDROID_ROOT' in os.environ:
        return AndroidStore()
    if sys.platform in ('darwin', 'ios'):
        return AppleStore()
    if sys.platform == 'win32':
        return WindowsStore(directory)
    return LinuxStore()


def protected_settings(directory, legacy, store=None, identity=None):
    """Migrate plaintext keys once and verify the OS write before erasing legacy values."""
    store = store if store is not None else default_store(directory)
    identity = identity or hashlib.sha256(str(Path(directory).resolve()).encode()).hexdigest()
    stored = store.get(identity)
    if stored is not None:
        values = json.loads(stored)
        if legacy and values != legacy:
            raise ValueError('El llavero existente utiliza otras claves; no se sustituirá')
        return values, identity
    if legacy is None:
        raise RuntimeError('Faltan las claves del llavero; conserva la base y recupera una copia cifrada')
    # Validate before persisting anything to the OS.
    if len(legacy['secret_key']) < 32 or len(base64.urlsafe_b64decode(legacy['encryption_key'])) != 32:
        raise ValueError('Las claves locales no son válidas')
    store.set(identity, json.dumps(legacy))
    if store.get(identity) != json.dumps(legacy):
        raise RuntimeError('No se pudo verificar la conservación de las claves')
    return legacy, identity
