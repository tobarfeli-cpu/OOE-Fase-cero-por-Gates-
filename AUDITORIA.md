# Auditoría del repositorio y su relación con OneDrive

Fecha de actualización: 1 de diciembre de 2026.

## Revisión actual

Trabajo registrado en [GATE-000](01_Project_Execution/GATE-000-auditoria-inicial.md). Esta continuación parte del commit `0bf8e69d8211c42ae03deebff3462eed8e20ce33`, cabecera del PR #1 al iniciar la revisión, con el checkout limpio. La revisión anterior partió de `9795accb711709fde651d671f856568b8784a236`.

Se inspeccionó la carpeta `OOE_Project_Control/` mediante el conector de OneDrive sin modificarla. Se revisaron su inventario, metadatos, huellas informadas por el proveedor, historiales de versiones y permisos. El cuerpo de los tres Markdown externos no fue extraíble: la descarga quedó bloqueada por la política de salida del entorno y el navegador cloud no pudo abrir OneDrive. Esta auditoría no certifica controles de una organización ni el contenido semántico de esos archivos.

## Hallazgos y acciones

Las prioridades indican el orden de trabajo documental, no una clasificación de vulnerabilidades de software.

| ID | Prioridad | Evidencia al comenzar | Acción y estado |
| --- | --- | --- | --- |
| A-01 | Media | El informe anterior describía la revisión del commit inicial `9978d1d`, sin distinguirla de la versión ya organizada `9795acc`. | Corregido: este informe identifica la entrada de la revisión actual y conserva el antecedente por separado. |
| A-02 | Media | Las cinco guías pedían campos por registro, pero no existían plantillas para completarlos. | Corregido: añadidas cinco plantillas enlazadas desde sus guías, con campos pendientes explícitos. |
| A-03 | Media | El README describía trabajo por gates; no había ningún gate que registrara las acciones y sus criterios. | Corregido para esta revisión: creado GATE-000 con alcance, criterios, evidencias y pendientes. Sigue abierto. |
| A-04 | Media | La validación de enlaces se había ejecutado como comando temporal; no había comprobador reutilizable en Git. | Corregido: añadido un comprobador sin paquetes externos, con salida de error ante problemas detectados. |
| A-05 | Alta | El repositorio afirmaba que solo se conocía una captura y que no había acceso a inventario o permisos de OneDrive. | Corregido parcialmente: el [inventario observado](ONEDRIVE_INVENTARIO.md) registra seis carpetas, tres archivos, versiones y permisos. Falta revisar el cuerpo de los tres archivos. |
| A-06 | Alta | Se esperaba encontrar autorizaciones, registros de custodia y evidencia de independencia en las carpetas externas. | Comprobado como pendiente: 02 y 03 están vacías. Los tres archivos de 04 y 05 están marcados `TEST_ONLY`; sus contenidos y aplicabilidad no están verificados. |
| A-07 | Alta | La raíz de OneDrive tiene un enlace de edición anónima sin caducidad, heredado por las cinco carpetas y los tres archivos. | Registrado, no corregido externamente: el control observado no acredita custodia, integridad ni independencia. El enlace no se reproduce en Git. |
| A-08 | Media | La raíz contiene `06_Recovery_Backup_2026-11-30/`, fuera del mapa de cinco carpetas, y estaba vacía. | Documentado como elemento adicional pendiente de determinar; no se añadió una sexta carpeta normativa al repositorio sin conocer su función. |
| A-09 | Media | `04_Independent_Register/` contiene un archivo `CUSTODY_RESERVATION`, mientras `03_Reviewer_Custody/` está vacía. | Documentada la desalineación nominal. No se declara error de ubicación sin leer el contenido ni se mueve el original. |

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

Resultado de esta continuación, antes de crear el commit:

- 31 pruebas ejecutadas y correctas.
- Comprobador documental: 14 documentos, 39 enlaces locales, un gate y cero errores.
- `git diff --check` y `git fsck --full`: correctos.
- OneDrive: seis carpetas en la raíz; 01–03 vacías; dos archivos en 04 y uno en 05; los tres con una sola versión `1.0` observada.
- No se ejecutó ninguna operación de escritura sobre OneDrive.

## Pendientes externos y criterio de cierre

1. Leer el cuerpo de los tres Markdown originales y comprobar identificadores, afirmaciones, firmas o responsables y aplicabilidad; los metadatos por sí solos no bastan.
2. Aportar originales de autorización y registros de revisión/custodia aplicables: las carpetas 02 y 03 estaban vacías.
3. Identificar el registro realmente independiente y demostrar separación de funciones, control de escritura e historial; la edición anónima heredada no satisface ese criterio.
4. Determinar el propósito y alcance de `06_Recovery_Backup_2026-11-30/` y aclarar la ubicación del archivo `CUSTODY_RESERVATION`.
5. Tratar los documentos `TEST_ONLY` como pruebas hasta que exista evidencia explícita de que son aplicables a un gate real.

Las evidencias externas siguen sin verificarse semánticamente. GATE-000 mantiene C-04 y C-05 pendientes; para cerrarlo habrá que aportar y verificar los controles anteriores o justificar explícitamente un cambio del alcance.

## Antecedente de organización

Sobre el commit inicial `9978d1d6a97bde6574174d00206d5ea71211e7ff`, la primera revisión identificó la ausencia de las cinco carpetas y del mapa dentro del repositorio. Esas correcciones y las guías quedaron incorporadas en `9795acc`. La integridad de Git, la estructura y los once enlaces locales de aquella versión se comprobaron entonces; esos resultados corresponden a aquella versión.

## Resultado y límites

La continuación corrige las afirmaciones obsoletas del repositorio, añade un inventario externo reproducible y registra el riesgo de edición anónima. La auditoría de evidencias y controles de OneDrive permanece abierta porque no se pudo leer el cuerpo de los tres originales y los permisos observados no demuestran separación. Esta revisión no sincroniza archivos ni altera OneDrive.
