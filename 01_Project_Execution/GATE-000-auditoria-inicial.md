# GATE-000 — Auditoría inicial y correcciones del repositorio

ID: GATE-000
Estado: en curso
Responsable: asistente para correcciones locales; responsable de comprobaciones externas pendiente de designar.
Fecha de apertura: 2026-11-30

## Objetivo y alcance

Auditar la estructura y documentación del repositorio, contrastar su relación con las carpetas de OneDrive y corregir las afirmaciones locales que puedan comprobarse.

Entrada de la revisión externa: commit `0bf8e69d8211c42ae03deebff3462eed8e20ce33`. Las etapas anteriores partieron de `9795accb711709fde651d671f856568b8784a236` y añadieron plantillas, comprobador y pruebas.

La instrucción de continuación autoriza a inspeccionar los originales sin modificarlos. Se revisaron inventario, metadatos, versiones y permisos mediante el conector de OneDrive; el cuerpo de los tres Markdown no fue extraíble en este entorno. La instrucción no se interpreta como autorización formal de las evidencias ni como permiso para alterar los documentos externos.

## Criterios de aceptación

- [x] C-01: actualizar el informe con el alcance actual, hallazgos, correcciones y pendientes.
- [x] C-02: disponer de una plantilla utilizable en cada una de las cinco carpetas.
- [x] C-03: ejecutar una comprobación reproducible de estructura, enlaces e identificadores de gates y demostrar que detecta errores introducidos en copias temporales.
- [ ] C-04: contrastar la correspondencia propuesta con un inventario y el contenido de los archivos originales de OneDrive. El inventario y los metadatos están contrastados; falta el contenido.
- [ ] C-05: contrastar autorizaciones, custodia e independencia del registro con evidencias externas aplicables. Las carpetas 02 y 03 están vacías y la edición anónima heredada impide acreditar los controles con lo observado.

## Evidencias y referencias

| Tipo | Referencia | Resultado |
| --- | --- | --- |
| Informe y hallazgos | [AUDITORIA.md](../AUDITORIA.md) | Auditoría local; pendientes externos identificados. |
| Inventario externo | [ONEDRIVE_INVENTARIO.md](../ONEDRIVE_INVENTARIO.md) | Seis carpetas en la raíz; tres archivos `TEST_ONLY`; versiones, huellas y permisos registrados sin modificar originales. |
| Comprobación reutilizable | [auditar_documentacion.py](../scripts/auditar_documentacion.py) | Ver instrucciones y resultados en el informe. |
| Pruebas del comprobador | `tests/test_auditar_documentacion.py`; ejecutar desde la raíz con `python3 -B -m unittest discover -s tests -v` | 31 pruebas correctas tras corregir los nueve casos detectados en la primera ejecución. |
| Versión entregada | Commit que incorpora este gate, consultable con `git log --follow -- 01_Project_Execution/GATE-000-auditoria-inicial.md` | El commit de partida figura arriba; no se presenta como SHA de la entrega. |
| Archivos y controles externos | Metadatos de OneDrive observados el 2026-12-01 | Contenido semántico pendiente; enlace de edición anónima sin caducidad heredado por las carpetas y archivos. |

## Cierre

Gate abierto. El inventario parcial no cierra C-04 porque falta revisar el contenido de los tres originales. C-05 tampoco puede cerrarse: no se observaron autorizaciones ni registros de revisión/custodia en 02 o 03, y el permiso de edición anónima no demuestra separación o independencia. El cierre deberá aportar evidencias externas aplicables y controles verificables, o justificar un cambio explícito del alcance.

[Guía de ejecución](README.md)
