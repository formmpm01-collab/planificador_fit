"""Use the owner's existing local signing key; never create or upload one implicitly."""

from pathlib import Path
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    folder = ROOT / ".private/android-signing"
    if not (folder / "fitlife-private.jks").is_file() or not (folder / "password").is_file():
        raise SystemExit(
            "Falta la firma privada local. Restaurarla desde una copia segura; no sustituirla por otra clave."
        )
    password = (folder / "password").read_text()
    env = {
        **os.environ,
        "FITLIFE_ANDROID_KEYSTORE": str(folder / "fitlife-private.jks"),
        "FITLIFE_ANDROID_STORE_PASSWORD": password,
        "FITLIFE_ANDROID_KEY_ALIAS": "fitlife-private",
        "FITLIFE_ANDROID_KEY_PASSWORD": password,
    }
    subprocess.run(
        [sys.executable, str(ROOT / "scripts/build_android_offline.py"), "--release"],
        cwd=ROOT,
        env=env,
        check=True,
    )


if __name__ == "__main__":
    main()
