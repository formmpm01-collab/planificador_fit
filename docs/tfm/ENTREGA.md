# Cierre y ficha de entrega

Ficha de entrega para [FitLife 1.8.5](../VALIDACION_1.8.5.md). El [README principal](../../README.md#documentación-del-proyecto-y-tfm) reúne el acceso local y los materiales de evaluación. Quedan pendientes el vídeo, el acceso del revisor y el envío del formulario.

## Pendientes obligatorios del alumno

- [ ] Revisar la memoria y explicar las decisiones con palabras propias. Completar la reflexión personal sin atribuirse tareas no realizadas.
- [ ] Alinear la presentación con la versión que se vaya a defender. El PowerPoint adjunto conserva el proveedor meteorológico, las cifras de pruebas y la validación por plataforma de 1.2.0.
- [ ] Confirmar la fecha de la convocatoria en el campus. El PDF no proporciona una fecha concreta.
- [ ] Subir los cambios del repositorio, incluida la presentación adjunta, y anotar el commit final.
- [ ] Confirmar que el evaluador puede acceder al repositorio. El conector consultado el 22/11 devuelve 404, lo que no permite inferir su visibilidad.
- [ ] Si se mantiene privado, justificarlo y conceder acceso al revisor indicado por el PDF (`mouredev@gmail.com`). No se ha enviado invitación ni mensaje.
- [ ] Ejecutar Actions sobre el commit final y guardar enlaces de las ejecuciones, incluyendo los resultados fallidos y su resolución.
- [ ] Grabar la explicación propia con captura de pantalla y publicar su URL accesible.
- [ ] Añadir la URL real del vídeo al README. No hay URL de vídeo disponible todavía.
- [ ] Completar y enviar el formulario de la lección Proyecto Final del campus.

## Ficha para copiar en el formulario

| Campo | Valor preparado |
|---|---|
| Nombre completo | Completar personalmente en el campus |
| Email de matrícula | Completar personalmente; no añadirlo al repositorio público |
| Repositorio | `https://github.com/formmpm01-collab/planificador_fit` — confirmar acceso |
| Despliegue/publicación, si existe | Acceso local reproducible con `scripts/run_tfm_demo.py`. [Guía de despliegue](../DESPLIEGUE_RENDER_SUPABASE.md). Indicar la URL HTTPS cuando esté publicada y verificada. |
| Slides | Documento adjunto `docs/tfm/presentacion/FitLife_TFM_Defensa_2026.pptx`; después del push usar el enlace del archivo en GitHub accesible al revisor |
| Vídeo | Pendiente de grabar y publicar; sustituir este estado por la URL real |
| Usuario de prueba | `demo.tfm@example.com`, únicamente en el modo demo TFM |
| Contraseña de prueba | `FitLife-TFM-2026!`, únicamente para los datos ficticios temporales |
| Código revisado | [Alcance de FitLife 1.8.5](../VALIDACION_1.8.5.md) y [manifiesto de paquetes](evidencias/release-1.8.5/manifest.json) |
| Commit de entrega | Añadir el commit que incluya esta revisión documental después de publicarlo |

## Justificación propuesta de repositorio privado

«Solicito entregar FitLife mediante repositorio privado durante la fase de evaluación. El proyecto continúa en pruebas y su ámbito incluye datos personales de salud, por lo que prefiero limitar la distribución del código y los artefactos mientras completo la revisión de privacidad. El repositorio de evaluación excluye datos reales, credenciales y material de firma, e incluye una demo con datos ficticios. Facilitaré al revisor el acceso indicado en las instrucciones para permitir la evaluación completa».

Es un borrador a revisar por el alumno, **no una exención concedida por BigSchool**. La privacidad de datos no exige por sí misma ocultar código: incluso en un repositorio privado deben excluirse los secretos. La instrucción del PDF sobre acceso a un tercero no constituye autorización para que el agente conceda permisos automáticamente.

## Lista de cierre técnico

| Prioridad | Acción | Estado |
|---|---|---|
| Antes de compartir | Revocar credencial GitHub detectada anteriormente y revisar accesos | Pendiente del titular; eliminada de la URL local |
| Antes de demostrar | Ensayar recorrido en la demo y comprobar audio | Lanzador comprobado, ensayo personal pendiente |
| Antes de entregar | CI SQLite/PostgreSQL, migraciones, linter, análisis y navegador | Evidencia local disponible; ejecución remota final pendiente |
| Antes de afirmar soporte | Windows/Linux y teléfonos físicos | Pendientes de ejecución nativa |
| Implementado y probado | Vault/llavero, recuperación autónoma y borrado de históricos internos | Cerrados en el alcance 1.1.1; aceptación física y Windows/Linux pendientes |
| Antes de afirmar paridad iOS | Documentos, exportaciones, avisos y flujos táctiles | Adaptadores compilados; aceptación completa pendiente |
| Antes de instalar iPhone | Firma y perfil Apple válidos | Pendientes |

## Secuencia final del alumno

1. Ensayar [la demo y el guion](DEMO_Y_VIDEO.md), revisar la [reflexión personal](REFLEXION_PERSONAL.md) y grabar voz propia con pantalla.
2. Publicar el vídeo con acceso público según el PDF. Abrir su enlace sin sesión; sustituir el estado pendiente del README y de esta ficha por la URL real.
3. Revisar el diff y los archivos de entrega, publicar el commit definitivo y comprobar acceso de lectura del evaluador. El 404 del conector no demuestra que el repositorio no exista ni sustituye comprobar permisos.
4. Abrir Actions para ese commit, revisar los resultados y conservar sus enlaces reales. Confirmar revocación de la antigua credencial GitHub.
5. Copiar los datos de esta ficha en el formulario del campus y enviar personalmente. Consultar el plazo en el temario de la edición. El PDF indica que se puede enviar después del plazo, con posibles cambios en los tiempos de corrección.

No se ha grabado una defensa, invitado a terceros, cambiado la visibilidad, hecho push ni enviado el formulario en nombre del alumno.

## Presentación en GitHub

Revisar `git status` y el diff, añadir exclusivamente los archivos previstos, crear el commit de entrega y hacer push con la autenticación normal de GitHub. No introducir el token en la URL del remoto. No subir `.env`, bases, credenciales de firma, directorios `.private/`, caches ni datos personales.

Los documentos adjuntos al código se pueden versionar. No redistribuir el PDF del curso sin autorización. Los paquetes de `dist/` y los logs de `artifacts/` están ignorados: las slides y evidencias seleccionadas se conservan en `docs/tfm/` para que la entrega no dependa de esos directorios locales.

## Revisión histórica de materiales del 06/12/2026

Entregar la versión actual del README, memoria, requisitos, decisiones y calidad, junto a la presentación de 21 diapositivas y las evidencias de escritorio. Incluir `docs/FUNCIONALIDADES.md`, `docs/INTEGRACIONES_EXTERNAS.md`, `docs/PRUEBAS_ESCRITORIO_20261206.md`, pruebas nuevas, los cinco escenarios y su manifest. Los binarios están fuera de Git; conservar su hash y facilitar por un medio privado el que deba evaluar el tutor. No incluir secretos ni perfiles reales.

Cifras de aquella revisión: 236 casos, 87,07 % Python y 107 casos repetidos en PostgreSQL. Los resultados de la versión posterior están en el [informe de 1.8.5](../VALIDACION_1.8.5.md).
