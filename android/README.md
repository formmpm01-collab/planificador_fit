# APK privado de pruebas

Este proyecto genera un APK de depuración que solo carga una dirección local que introduces en el primer arranque. No contiene datos, cuentas, claves ni un servidor remoto.

## Prueba privada recomendada: USB

1. Activa **Depuración USB** en el teléfono y conéctalo al ordenador.
2. Ejecuta FitLife en el ordenador en `127.0.0.1:8000`.
3. Redirige el puerto con `adb reverse tcp:8000 tcp:8000`.
4. Instala `dist/FitLife-privada-debug.apk` y escribe `http://127.0.0.1:8000` en el primer arranque.

La comunicación queda dentro del cable USB. No se expone a la Wi-Fi ni a Internet.

## Alternativa: Wi-Fi privada

1. Ejecuta `.venv/bin/python scripts/run_private_mobile.py` en el ordenador.
2. Conecta móvil y ordenador a la misma Wi-Fi privada.
3. Instala `dist/FitLife-privada-debug.apk` y escribe la dirección mostrada por el lanzador.

El APK permite HTTP exclusivamente para esta prueba dentro de tu Wi-Fi. No lo distribuyas ni lo uses fuera de una red de confianza.
