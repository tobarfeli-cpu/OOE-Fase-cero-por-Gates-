# GATE-000 — Auditoría inicial y correcciones del repositorio

ID: GATE-000
Estado: en curso
Responsable: asistente para correcciones locales; responsable de comprobaciones externas pendiente de designar.
Fecha de apertura: 2026-11-30

## Objetivo y alcance

Auditar la estructura y documentación del repositorio, contrastar su relación con las carpetas de OneDrive y corregir las afirmaciones locales que puedan comprobarse.

La revisión de las copias parte del commit `9a89f969078570d639797d6ea6dd3aadcd1a5d25`, que incorporó el inventario de OneDrive. Las etapas anteriores añadieron plantillas, comprobador y pruebas.

La revisión consultó inventario, metadatos, versiones y permisos de OneDrive en solo lectura. Después se leyeron las tres copias aportadas por el usuario y se compararon sus tamaños y huellas `quickXorHash` con los metadatos externos. Las referencias a autorizaciones dentro de los adjuntos forman parte del ejercicio documentado.

## Criterios de aceptación

- [x] C-01: actualizar el informe con el alcance actual, hallazgos, correcciones y pendientes.
- [x] C-02: disponer de una plantilla utilizable en cada una de las cinco carpetas.
- [x] C-03: ejecutar una comprobación reproducible de estructura, enlaces e identificadores de gates y demostrar que detecta errores introducidos en copias temporales.
- [x] C-04: contrastar la correspondencia propuesta con un inventario y el contenido de los archivos originales de OneDrive. Se revisaron las tres copias aportadas y sus tamaños y huellas `quickXorHash` coinciden con OneDrive.
- [ ] C-05: contrastar autorizaciones, custodia e independencia del registro con evidencias externas aplicables. Los archivos documentan una simulación. Las carpetas 02 y 03 siguen vacías y el registro provisional hereda edición anónima sin caducidad.

## Evidencias y referencias

| Tipo | Referencia | Resultado |
| --- | --- | --- |
| Informe y hallazgos | [AUDITORIA.md](../AUDITORIA.md) | Contraste del repositorio con el inventario, clasificación de los tres informes y resultado por criterio. |
| Inventario externo y lectura de las copias | [ONEDRIVE_INVENTARIO.md](../ONEDRIVE_INVENTARIO.md) | Tres archivos `TEST_ONLY` identificados por nombre, tamaño y huella. Los informes declaran una reserva provisional y fallos en C12/C13 de su suite. |
| Comprobación reutilizable | [auditar_documentacion.py](../scripts/auditar_documentacion.py) | Ver instrucciones y resultados en el informe. |
| Pruebas del comprobador | `tests/test_auditar_documentacion.py`; ejecutar desde la raíz con `python3 -B -m unittest discover -s tests -v` | 31 pruebas correctas tras corregir los nueve casos detectados en la primera ejecución. |
| Versión entregada | Commit que incorpora este gate, consultable con `git log --follow -- 01_Project_Execution/GATE-000-auditoria-inicial.md` | El commit de partida figura arriba; no se presenta como SHA de la entrega. |
| Controles externos | Permisos de OneDrive consultados el 2026-12-01 | Edición anónima sin caducidad en la raíz, heredada por 04 y 05. Independencia y custodia operativa pendientes. |

## Cierre

Gate en curso con C-04 completado. Para cerrar C-05 se requiere una autorización aplicable, evidencia de aceptación y custodia por el revisor independiente y un registro con separación de funciones y control de escritura verificables. La evidencia disponible documenta el ejercicio simulado y mantiene pendiente la aceptación operativa.

[Guía de ejecución](README.md)
