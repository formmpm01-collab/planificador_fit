# FitLife 1.2.0 — validación del 06/12/2026

Se incorporan dos servicios externos opcionales en Hoy: previsión Open-Meteo y asistente general Groq con cinco respuestas por cuenta e instalación. [Uso, contratos y privacidad](INTEGRACIONES_EXTERNAS.md). Backend Python 3.14; no se añade Node.js ni un SDK de IA. La versión Python/API y las versiones móviles se unifican en 1.2.0; Android código 10.

## Revisión posterior de escritorio con cinco perfiles

La [aceptación del 06/12](PRUEBAS_ESCRITORIO_20261206.md) amplía las pruebas a 236 casos, 87,07 % Python y 107 casos repetidos en PostgreSQL, sin cambiar el código del producto. Se comprueba el ejecutable macOS con los cinco escenarios y su persistencia. Se corrige la distribución Git de copias cifradas para impedir CRLF en Windows, con regresión de checkout. Android e iOS se validarán después. Las cifras siguientes corresponden a la primera compilación 1.2.0 y sus evidencias originales.

## Pruebas compartidas

- **224/224 casos pasan**, ninguno omitido: 48 unitarios, 59 de componentes, 102 de integración, cuatro de sistema y 11 E2E.
- Cobertura Python **86,60 %**: 2.765 de 3.193 líneas. No mide todo el JavaScript ni el código nativo.
- **102/102 casos de integración pasan también en PostgreSQL 17**, en una base desechable. No se suman otra vez al total.
- Migraciones SQLite y PostgreSQL desde vacío y actualización desde `fb832107a941` hasta `a120e6d9c401`, conservando una cuenta ficticia; `alembic check` sin diferencias.
- Ruff, reglas adicionales de complejidad/mantenibilidad, Bandit y pip-audit pasan. Se actualiza filelock de herramientas a 4.3.3 por avisos de seguridad. No se presenta como certificación OWASP.
- Smoke Playwright compartido: módulos de gestión, escritorio/móvil, ambos temas, tamaños y teclado. Los nuevos E2E verifican acción manual, consentimiento, cuota y respuesta escapada.
- Mutación acotada: cinco variantes de la regla de volumen detectadas por aserciones; no es un resultado global de mutación.

Las pruebas de servicios usan proveedores simulados, incluyen carrera concurrente por la última plaza, aislamiento, idempotencia, cifrado, errores y datos externos inválidos. Las nuevas funciones comenzaron con pruebas fallidas antes de implementarse; esto no acredita TDD histórico de todo el producto.

## Plataformas y alcance real

| Plataforma | Compilación y recorrido | Pendiente |
|---|---|---|
| Escritorio macOS | `dist/FitLife.app` reconstruida. Registro, vault, persistencia tras reiniciar, recuperación y borrado con directorio temporal. Nueva cuota de asistente y Open-Meteo real comprobados desde el backend del ejecutable | Respuesta real Groq, aceptación visual completa de las nuevas pantallas en ventana nativa, Windows y Linux |
| Android | APK/AAB release 1.2.0 código 10, misma firma. APK debug probado en WebView real: registro, nuevas pantallas, importación de rutinas/dietas con SAF, copias, avisos en segundo plano, reinicio, recuperación y borrado. Release instalada sobre 1.1.1 sin desinstalar: cuenta y tarea conservadas; no debuggable | Teléfono físico, respuesta real Groq y aceptación física integral |
| iOS | App de simulador ARM64 reconstruida e instalada sobre la anterior en QA. Backend: 14 recursos, cálculos, Excel, copias, reinicio, recuperación y borrado. Consulta Open-Meteo real y cuota nueva verificadas. ZIP de fuentes regenerado | Nueva UI nativa completa, respuesta real Groq, documentos/avisos integrales, compilación/firma de dispositivo y prueba en iPhone físico |

Un navegador en tamaño móvil no sustituye al contenedor. Android se comprobó en un emulador nuevo aislado; iOS en simulador QA. No se han modificado datos personales de un teléfono. No hay IPA firmado instalable ni publicación en tiendas. El ZIP de simulador no se instala en un iPhone.

## Correspondencia de fuentes y binarios

[Manifest con hashes, informes y límites](tfm/evidencias/release-1.2.0/manifest.json).

Se extrae `assets/backend.zip` del APK firmado y se compara con `_backend.zip` de la app iOS compilada: son idénticos. Sus 97 entradas coinciden con los archivos actuales del repositorio. También coinciden el nuevo JavaScript, el service worker y la migración incluidos en el paquete macOS. El registro identifica por separado el APK debug probado, la release actualizada y el ejecutable de cada plataforma; sus pruebas no se intercambian.

La firma APK se verifica con apksigner. Certificado SHA-256: `6d6c5c42c6b08fde7aba5506a050f6beccd5cf98efe750513133af7963b0dd6d`, conservado respecto a la entrega anterior. Contraseñas/llaves permanecen fuera de Git y del APK.

## Límites operativos y académicos

No se ha proporcionado una clave de Groq: no se acredita una respuesta real, el acceso efectivo al modelo ni la cuota del proyecto del usuario. Activarlo desde Hoy con una clave del plan gratuito y revisar las condiciones del proveedor. Una reserva de IA interrumpida por cierre del proceso puede quedar pendiente; ver el contrato de reintentos antes de intentar repetirla.

Docker no está instalado: se elimina el scheduler obsoleto de Compose local, pero no se acredita su ejecución. No se acredita una ejecución remota de GitHub Actions ni se han publicado estos cambios. La base personal local no se ha migrado durante las pruebas: al actualizar un servidor, hacer copia, aplicar Alembic y reiniciar.

La presentación académica mantiene su alcance anterior. Esta ampliación técnica y el README deben utilizarse para explicar los servicios externos al preparar la defensa. Las evidencias de noviembre se conservan como históricas; no identifican los nuevos binarios.
