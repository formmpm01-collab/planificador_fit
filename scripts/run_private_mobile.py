"""Run FitLife only on the local Wi-Fi network for the private Android test APK."""

import os
import socket

import uvicorn


def local_address() -> str:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        probe.connect(("192.0.2.1", 80))
        return probe.getsockname()[0]


def main() -> None:
    address = local_address()
    os.environ["PUBLIC_URL"] = f"http://{address}:8000"
    os.environ["APP_ENV"] = "development"
    os.environ["COOKIE_SECURE"] = "false"
    print(f"FitLife privada disponible en http://{address}:8000")
    print("Solo es accesible desde la misma red Wi-Fi. Pulsa Ctrl+C para detenerla.")
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=False)


if __name__ == "__main__":
    main()
