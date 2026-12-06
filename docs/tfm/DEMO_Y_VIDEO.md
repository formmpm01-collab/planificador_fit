# Demo reproducible y guion del vídeo

## Arranque para evaluación

Instala Python 3.14 y `uv`, clona el repositorio y ejecuta desde su raíz:

```sh
uv sync --frozen
uv run python scripts/run_tfm_demo.py
```

Con el entorno ya preparado también sirve `.venv/bin/python scripts/run_tfm_demo.py` en macOS/Linux o `.venv\Scripts\python.exe scripts\run_tfm_demo.py` en Windows.

El terminal muestra la URL local con el puerto asignado. **Ábrela en una ventana privada del navegador**, para separar las cookies de cualquier instalación personal en 127.0.0.1. La demo ya ha creado:

- Usuario: `demo.tfm@example.com`
- Contraseña: `FitLife-TFM-2026!`
- Perfil ficticio Alex Demo, rutina activa, dieta activa, tres entrenamientos históricos, consumo de ejemplo, tareas, compra en dos tiendas, agenda y aviso.

Son credenciales deliberadamente públicas y solo se usan en esta demo temporal. No se crean en una cuenta personal ni en los paquetes móviles. No reutilices la contraseña en otro servicio ni expongas esta demo en una red.

Para terminar, usa Ctrl+C. Un cierre normal detiene el servidor y elimina los datos temporales. Volver a arrancar genera otra demo desde cero. No es una copia de seguridad ni un modo para conservar datos. Si el proceso se mata de forma abrupta, el SO puede dejar su carpeta temporal: no introducir datos reales.

Comprobación sin interfaz:

```sh
uv run python scripts/run_tfm_demo.py --check
```

Verifica migraciones, login, rutina/dieta y cálculos, y cierra limpiando la carpeta. La prueba de regresión conserva una base centinela para comprobar que no se abre la base indicada en el entorno exterior.

## Ensayo de pantalla

1. Entrar con la cuenta demo y mostrar Hoy. Explicar que los números proceden de registros ficticios persistidos, no de valores dibujados en pantalla.
2. Ir a Plan → Entrenamiento. Mostrar la rutina TFM y el histórico de tres sesiones. Desde la rutina iniciar el día disponible, comenzar el ejercicio y escribir series.
3. Usar el descanso de 10 segundos de la rutina. Mostrar temporizador y silencio. Mantener la app abierta y comprobar el sonido antes de grabar; no prometer alarma con la app cerrada.
4. Avanzar de ejercicio, registrar el segundo y finalizar. Volver al histórico y comprobar que aparece la sesión. Un borrador no debe contarse como finalizado.
5. Mostrar Nutrición → plan de alimentación y registrar una comida del plan con su cantidad. Explicar la distinción entre valores por 100 g, gramos reales y totales. El dato precargado de 150 g × 200 kcal/100 g suma 300 kcal.
6. Mostrar la descarga de plantilla y el importador Excel. Usar los ejemplos del repositorio, revisar y guardar con otro nombre. No utilizar un archivo personal de salud durante el vídeo.
7. Cambiar una tarea de columna o mediante selector y enseñar su prioridad. Mostrar la compra agrupada por tienda y registrar un artículo comprado.
8. En Ajustes → Mis datos, exportar una copia con una contraseña de prueba independiente. Si se restaura en la misma cuenta, debe fusionar sin duplicar. No grabar contraseñas reales ni abrir la base personal.
9. En Ajustes → Mi cuenta, mostrar que existen cambio de contraseña, código de recuperación y borrado, explicando su confirmación y alcance. No grabar un código de recuperación real.
10. Terminar mostrando un test concreto y el informe actual: 235 casos y 87,07 % Python; no una terminal con secretos o `.env`. Las pruebas nativas y PostgreSQL se explican con su fecha y alcance.

Si un flujo falla durante el ensayo, registrarlo y corregirlo antes de grabar. El vídeo debe mostrar una ejecución real. No sustituir un resultado fallido por una afirmación oral de éxito.

## Guion sugerido de 10 a 12 minutos

La convocatoria no establece una duración en el PDF facilitado. Esta distribución es una recomendación para que la defensa resulte clara.

