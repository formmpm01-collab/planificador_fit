# APK privado de pruebas

Este proyecto genera un APK de depuración que solo carga una dirección local que introduces en el primer arranque. No contiene datos, cuentas, claves ni un servidor remoto.

1. Ejecuta `.venv/bin/python scripts/run_private_mobile.py` en el ordenador.
2. Conecta móvil y ordenador a la misma Wi-Fi privada.
3. Instala `dist/FitLife-privada-debug.apk` y escribe la dirección mostrada por el lanzador.

El APK permite HTTP exclusivamente para esta prueba dentro de tu Wi-Fi. No lo distribuyas ni lo uses fuera de una red de confianza.
