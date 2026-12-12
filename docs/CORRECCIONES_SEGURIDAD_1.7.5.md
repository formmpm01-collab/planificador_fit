# FitLife 1.7.5 — correcciones de seguridad

**Seguimiento:** la deuda CSS/SPA que permanecía en esta revisión histórica se ha abordado en [1.7.6](VALIDACION_1.7.6.md).

12/12/2026. Seguimiento de `REVISION_CODE_SMELLS_OWASP_2026-12-09.md`. Android código 24. Esta revisión cambia lógica compartida; requiere fuentes y binarios nuevos en las tres plataformas. No cambia el esquema ni requiere migración nueva. La aceptación y los hashes definitivos se registran en la validación de entrega.

## Cambios implementados

- **S01:** reglas de recurrencia con intervalo positivo acotado y campos explícitamente permitidos, sin frecuencias ni subintervalos por hora/minuto/segundo. La lectura también valida registros antiguos. La expansión impone horizonte y presupuesto global de 20.000 días de cálculo, hasta 1.000 eventos candidatos y límite de ocurrencias. Se conservan DTSTART, COUNT, excepciones, fechas adicionales y zonas horarias; las reglas patológicas devuelven un error controlado. Las consultas filtran eventos eliminados y solapamientos en SQL antes de cargarlos.
- **S02:** cambiar o recuperar la contraseña invalida los enlaces de recuperación pendientes, códigos locales y sesiones en la misma transacción.
- **S03:** el token se consume mediante actualización condicional de un solo uso, verificando caducidad y filas afectadas. No depende de `FOR UPDATE`, que SQLite no implementa. La prueba concurrente fuerza dos lecturas del mismo token y exige exactamente un cambio aceptado y un rechazo.
- **S04:** entornos enumerados, clave Fernet válida exigida en producción y URL HTTPS de origen sin credenciales/rutas/query/fragmento.
- **S05:** tipo de contraseña literal aplicado a registro, login, cambio, recuperación, código local, borrado y reautenticación de IA. El formulario OAuth valida los mismos límites que login JSON.

Los hashes anteriores ya normalizados no pueden reconstruir los espacios que el servidor antiguo descartó. Una cuenta anterior seguirá usando el valor que se guardó; puede elegir una nueva contraseña literal mediante cambio o recuperación. No se intenta una coincidencia alternativa que elimine espacios y debilite el comportamiento nuevo.

## Diseño y TDD

Se añadieron primero 16 regresiones que fallaron con el código anterior; después se ampliaron pruebas de reglas antiguas, presupuesto y COUNT/EXDATE/RDATE. Cambio y recuperación se han extraído a `app/services/credentials.py`, con transacción y auditoría, reduciendo lógica de negocio en el adaptador HTTP. La política de recurrencia está en dominio y se comparte entre validación y lectura.

La revisión aborda también la consulta no acotada de agenda y la normalización transversal de secretos. La consolidación extensa de CSS y los controladores SPA sigue siendo deuda de mantenibilidad identificada, sin atribuirles corrección en esta entrega de seguridad. Las advertencias exploratorias B008 de FastAPI no se tratan como fallos de seguridad.

## Alcance de OWASP

Las correcciones se relacionan con A02, A06, A07 y A10 de [OWASP Top 10:2025](https://top10.owasp.org/). No constituyen una declaración de cumplimiento integral de [ASVS 5.0.0](https://asvs.owasp.org/). Quedan pendientes matriz requisito a requisito, validación operativa/alertas y aceptación nativa y física indicada en la entrega. Bandit y pip-audit complementan las pruebas; no sustituyen revisión de lógica ni una evaluación independiente.
