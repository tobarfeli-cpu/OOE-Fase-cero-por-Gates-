# Auditoría del repositorio y su relación con OneDrive

Fecha de actualización: 1 de diciembre de 2026.

## Revisión actual

Trabajo registrado en [GATE-000](01_Project_Execution/GATE-000-auditoria-inicial.md). La revisión de las copias parte del commit `9a89f969078570d639797d6ea6dd3aadcd1a5d25`, cabecera del PR #1 tras el inventario inicial. Las etapas anteriores partieron de `9795accb711709fde651d671f856568b8784a236` para la revisión local y de `0bf8e69d8211c42ae03deebff3462eed8e20ce33` para el primer contraste de OneDrive.

La inspección de `OOE_Project_Control/` en solo lectura estableció el inventario, los metadatos, las versiones y los permisos. El usuario aportó después las tres copias Markdown. Se leyeron y se contrastaron sus nombres, tamaños y huellas `quickXorHash` con los metadatos consultados de nuevo en OneDrive. Las menciones a autorizaciones y acciones operativas dentro de los archivos se evaluaron como parte del contenido del ejercicio.

El usuario confirmó que el trabajo está a cargo de una sola persona y acordó el alcance de auditoría interna unipersonal para GATE-000. C-05 se ajustó a los controles que corresponden a ese alcance. Los hallazgos de la simulación y las observaciones históricas de OneDrive se conservan.

## Hallazgos y acciones

Las prioridades indican el orden de trabajo documental, no una clasificación de vulnerabilidades de software.

| ID | Prioridad | Evidencia al comenzar | Acción y estado |
| --- | --- | --- | --- |
| A-01 | Media | El informe anterior describía la revisión del commit inicial `9978d1d`, sin distinguirla de la versión ya organizada `9795acc`. | Corregido: este informe identifica la entrada de la revisión actual y conserva el antecedente por separado. |
| A-02 | Media | Las cinco guías pedían campos por registro, pero no existían plantillas para completarlos. | Corregido: añadidas cinco plantillas enlazadas desde sus guías, con campos pendientes explícitos. |
| A-03 | Media | El README describía trabajo por gates; no había ningún gate que registrara las acciones y sus criterios. | Se creó [GATE-000](01_Project_Execution/GATE-000-auditoria-inicial.md) y se cerró para el alcance documental interno unipersonal con los cinco criterios completados. |
| A-04 | Media | La validación de enlaces se había ejecutado como comando temporal; no había comprobador reutilizable en Git. | Corregido: añadido un comprobador sin paquetes externos, con salida de error ante problemas detectados. |
| A-05 | Alta | El repositorio solo disponía de una captura antes de la primera inspección de OneDrive. | C-04 completado. El [inventario observado](ONEDRIVE_INVENTARIO.md) recoge el contraste de las carpetas y de las tres copias revisadas. |
| A-06 | Alta | Las carpetas 02 y 03 estaban vacías en la inspección inicial. | C-05 completado para el alcance interno. El titular autorizó la auditoría y confirmó su custodia de los tres originales inventariados. La aceptación pendiente del segundo revisor es un hallazgo de la simulación. |
| A-07 | Alta | La raíz de OneDrive tenía un enlace de edición anónima sin caducidad, heredado por las cinco carpetas y los tres archivos. | El titular retiró el vínculo. El 1 de diciembre de 2026 se verificó que la raíz, 04, 05 y los tres archivos muestran únicamente acceso de propietario. |
| A-08 | Media | La raíz contiene `06_Recovery_Backup_2026-11-30/`, fuera del mapa de cinco carpetas, y estaba vacía. | Documentado como elemento adicional pendiente de determinar; no se añadió una sexta carpeta normativa al repositorio sin conocer su función. |
| A-09 | Media | `04_Independent_Register/` contiene un archivo `CUSTODY_RESERVATION`, mientras `03_Reviewer_Custody/` está vacía. | OP-03 explica la relación. 03 es la ubicación reservada y 04 es el registro provisional del operador. |
| A-10 | Alta | OP-04 y OP-05 declaran fallos en C12 y C13 de la suite de custodia del ejercicio. | Hallazgo documental. Los informes registran que la suite aceptó una reversión coordinada y una duplicación de custodia. La comparación retrospectiva de OP-04 deja pendiente un ancla bajo control independiente. |

Las plantillas son documentos por completar. No se han fabricado autorizaciones, revisiones, entradas externas ni incidencias. Los originales se trataron como fuente de solo lectura y no se copiaron al repositorio.

## Validación de las correcciones

Comando reproducible desde la raíz del repositorio:

```sh
python3 scripts/auditar_documentacion.py
git diff --check
git fsck --full
```

El [comprobador](scripts/auditar_documentacion.py) revisa estructura requerida, documentos no vacíos en UTF-8, destinos de enlaces Markdown locales en formato `[texto](ruta)`, ID y estados de gates y casillas pendientes en gates cerrados. No analiza anclas, enlaces por referencia, URLs remotas ni la autenticidad o completitud de evidencias. Un resultado correcto no demuestra que los gates estén cerrados.

