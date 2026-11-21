# FitLife: entrega del Proyecto Final de Máster

**Título propuesto:** FitLife: desarrollo asistido por IA de una aplicación personal multiplataforma con almacenamiento local y validación automatizada.

Estado: documentación y demo preparadas para revisión. **La entrega académica todavía no está completada:** faltan el vídeo personal, confirmar acceso al repositorio y completar el formulario del campus. El producto tampoco tiene aceptación final de producción.

## Material de la entrega

| Material | Ubicación | Estado |
|---|---|---|
| Documentación principal exigida | [README del repositorio](../../README.md) | Preparada, incluye stack, estructura, ejecución y credenciales demo |
| Memoria técnica complementaria | [MEMORIA.md](MEMORIA.md) | Primera versión redactada |
| Requisitos y aceptación | [REQUISITOS.md](REQUISITOS.md) | Alcance académico y trazabilidad |
| Proceso y aportación con IA | [DESARROLLO_CON_IA.md](DESARROLLO_CON_IA.md) | Casos y límites documentados, reflexión personal por revisar |
| Arquitectura y alternativas | [DECISIONES.md](DECISIONES.md) | Decisiones y costes |
| Demo y guion del vídeo | [DEMO_Y_VIDEO.md](DEMO_Y_VIDEO.md) | Listos para ensayar y grabar |
| Presentación adjunta al código | [PowerPoint](presentacion/FitLife_TFM_Defensa_2026.pptx) | Documento local, publicar con el resto del código |
| Informe de pruebas | [QA del 15/11/2026](../QA_2026-11-15.md) | Evidencias históricas con alcance explícito |
| Estrategia ampliada de pruebas | [CALIDAD.md](CALIDAD.md) | Línea base de 152 casos; ampliación actual de 160 en el informe de refactor |
| Validación de esta preparación | [VALIDACION.md](VALIDACION.md) | 96 casos por motor y demo en navegador |
| Mantenibilidad y observabilidad | [Informe y deuda](MANTENIBILIDAD_Y_OBSERVABILIDAD.md) | 160 casos, cobertura 88,21 %, complejidad 9 → 0 |
| Soluciones de deuda 1.1.0 | [Implementación y pendientes](../DEUDA_TECNICA_1.1.0.md) | 190 casos, 85,47 %, seguridad y operación |
| Validación 1.1.1 | [Cierre y paquetes](../VALIDACION_1.1.1.md) | 199 casos, 86,08 %, pruebas nativas con hashes |
| Cierre y formulario | [ENTREGA.md](ENTREGA.md) | Lista de pendientes y datos de presentación |

## Interpretación del documento de la convocatoria

Se revisaron las dos páginas de `Documentacion-TFM.pdf`, facilitado por el alumno. Se exige README completo, código en GitHub, credenciales si hay login, slides y vídeo con explicación propia y captura de pantalla. La cámara del rostro es opcional. El despliegue se recomienda cuando resulte posible. El PDF no impone un stack ni exige integrar un LLM dentro de la aplicación, ni fija duración del vídeo o extensión de memoria. Las duraciones propuestas aquí son recomendaciones de preparación.

El PDF admite repositorio privado únicamente con justificación y acceso al correo del revisor que indica. No se ha cambiado la visibilidad ni concedido acceso a terceros. El vídeo requiere una URL accesible según las instrucciones del campus. No se ha subido ni grabado nada en nombre del alumno.

## Alcance de la defensa

Demostración principal en escritorio local con base temporal y cuenta ficticia. Android en emulador como adaptación nativa comprobada en el alcance documentado. iOS como prototipo con backend validado en simulador, sin prometer paridad nativa completa ni instalación en un iPhone. Windows/Linux son objetivos de compatibilidad pendientes de ejecución nativa.

Esto limita lo que se afirma en la defensa; **no elimina plataformas ni funcionalidades de la aplicación**. Cualquier cambio futuro compartido sigue sujeto a `agents.md` para Android, iOS y escritorio.
