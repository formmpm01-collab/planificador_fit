# Cierre y ficha de entrega

## Pendientes obligatorios del alumno

- [ ] Revisar la memoria y explicar las decisiones con palabras propias. Completar la reflexión personal sin atribuirse tareas no realizadas.
- [ ] Confirmar la fecha de la convocatoria en el campus. El PDF no proporciona una fecha concreta.
- [ ] Subir los cambios del repositorio, incluida la presentación adjunta, y anotar el commit final.
- [ ] Confirmar que el evaluador puede acceder al repositorio. El conector consultado el 15/11 devuelve 404, lo que no permite inferir su visibilidad.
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
| Despliegue/publicación, si existe | Sin URL cloud. Ejecución local reproducible con `scripts/run_tfm_demo.py`; confirmar con tutor si necesita otro acceso |
| Slides | Documento adjunto `docs/tfm/presentacion/FitLife_TFM_Defensa_2026.pptx`; después del push usar el enlace del archivo en GitHub accesible al revisor |
| Vídeo | Pendiente de grabar y publicar; sustituir este estado por la URL real |
| Usuario de prueba | `demo.tfm@example.com`, únicamente en el modo demo TFM |
| Contraseña de prueba | `FitLife-TFM-2026!`, únicamente para los datos ficticios temporales |
| Commit de entrega | Pendiente de confirmar después de publicar los cambios |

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
| Antes de distribuir definitivamente | Cifrado/almacén seguro, borrado de cuenta, recuperación autónoma | Pendientes de producto |
| Antes de afirmar paridad iOS | Documentos, exportaciones, avisos y flujos táctiles | Pendientes de implementación/validación |
| Antes de instalar iPhone | Firma y perfil Apple válidos | Pendientes |

## Presentación en GitHub

Revisar `git status` y el diff, añadir exclusivamente los archivos previstos, crear el commit de entrega y hacer push con la autenticación normal de GitHub. No introducir el token en la URL del remoto. No subir `.env`, bases, credenciales de firma, directorios `.private/`, caches ni datos personales.

Los documentos adjuntos al código se pueden versionar. No redistribuir el PDF del curso sin autorización. Los paquetes de `dist/` y los logs de `artifacts/` están ignorados: las slides y evidencias seleccionadas se conservan en `docs/tfm/` para que la entrega no dependa de esos directorios locales.
