"""Origin-scoped iOS document export and local notifications. No remote telemetry."""
import base64
import binascii
from datetime import datetime, UTC
import json
import logging
from pathlib import Path
import re
from zoneinfo import ZoneInfo


def download_data(name, encoded):
    if not isinstance(name, str) or not re.fullmatch(r'[\w .()-]{1,160}', name) or name.startswith('.'):
        raise ValueError('Nombre de descarga no permitido')
    if not isinstance(encoded, str) or len(encoded) > 7 * 1024 * 1024:
        raise ValueError('La descarga supera el límite permitido')
    try:
        data = base64.b64decode(encoded, validate=True)
    except (ValueError, binascii.Error):
        raise ValueError('Descarga incorrecta') from None
    if len(data) > 5 * 1024 * 1024:
        raise ValueError('La descarga supera 5 MiB')
    return name, data


def install(application):
    # Lazy imports keep validation testable without UIKit and permit Toga Dummy QA.
    import ctypes
    from rubicon.objc import ObjCClass, ObjCProtocol, objc_method, objc_property, py_from_ns, Block, objc_id
    ctypes.CDLL('/System/Library/Frameworks/UserNotifications.framework/UserNotifications')
    NSObject = ObjCClass('NSObject')

    class FitLifeHostDelegate(NSObject, protocols=[ObjCProtocol('WKScriptMessageHandler'),
                                                  ObjCProtocol('UIDocumentPickerDelegate')]):
        owner = objc_property(object, weak=True)

        @objc_method
        def userContentController_didReceiveScriptMessage_(self, controller, message) -> None:
            if not self.owner:
                return
            origin = message.frameInfo.securityOrigin
            expected = self.owner.origin
            received = f'{origin.protocol}://{origin.host}:{origin.port}'
            if not message.frameInfo.isMainFrame or received != expected:
                return
            try:
                self.owner.handle(py_from_ns(message.body))
            except Exception as error:
                logging.getLogger('fitlife.native').warning(json.dumps({
                    'event':'native_operation_failed', 'exception_type':type(error).__name__}))

        @objc_method
        def documentPickerWasCancelled_(self, controller) -> None:
            if self.owner:
                self.owner.clean_exports()

        @objc_method
        def documentPicker_didPickDocumentsAtURLs_(self, controller, urls) -> None:
            if self.owner:
                self.owner.clean_exports()

    class Bridge:
        def __init__(self):
            self.origin = application.origin
            self.exports = Path(application.paths.cache) / 'private-exports'
            self.exports.mkdir(mode=0o700, parents=True, exist_ok=True)
            self.clean_exports()
            self.delegate = FitLifeHostDelegate.alloc().init()
            self.delegate.owner = self
            self.center = ObjCClass('UNUserNotificationCenter').currentNotificationCenter()
            self.pending_rows = []

        def clean_exports(self):
            for path in self.exports.iterdir():
                if path.is_file():
                    path.unlink(missing_ok=True)

        def handle(self, payload):
            if not isinstance(payload, dict):
                raise ValueError('Invalid native operation')
            action = payload.get('action')
            if action == 'download':
                name, data = download_data(payload.get('name'), payload.get('data'))
                path = self.exports / name
                path.write_bytes(data)
                path.chmod(0o600)
                ObjCClass('NSFileManager').defaultManager.setAttributes(
                    {'NSFileProtectionKey':'NSFileProtectionComplete'}, ofItemAtPath=str(path), error=None)
                url = ObjCClass('NSURL').fileURLWithPath(str(path))
                picker = ObjCClass('UIDocumentPickerViewController').alloc().initForExportingURLs([url], asCopy=True)
                picker.delegate = self.delegate
                application.main_window._impl.native.rootViewController.presentViewController(
                    picker, animated=True, completion=None)
            elif action == 'reminders':
                raw = payload.get('rows', '[]')
                if not isinstance(raw, str) or len(raw) > 1024 * 1024:
                    raise ValueError('Too many native reminders')
                rows = json.loads(raw)
                if not isinstance(rows, list) or len(rows) > 1000:
                    raise ValueError('Too many native reminders')
                self.pending_rows = rows
                self.sync()
            elif action == 'permission':
                def completed(granted: ctypes.c_bool, error: objc_id) -> None:
                    pass
                self.authorization_callback = Block(completed, None, ctypes.c_bool, objc_id)
                self.center.requestAuthorizationWithOptions(7, completionHandler=self.authorization_callback)

        def sync(self):
            self.center.removeAllPendingNotificationRequests()
            if not self.pending_rows:
                self.center.removeAllDeliveredNotifications()
            # iOS has a finite native pending queue. Keep the earliest 60 visible entries.
            ordered = sorted(self.pending_rows, key=lambda r: r.get('remind_at', ''))
            for row in ordered[:60]:
                self.schedule(row)

        def schedule(self, row):
            if not isinstance(row, dict) or not re.fullmatch(r'[\w:-]{1,160}', str(row.get('id',''))):
                raise ValueError('Invalid reminder')
            stamp = datetime.fromisoformat(row['remind_at'].replace('Z','+00:00'))
            if stamp.tzinfo is None:
                raise ValueError('Reminder requires an offset')
            repeat = row.get('repeat', 'none')
            if repeat not in ('none','daily','weekly'):
                raise ValueError('Invalid recurrence')
            if repeat == 'none' and stamp <= datetime.now(UTC):
                return
            zone = ZoneInfo(row.get('timezone','Europe/Madrid'))
            local = stamp.astimezone(zone)
            components = ObjCClass('NSDateComponents').alloc().init()
            components.timeZone = ObjCClass('NSTimeZone').timeZoneWithName(str(zone))
            components.hour, components.minute, components.second = local.hour, local.minute, local.second
            if repeat == 'weekly':
                components.weekday = (local.isoweekday() % 7) + 1
            if repeat == 'none':
                components.year, components.month, components.day = local.year, local.month, local.day
            content = ObjCClass('UNMutableNotificationContent').alloc().init()
            content.title = 'FitLife · Recordatorio'
            content.body = str(row.get('title','Recordatorio'))[:160]
            content.sound = ObjCClass('UNNotificationSound').defaultSound()
            trigger = ObjCClass('UNCalendarNotificationTrigger').triggerWithDateMatchingComponents(
                components, repeats=repeat != 'none')
            request = ObjCClass('UNNotificationRequest').requestWithIdentifier(
                str(row['id']), content=content, trigger=trigger)
            self.center.addNotificationRequest(request, withCompletionHandler=None)

    bridge = Bridge()
    controller = application.web._impl.native.configuration.userContentController
    controller.addScriptMessageHandler(bridge.delegate, name='fitlife')
    shim = '''(() => { const send = payload => window.webkit.messageHandlers.fitlife.postMessage(payload);
      window.FitLifeDocuments = {
        saveDownload: (name,type,data) => send({action:'download',name,data}),
        syncReminders: rows => send({action:'reminders',rows}),
        requestNotifications: () => send({action:'permission'})
      }; })();'''
    source = shim + '\n' + Path(__file__).with_name('_host.js').read_text()
    script = ObjCClass('WKUserScript').alloc().initWithSource(source, injectionTime=0, forMainFrameOnly=True)
    controller.addUserScript(script)
    return bridge
