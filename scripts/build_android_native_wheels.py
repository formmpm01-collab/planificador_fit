"""Build the pinned native dependencies for Android arm64, isolated from desktop Python.

Requires the toolchain described in mobile-release/android-native/README.md.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tarfile
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
PACKAGES = {
    "argon2-cffi-bindings": "26.1.0",
    "cffi": "2.1.1",
    "greenlet": "3.5.6",
    "pydantic-core": "2.50.4",
    "cryptography": "50.0.2",
}


def fetch_source(base, name, version):
    with urllib.request.urlopen(f"https://pypi.org/pypi/{name}/{version}/json", timeout=30) as response:  # nosec B310
        metadata = json.load(response)
    source = next(row for row in metadata["urls"] if row["packagetype"] == "sdist")
    if not source["url"].startswith("https://files.pythonhosted.org/"):
        raise ValueError("Unexpected source host")
    with urllib.request.urlopen(source["url"], timeout=60) as response:  # nosec B310
        content = response.read()
    checksum = hashlib.sha256(content).hexdigest()
    if checksum != source["digests"]["sha256"]:
        raise ValueError("Source checksum mismatch")
    directory = base / "sources"
    directory.mkdir(parents=True, exist_ok=True)
    archive_path = directory / source["filename"]
    archive_path.write_bytes(content)
    source_dir = directory / source["filename"].removesuffix(".tar.gz")
    if not source_dir.exists():
        with tarfile.open(archive_path) as archive:
            archive.extractall(directory, filter="data")
    # Android CPython requires explicit linkage; do not change any Argon2 algorithm code.
    if name == "argon2-cffi-bindings":
        project = source_dir / "pyproject.toml"
        project.write_text(project.read_text().replace('wheel.py-api = "cp310"', 'wheel.py-api = ""'))
        cmake = source_dir / "CMakeLists.txt"
        marker = "# FitLife Android interpreter linkage"
        if marker not in cmake.read_text():
            cmake.write_text(
                cmake.read_text() + "\n" + marker + "\n"
                'if(CMAKE_CROSSCOMPILING AND CMAKE_SYSTEM_PROCESSOR STREQUAL "aarch64")\n'
                "  target_link_libraries(_ffi PRIVATE python3.14)\nendif()\n"
            )
    return source_dir, checksum


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("packages", nargs="*", choices=list(PACKAGES), default=list(PACKAGES))
    args = parser.parse_args()
    base = ROOT / ".cache/android-native"
    tools = ROOT / ".cache/android-tools"
    venv = ROOT / ".cache/android-wheels-venv"
    java = sorted(tools.glob("jdk-*/Contents/Home"))
    required = [
        venv / "bin/python",
        base / "sdk/cmdline-tools/latest/bin/sdkmanager",
        base / "native-prefix/lib/pkgconfig/libffi.pc",
        base / "target-python/prefix/include/python3.14/Python.h",
        base / "cargo/bin/cargo",
    ]
    if not java or any(not path.exists() for path in required):
        raise SystemExit(
            "Falta preparar la toolchain aislada. Consulta mobile-release/android-native/README.md."
        )
    env = {
        key: value for key, value in os.environ.items() if key in ("PATH", "HOME", "TMPDIR", "LANG", "LC_ALL")
    }
    env.update(
        JAVA_HOME=str(java[-1]),
        ANDROID_HOME=str(base / "sdk"),
        CIBW_CACHE_PATH=str(base / "cache"),
        CIBW_BUILD="cp314-android_arm64_v8a",
        CIBW_TEST_SKIP="*",
        CIBW_BUILD_VERBOSITY="0",
        RUSTUP_HOME=str(base / "rustup"),
        CARGO_HOME=str(base / "cargo"),
    )
    env["PATH"] = os.pathsep.join(
        [str(base / "cargo/bin"), str(venv / "bin"), str(java[-1] / "bin"), env.get("PATH", "")]
    )
    settings = f"PKG_CONFIG_PATH={base}/native-prefix/lib/pkgconfig OPENSSL_DIR={base}/target-python/prefix OPENSSL_NO_VENDOR=1 CFLAGS_aarch64_linux_android=-I{base}/target-python/prefix/include/python3.14"
    provenance = {}
    for name in args.packages:
        source, checksum = fetch_source(base, name, PACKAGES[name])
        env["CIBW_ENVIRONMENT_ANDROID"] = settings
        if name == "cryptography":
            env["CIBW_ENVIRONMENT_ANDROID"] += (
                f' RUSTFLAGS="-L native={base}/target-python/prefix/lib -l dylib=python3.14"'
            )
        subprocess.run(
            [
                str(venv / "bin/python"),
                "-m",
                "cibuildwheel",
                "--platform",
                "android",
                "--output-dir",
                str(base / "wheels"),
                str(source),
            ],
            env=env,
            check=True,
        )
        provenance[name] = {"version": PACKAGES[name], "sdist_sha256": checksum}
    wheels = {
        path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in (base / "wheels").glob("*.whl")
    }
    (base / "wheel-provenance.json").write_text(
        json.dumps({"sources": provenance, "wheels": wheels}, indent=2)
    )


if __name__ == "__main__":
    main()
