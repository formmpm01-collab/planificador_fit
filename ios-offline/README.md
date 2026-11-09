# FitLife autónomo para iOS — preparación, no entrega final

El contenedor Toga/Briefcase abre la SPA en un WebView y arranca el mismo Python 3.14/FastAPI/SQLite del experimento Android. `scripts/stage_ios.py` copia el adaptador compartido y genera un paquete limpio de código y dependencias con los mismos pins del escritorio, excluyendo PostgreSQL. No contiene usuarios, datos, claves ni `.env`.

## Entorno aislado

Instalar Xcode completo con SDK/simuladores iOS, aceptar su licencia y seleccionar esa instalación. Crear un entorno Python 3.14 independiente (no reutilizar ni modificar `.venv` de escritorio), instalar Briefcase y registrar su versión exacta en la evidencia de compilación. Confirmar soporte Python 3.14 en la versión utilizada. El proyecto incluye Toga iOS 0.5.7; sus wheels y las de pydantic-core/argon2/cryptography/cffi/greenlet deben estar disponibles o compilarse específicamente para iOS. No degradar versiones ni eliminar validaciones para conseguir la compilación.

```sh
# Ejecutar con el Python del entorno móvil que tenga Briefcase instalado:
python scripts/build_ios_offline.py
```

Esto prepara y construye un proyecto Xcode; **no genera un IPA firmado automáticamente**. Si falta Xcode, se detiene. El dominio example.invalid del template es un marcador: sustituir metadatos, bundle ID y propietario antes de cualquier distribución. No usar esa URL como enlace de soporte ni política de privacidad.

## Firma y pruebas privadas

Abrir el proyecto generado, seleccionar un equipo de desarrollo propio y un identificador disponible. Mantener certificados, perfiles y credenciales en Keychain o en el almacén de secretos de CI, nunca en Git. Ejecutar primero en simulador y luego dispositivo físico, generar Archive y exportar el IPA para el método de distribución elegido. TestFlight o distribución Ad Hoc requieren la configuración Apple correspondiente; un IPA no se instala universalmente como un APK. No subir nada a App Store Connect sin autorización explícita.

## Bloqueos conocidos antes de una versión final

- No se ha compilado ni ejecutado esta interfaz Toga en iOS. La prueba del adaptador Python en macOS no valida WebKit, ATS, ciclo de vida ni paquetes binarios iOS.
- Implementar/verificar selección y descarga de documentos (Excel y copias cifradas), permisos mínimos y navegación. No prometer que la importación/exportación web funcione dentro de este shell inicial.
- Implementar las notificaciones locales nativas y su cancelación/reprogramación al editar, cerrar sesión y cambiar de zona horaria. El aviso web sigue necesitando la vista abierta.
- Añadir la política de privacidad definitiva, PrivacyInfo.xcprivacy y declaraciones de APIs de motivos obligatorios tras inventariar las APIs del shell y todas sus dependencias. No inventar motivos ni declaraciones sin analizar el binario. Declarar correctamente el uso de cifrado.
- Revisar eliminación de la cuenta/datos locales, protección de archivos y exclusión de copias del sistema. El runtime actual usa almacenamiento local de Toga; la configuración de protección y backup iOS aún no está verificada.
- Probar migraciones, cierre forzoso, llamadas/interrupciones, audio, VoiceOver, tamaños de texto, teclado, rotación, modo avión, reinstalación y actualización firmada conservando datos. No descargar código Python ejecutable tras instalar.

Seguir `mobile-release/README.md`. Estado actual: **NO APTO PARA DISTRIBUCIÓN FINAL**.
