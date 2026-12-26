# Cierre y ficha de entrega

Ficha de entrega para [FitLife 1.8.6](../VALIDACION_1.8.6.md). [Abrir la aplicación](../../README.md#abrir-fitlife).

## Comprobaciones antes de enviar

- [ ] Facilitar al revisor la contraseña de Alex por un canal privado. El correo y el arranque figuran en el README.
- [ ] Entregar las diapositivas por separado y comprobar que el revisor pueda abrirlas.
- [x] Repetir las pruebas locales y comprobar los paquetes contra su manifiesto. [Resultados](VALIDACION.md).
- [x] Enlazar [GitHub Actions](../../README.md#github-actions) desde el README.
- [ ] Revisar la memoria y preparar la reflexión personal con ejemplos propios.
- [ ] Confirmar en el temario del campus la fecha de esta convocatoria.
- [ ] Cerrar la revisión de GitHub, anotar el commit de entrega y guardar los enlaces de sus ejecuciones de Actions.
- [ ] Comprobar la revocación de la credencial antigua de GitHub antes de compartir el repositorio.
- [ ] Justificar la entrega privada, conceder acceso al revisor indicado por el PDF (`mouredev@gmail.com`) y comprobar que puede abrir el código y la presentación.
- [ ] Grabar la explicación propia con captura de pantalla, publicar el vídeo y comprobar la URL pública sin iniciar sesión.
- [ ] Incluir el enlace del vídeo en el README y copiar los datos de esta ficha en el formulario de Proyecto Final del campus.
- [ ] Enviar el formulario del campus.

## Ficha para copiar en el formulario

| Campo | Valor preparado |
|---|---|
| Nombre completo | Completar personalmente en el campus |
| Email de matrícula | Completar solo en el formulario del campus |
| Repositorio | [FitLife en GitHub](https://github.com/formmpm01-collab/planificador_fit). Privado, pendiente de acceso del evaluador |
| Acceso al producto | [Arranque local de FitLife](../../README.md#abrir-fitlife). El despliegue público sigue siendo opcional. |
| Diapositivas | Se facilitan por separado. |
| Vídeo | Añadir la URL pública cuando el vídeo esté publicado |
| Perfil ficticio | `alex.tfm@example.com` en la versión web local. |
| Contraseña | Comunicación privada al evaluador. |
| Código revisado | [Alcance de FitLife 1.8.5](../VALIDACION_1.8.5.md) y [manifiesto de paquetes](evidencias/release-1.8.5/manifest.json) |
| Commit de entrega | Añadir el commit que incluya esta revisión documental después de publicarlo |

## Justificación propuesta de repositorio privado

«Solicito entregar FitLife mediante repositorio privado durante la fase de evaluación. El proyecto sigue en pruebas y aún estoy revisando la distribución de los paquetes para dispositivos físicos. Prefiero limitar el acceso al equipo evaluador durante esta fase. El repositorio de evaluación excluye datos reales, credenciales y material de firma, e incluye un acceso local con datos ficticios. Facilitaré al revisor el acceso indicado en las instrucciones para permitir la evaluación completa».

Revisa que la justificación refleje tu situación. La convocatoria prioriza el repositorio público y reserva la opción privada para casos justificados. BigSchool debe valorar esa justificación.

## Lista de cierre técnico

| Prioridad | Acción | Estado |
|---|---|---|
| Antes de compartir | Confirmar la revocación de la credencial antigua de GitHub | Retirada de la URL local. Revocación pendiente de verificar |
| Antes de demostrar | Ensayar en FitLife.app con Alex TFM y comprobar el audio | Perfil de macOS comprobado, ensayo personal pendiente |
| Antes de entregar | SQLite, PostgreSQL, migraciones, análisis y navegador | [Revisión técnica](VALIDACION.md) documentada. Confirmar las ejecuciones del commit que se envíe |
| Antes de afirmar soporte | Windows/Linux y teléfonos físicos | Pendientes de ejecución nativa |
| Implementado y probado | Vault/llavero, recuperación autónoma y borrado de históricos internos | Cerrados en el alcance 1.1.1; aceptación física y Windows/Linux pendientes |
| Antes de afirmar paridad iOS | Documentos, exportaciones, avisos y flujos táctiles | Adaptadores compilados; aceptación completa pendiente |
| Antes de instalar iPhone | Firma y perfil Apple válidos | Pendientes |

## Qué compartir

El revisor puede usar la aplicación con el perfil ficticio o crear una cuenta. La carpeta de grabación, las credenciales y los archivos personales se conservan fuera del repositorio.

Antes de entregar, revisa el contenido de la versión y comprueba el acceso del revisor y del vídeo.

Mantén fuera de Git las bases personales, las carpetas `.private/` y `.cache/`, los secretos y el PDF del curso. Los paquetes se generan en `dist/`. Si necesitas facilitar un binario, identifica su versión y su SHA-256 en el [manifiesto](evidencias/release-1.8.5/manifest.json) y distingue el simulador de una instalación física.