Resultados de la primera corrección, guardada en `607caf6`, con Python 3.12.14:

- Estructura y enlaces: 13 documentos Markdown, 29 enlaces locales y un gate; cero errores.
- `git diff --check` y `git fsck --full`: correctos.
- Copia temporal sin alteraciones: salida 0.
- Seis copias temporales con fallos introducidos por separado: documento requerido ausente, enlace roto, ID duplicado, estado inválido, cierre con casillas pendientes y enlace que sale del repositorio. Cada caso produjo salida 1 con el diagnóstico esperado.
- Ejecución del comprobador desde `/tmp`: correcta; la ubicación de trabajo no altera la raíz por defecto.

Los casos negativos se ejecutaron en directorios temporales eliminados al terminar; no se alteraron los documentos reales. No hay aplicación ni suite de pruebas funcionales de aplicación. El script es una comprobación documental local.

## Pruebas automatizadas del comprobador

Sobre la versión `607caf6` se añadió una [suite de 31 pruebas](tests/test_auditar_documentacion.py) reutilizable. Para ejecutarla desde la raíz:

```sh
python3 -B -m unittest discover -s tests -v
```

La primera ejecución obtuvo 22 pruebas correctas, ocho fallos de aserción y un error no controlado. Se corrigieron los nueve casos:

- Ejemplos de código tratados como datos reales: metadatos ficticios aceptados y casillas de ejemplo interpretadas como pendientes; además, falsos enlaces en código con dos acentos graves o bloques cercados con sangría y cierre más largo.
- Enlaces válidos con paréntesis en la ruta o título opcional rechazados por el análisis del destino.
- Campos `ID` o `Estado` repetidos aceptados sin detectar la ambigüedad.
- URL mal formada que interrumpía la auditoría con una excepción en lugar de producir un diagnóstico.

El comprobador omite ahora el código cercado y en línea también al leer metadatos de gates, interpreta los destinos de enlaces equilibrados y sus títulos, exige campos únicos y captura los errores de análisis de URL.

Resultado de la versión `0bf8e69`: 31 pruebas ejecutadas y correctas, sin fallos, errores ni omisiones. La comprobación de esa versión revisó 13 documentos, 31 enlaces locales y un gate, con cero errores. Las pruebas usan archivos temporales; no acceden a servicios externos.

Resultado del inventario inicial, registrado en `9a89f96`:

- 31 pruebas ejecutadas y correctas.
- Comprobador documental: 14 documentos, 39 enlaces locales, un gate y cero errores.
- `git diff --check` y `git fsck --full`: correctos.
- OneDrive: seis carpetas en la raíz; 01–03 vacías; dos archivos en 04 y uno en 05; los tres con una sola versión `1.0` observada.
- No se ejecutó ninguna operación de escritura sobre OneDrive.

En la revisión de las copias se comprobaron las tres coincidencias de tamaño y `quickXorHash`. Pasaron las 31 pruebas del repositorio y el comprobador revisó 14 documentos, 39 enlaces locales y un gate con cero errores. Los resultados de la suite de custodia se registran como hallazgos declarados por OP-04 y OP-05.

## Verificación de cierre

C-04 y C-05 están completados. El cierre de C-05 se apoya en la evidencia registrada en la ficha de GATE-000.

1. Felipe Tobar autorizó la auditoría documental interna de GATE-000 el 1 de diciembre de 2026.
2. Felipe Tobar confirmó que custodia los tres originales en las carpetas 04 y 05 de `OOE_Project_Control/`. El listado del cierre coincide con el inventario por nombre, tamaño y huella `quickXorHash`.
3. Después del retiro del vínculo de edición anónima, OneDrive mostró únicamente a Felipe Tobar como propietario de la raíz, 04, 05 y los tres originales auditados.

Si otra etapa o un tercero requiere revisión independiente, esa verificación se tramita con su propio alcance y evidencia. Los fallos C12 y C13 y el ancla independiente pendiente quedan registrados como hallazgos del ejercicio de simulación.

El propósito de `06_Recovery_Backup_2026-11-30/` sigue por determinar. La carpeta volvió a aparecer vacía en el inventario.

## Antecedente de organización

Sobre el commit inicial `9978d1d6a97bde6574174d00206d5ea71211e7ff`, la primera revisión identificó la ausencia de las cinco carpetas y del mapa dentro del repositorio. Esas correcciones y las guías quedaron incorporadas en `9795acc`. La integridad de Git, la estructura y los once enlaces locales de aquella versión se comprobaron entonces; esos resultados corresponden a aquella versión.

## Resultado y límites

GATE-000 queda cerrado para el alcance documental interno unipersonal. La revisión confirmó el alcance de simulación de los tres documentos inventariados. Las consultas de auditoría a OneDrive se realizaron en solo lectura.
