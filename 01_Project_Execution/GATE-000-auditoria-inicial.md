# GATE-000 — Auditoría inicial y correcciones del repositorio

ID: GATE-000
Estado: en curso
Responsable: asistente para correcciones locales; responsable de comprobaciones externas pendiente de designar.
Fecha de apertura: 2026-11-30

## Objetivo y alcance

Auditar la estructura y documentación del repositorio y comenzar a corregir las carencias de su relación con las cinco carpetas observadas de OneDrive.

Entrada de la revisión: commit `9795accb711709fde651d671f856568b8784a236`. Instrucción del usuario en esta sesión: «ahora realizar la auditoria y comenzar a arreglar».

No se dispone de los archivos ni permisos de OneDrive. No se asigna a esa instrucción el valor de una autorización formal sobre documentos externos.

## Criterios de aceptación

- [x] C-01: actualizar el informe con el alcance actual, hallazgos, correcciones y pendientes.
- [x] C-02: disponer de una plantilla utilizable en cada una de las cinco carpetas.
- [x] C-03: ejecutar una comprobación reproducible de estructura, enlaces e identificadores de gates y demostrar que detecta errores introducidos en copias temporales.
- [ ] C-04: contrastar la correspondencia propuesta con un inventario y los archivos originales de OneDrive.
- [ ] C-05: contrastar autorizaciones, custodia e independencia del registro con evidencias externas cuando resulten aplicables.

## Evidencias y referencias

| Tipo | Referencia | Resultado |
| --- | --- | --- |
| Informe y hallazgos | [AUDITORIA.md](../AUDITORIA.md) | Auditoría local; pendientes externos identificados. |
| Comprobación reutilizable | [auditar_documentacion.py](../scripts/auditar_documentacion.py) | Ver instrucciones y resultados en el informe. |
| Pruebas del comprobador | `tests/test_auditar_documentacion.py`; ejecutar desde la raíz con `python3 -B -m unittest discover -s tests -v` | 31 pruebas correctas tras corregir los nueve casos detectados en la primera ejecución. |
| Versión entregada | Commit que incorpora este gate, consultable con `git log --follow -- 01_Project_Execution/GATE-000-auditoria-inicial.md` | El commit de partida figura arriba; no se presenta como SHA de la entrega. |
| Archivos y controles externos | Sin referencias aportadas | Pendiente de verificación. |

## Cierre

Gate abierto. Las correcciones locales no cierran los criterios C-04 y C-05. El cierre deberá registrar el resultado de esas comprobaciones o justificar su exclusión mediante un cambio explícito del alcance.

[Guía de ejecución](README.md)
