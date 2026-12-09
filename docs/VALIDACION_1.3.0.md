# FitLife 1.3.0 — AEMET y ubicación

Validación del 07/12/2026. Android código 12. Cambios locales, sin commit, push ni publicación. [Manifest con SHA-256](tfm/evidencias/release-1.3.0/manifest.json).

## Comportamiento

- Tarjeta meteorológica permanente al principio de Hoy, antes de progreso y configuración inicial. Diseño azul/índigo con stickers SVG locales, máxima/mínima, temperatura prevista, cinco días y atribución AEMET. Son predicciones, no observaciones actuales.
- Alta con municipio opcional: permiso de ubicación mediante botón o búsqueda manual entre 8.124 municipios. Denegar GPS no bloquea la cuenta. Las cuentas existentes pueden elegir, cambiar o quitar su municipio desde la tarjeta.
- Solo se guarda el código municipal. IGN recibe coordenadas aproximadas exclusivamente tras petición del usuario; no se guardan coordenadas ni direcciones. AEMET recibe código municipal. Consulta automática al entrar en Hoy después de elegir municipio; actualización manual disponible.
- XML público oficial sin clave API; caché limitada, fecha de elaboración y fallo controlado. Sin Internet se mantiene disponible la gestión personal.

## Pruebas compartidas y seguridad

248 pruebas pasan; cobertura Python 87,13 %. Integración repetida en PostgreSQL desechable: 113 pasan. Migración `b130f6e8d502` desde vacío y revisión previa, conservando una cuenta, en SQLite y PostgreSQL; `alembic check` sin diferencias. Se ha migrado la base local tras copia privada y el servidor local responde como 1.3.0.

Regresiones: DTD/entidades XML y variantes UTF-16 rechazadas; valores/fechas/municipios inválidos; aislamiento por cuenta, conflicto If-Match, quitar selección, permiso GPS y denegación con búsqueda manual, coordenadas aproximadas sin persistir, proveedor caído, caché y cambio de día local. Los proveedores de CI se simulan; no requieren claves.

Ruff, complejidad C901 y Bandit pasan. pip-audit no encuentra vulnerabilidades conocidas en los requisitos fijados en la fecha de revisión. Estos controles no certifican ausencia de vulnerabilidades ni sustituyen una auditoría independiente. HTTPS fijo, TLS validado, sin redirecciones, tiempos/tamaños acotados, defusedxml y claves fuera de paquetes.

Browser smoke completo pasa: CRUD, hábitos, metas, favoritos, copia semanal, compras, Excel, agenda, backups, recuperación y cambio de contraseña; móvil/teclado/temas. La tarjeta nueva se ha comprobado entre 320 y 1920 px, ambos temas, sin desbordamiento horizontal. La consulta real AEMET respondió 200 desde macOS e iOS simulador.

## Estado por plataforma

| Plataforma | Construcción y validación | Pendiente |
|---|---|---|
| Escritorio | macOS `dist/FitLife.app` reconstruida. Backend empaquetado con vault temporal, alta con municipio y AEMET real, tarjeta en Chromium conectado al ejecutable y ambos temas. Servidor local 1.3.0 arrancado | Interacción completa de ventana pywebview, permiso GPS real, compilación y aceptación Windows/Linux |
| Android | APK/AAB 1.3.0 código 12 firmados con clave existente. Actualización 1.2.1→1.3.0 en emulador conservando cuenta/tarea y municipio tras reinicio. WebView debug con alta manual, tarjeta y recorridos nativos: descarga, importación de rutina/dieta con SAF, backup cifrado y notificación en segundo plano ([informe](tfm/evidencias/release-1.3.0/android-smoke.json)) | Dispositivo físico y aceptación del permiso de ubicación del SO |
| iOS | App ARM64 de simulador reconstruida e instalada como actualización; backend, CRUD, Excel, backup, recuperación, persistencia y AEMET real probados. Fuentes preparadas con permiso de ubicación en uso | Interfaz nativa completa, permiso GPS, Document Picker/avisos físicos y firma Apple válida. No hay IPA instalable en iPhone |

Los backends empaquetados Android e iOS son idénticos y las 103 entradas coinciden con las fuentes. Se verificaron también SPA/catálogo/migración del ejecutable macOS. Hash del backend: `ecad44fb0e8d59ad961594878b16987b3dc8f6244a5ad9c2c4bace1eb1a2532b`. Las fuentes y una app de simulador no son un instalador para iPhone.

El WebView Android mostró el diálogo nativo de ubicación aproximada; denegar el permiso permitió registrar la cuenta buscando Madrid a mano. Se verificaron municipio persistido, tarjeta visible y ausencia de desbordamiento ([informe](tfm/evidencias/release-1.3.0/android-weather.json)). La concesión y precisión real del GPS en teléfono físico siguen pendientes.

## Entregables locales

- `dist/FitLife-Android-1.3.0.apk`: instalable ARM64 firmado; conservar datos actualizando sin desinstalar y con firma compatible.
- `dist/FitLife-Android-1.3.0.aab`: publicación, no instalador directo.
- `dist/ios-simulator/FitLife-iOS-1.3.0-simulador.zip`: solo simulador.
- `dist/ios-source/FitLife-iOS-source.zip`: fuentes, no instalador.
- `dist/FitLife.app`: ejecutable macOS.

Los binarios están excluidos de Git. Los informes enlazados identifican los probados por SHA-256. No se ha ejecutado GitHub Actions remoto ni probado Groq con credenciales reales en esta revisión.

![Tarjeta móvil, tema oscuro](tfm/evidencias/release-1.3.0/services-390-dark.png)