| Tiempo orientativo | Pantalla | Contenido |
|---|---|---|
| 0:00–1:00 | Portada y Hoy | Problema personal, usuario y alcance |
| 1:00–4:00 | Rutina, sesión y evolución | Importación, ejercicio a ejercicio y resultados reales |
| 4:00–5:30 | Nutrición y compra | Plan frente a consumo y organización |
| 5:30–7:00 | Diagrama y código | Núcleo Python, persistencia y adaptadores |
| 7:00–9:00 | Caso de desarrollo con IA | Requisito, propuesta, revisión, fallo y validación |
| 9:00–10:30 | Tests, CI e informe | Evidencia, aislamiento, seguridad y límites |
| 10:30–12:00 | Cierre | Aprendizaje propio, pendientes y evolución |

Texto de apertura sugerido, a adaptar: «FitLife reúne mi planificación y mis registros personales. El objetivo del proyecto es convertir rutinas y dietas en un seguimiento utilizable, conservando los datos localmente. He utilizado asistencia de IA con requisitos y comprobaciones, y voy a mostrar qué funciona y qué queda pendiente».

## Preparación de la grabación

La explicación debe ser del alumno y debe incluir captura de pantalla. Mostrar el rostro es opcional. Usar cuenta y archivos ficticios, cerrar notificaciones personales y comprobar micrófono. No grabar llaves de firma, `.env`, tokens, datos de salud personales ni páginas de configuración con secretos.

Antes de publicar: reproducir el vídeo completo, comprobar que se leen textos y que se oye la voz. Publicar en el servicio elegido con el acceso que exige el campus y abrir el enlace sin iniciar sesión para comprobar que el evaluador puede verlo. Un enlace privado inaccesible no satisface la entrega. No se ha grabado ni publicado un vídeo en nombre del alumno.

## Preguntas que debes poder responder

- ¿Por qué Python y una SPA compartida? ¿Qué coste tiene esa decisión en iOS?
- ¿Qué diferencia hay entre un plan, un borrador y un entrenamiento finalizado?
- ¿Cómo evita FitLife duplicados o sobreescribir cambios ajenos?
- ¿Qué propuso la IA y cómo comprobaste si era correcto?
- ¿Qué significan los tests y la cobertura? ¿Qué no se ha probado?
- ¿Por qué almacenamiento local no significa automáticamente datos cifrados?
- ¿Qué entregarías primero y qué resolverías antes de una publicación final?

## Publicación y cierre

No hay una URL de vídeo disponible. Después de grabar tu explicación: comprueba voz y legibilidad, abre la URL sin sesión y añádela al README y a [ENTREGA.md](ENTREGA.md). Elige el acceso público que pide el PDF. Mostrar el rostro sigue siendo opcional. Completa [la reflexión personal](REFLEXION_PERSONAL.md) antes de grabar; no leas una experiencia inventada. La presentación actualizada reúne 20 diapositivas: conserva el contenido académico compacto y añade cuatro diagramas de secuencia de los flujos reales de tarea, dieta y entrenamiento, manteniendo los resultados 1.1.1.

Durante el ensayo de las slides, abrir el PowerPoint en modo Presentación y avanzar una diapositiva por clic. [La guía de la presentación](presentacion/GUIA_PRESENTACION.md) explica la estructura académica. No hay transiciones ni animaciones. Grabar desde el equipo de defensa tras comprobar legibilidad y ritmo.

## Ampliación de demo 1.2.0 (06/12/2026)

Mostrar Hoy → Tiempo: elegir ciudad y consultar voluntariamente, explicando la petición desde Python y la ausencia de GPS. Mostrar el asistente y su cuota de cinco; solo ejecutar una pregunta real si ya se configuró una clave gratuita, sin enseñar la clave ni `.env`. Si no hay clave, explicar el estado desactivado y demostrar el contrato con pruebas simuladas, sin fingir una respuesta real.

Usar uno de los [cinco escenarios](../../outputs/pruebas-fitlife-20261125/LEEME.md) y señalar las fechas históricas. El [informe de escritorio](../PRUEBAS_ESCRITORIO_20261206.md) documenta los cinco perfiles y lo que no se ha probado dentro de la ventana nativa o en otros SO. La presentación actual añade un diagrama de servicios externos y mantiene las secuencias de tarea, dieta/comida y entrenamiento.
