# FitLife 1.4.1 — aviso de compra pendiente

08/12/2026. Android código 15. Cambios locales, sin push ni publicación. [Hashes y evidencias](tfm/evidencias/release-1.4.1/manifest.json).

En Hoy aparece un aviso destacado y no modal cuando el resumen de la cuenta indica artículos pendientes de compra. Muestra el número, singular/plural y «Ver mi compra». Se puede cerrar sin modificar la cesta y no insiste al cambiar de sección durante esa apertura. Recargar o iniciar otra sesión vuelve a comprobarlo. Si la lista no tiene pendientes, el aviso no aparece. No muestra artículos ya comprados ni datos de otras cuentas.

El cierre se conserva únicamente en memoria y se limpia al salir o caducar la sesión; no se guardan contenidos de cesta ni identificadores en almacenamiento web. El aviso no solicita permisos, no bloquea la navegación ni promete notificaciones con la aplicación cerrada. Es accesible con teclado, región de estado anunciada de forma no urgente, controles táctiles de al menos 44 px y colores coherentes con ambos temas.

No cambia el esquema ni añade endpoints. Usa `shopping.pending_count` del resumen autenticado existente; se conservan permisos y aislamiento. El módulo JS, CSS y los recursos versionados son comunes a las tres plataformas.

## Validación

Las pruebas se añadieron primero y fallaron antes de implementar el aviso. Cubren vacío, singular, plural, acceso a Compra y cierre sin reaparición al navegar; móvil/escritorio y ambos temas. Se conserva la suite funcional completa, el browser smoke, Ruff, C901, Bandit y pip-audit. Pasan **266 pruebas**, con **87,21 %** de cobertura Python, y el browser smoke completo. Ruff/C901/Bandit pasan; pip-audit no detecta vulnerabilidades conocidas en los requisitos fijados en la fecha de revisión. Los resultados finales están en el manifest.

| Plataforma | Entrega y comprobación | Límites |
|---|---|---|
| Escritorio | macOS recompilado; aviso con datos ficticios contra el backend empaquetado, 320/390/1440 px y ambos temas. Servidor local preparado como 1.4.1 | No acredita compilación o aceptación nativa Windows/Linux ni todos los recorridos pywebview |
| Android | APK/AAB 1.4.1 código 15 con firma e identificador conservados; actualización release y WebView debug se verifican por binario | Dispositivo físico pendiente |
| iOS | Simulador ARM64 reconstruido desde las mismas fuentes; operaciones del backend comprobadas como actualización | Controlador CUA no expone Simulator: la interacción nativa completa sigue pendiente. Firma Apple válida e iPhone físico pendientes; no hay IPA instalable |

Archivos locales, excluidos de Git:

- `dist/FitLife-Android-1.4.1.apk`: Android ARM64 firmado; actualizar sin desinstalar y con firma compatible.
- `dist/FitLife-Android-1.4.1.aab`: publicación, no instalación directa.
- `dist/ios-simulator/FitLife-iOS-1.4.1-simulador.zip`: solo simulador.
- `dist/ios-source/FitLife-iOS-source.zip`: fuentes, no instalador.
- `dist/FitLife.app`: ejecutable macOS.

No se han modificado los registros del perfil local ni incluido datos de usuarios en los instaladores. Las pruebas nativas usan cuentas ficticias. GitHub Actions remoto no se ha ejecutado. La revisión de navegador móvil no sustituye la aceptación nativa ni los controles estáticos certifican ausencia de vulnerabilidades.


### Carrera de navegación corregida

La validación Android detectó que una respuesta antigua de Agenda podía sobrescribir la colección usada por Nutrición durante una navegación rápida. No se perdían datos de la base. Se añadió una prueba con respuestas retrasadas (falló antes de corregir), y cada cargador de página comprueba ahora la generación de render antes de publicar registros. Se regeneraron los tres paquetes después de la corrección.
