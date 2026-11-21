# Evidencias locales de FitLife 1.1.1

Ejecución del 21/11/2026. Consultar [alcance y límites](../../../VALIDACION_1.1.1.md).

- `report.json`, `inventory.json` y JUnit: 199 casos únicos sin fallos ni omisiones; la repetición PostgreSQL no se suma al total.
- `coverage-summary.json`: cobertura Python; no representa JavaScript ni adaptadores nativos.
- `smells.json`, `bandit.json`, `dependencies.json`: comprobaciones estáticas y dependencias del entorno, no certificación OWASP ni auditoría de toda la cadena nativa.
- `mutations.json`: cinco mutantes controlados de una función; no resultado global.
- `performance.json`: presupuesto de una carga sintética local; no capacidad de producción.
- `source-parity.json`, `artifacts.json` y smokes nativos: fuentes, hashes y recorridos acreditados de cada paquete. La release firmada Android y el recorrido detallado debug son evidencias distintas.

GitHub Actions remoto, dispositivos físicos, firma Apple y ejecución nativa Windows/Linux permanecen pendientes. No se incluyen logs privados, credenciales, capturas ni datos personales.
