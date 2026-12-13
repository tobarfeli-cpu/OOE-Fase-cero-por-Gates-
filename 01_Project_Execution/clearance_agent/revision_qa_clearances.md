# Revisión QA de clearances · Propuesta TEST_ONLY

El W05 designado conserva el expediente. La ficha diagnóstica referencia su evidencia y la revisión del catálogo. Las demostraciones reproducibles de LA-BOE-03 y LA-BOE-04 leen W05 sintéticos y mantienen publication = BLOCKED.

## Qué se revisa por clearance

| Registro | Contenido | Responsable de revisión |
|---|---|---|
| Aplicabilidad preliminar | Jurisdicción, hechos, Evidence IDs, hoja y fila, fecha de corte, regla y fuente. Identificar datos faltantes, conflictos y motivo de exclusión. | QA1 revisa hechos de arquitectura y sus controles. QA2 revisa la jurisdicción, dependencias y coordinación. |
| Progreso del trámite | Responsable, próximo paso, dependencia y evidencia de seguimiento. | Project Coordinator. |
| Resultado de revisión QA | Revisor, fecha, hallazgo, referencia y acción. Registrar los ámbitos QA1 y QA2 por separado de las fases QA-1, QA-2 y QA-3. | Revisor asignado según alcance. |
| Disposición de autoridad | Emisor, proyecto, número o referencia, fecha, documento y plazo o condición cuando conste. | La autoridad emite la disposición. OOE comprueba su correspondencia con el expediente. |

La revisión QA valida el respaldo del diagnóstico. Una simulación puede sustentar una investigación posterior. En el prototipo, la disposición municipal queda vacía y la decisión de avance del Gate permanece en el sistema de calidad vigente.

## Casos de aceptación

| Caso | Resultado esperado |
|---|---|
| LA-BOE-03, ítem CSW presente y registro explícito de dirección nueva | Candidato preliminar con fuente y fila de evidencia. |
| LA-BOE-04, ítem CSW presente y descarga documentada | Candidato preliminar con fuente y fila de evidencia. |
| Dato clave ausente o evidencia inelegible por fecha | Información insuficiente cuando ningún otro hecho admisible satisface la regla. Conservar la fila y el motivo de fecha si existe registro. |
| LA-BOE-04, evidencia explícita de que no hay descarga a calle | Exclusión en la simulación con evidencia rastreable. |
| Evidencia admisible en el día exacto de vencimiento | Evaluar el dato dentro del corte. |

Las fechas opcionales vacías siguen admitidas en los fixtures sintéticos. Si se suministra una fecha, se comprueba el formato, su relación con el corte y la coherencia del intervalo. Un uso operativo exigiría acordar los campos de fecha obligatorios y validar un expediente autorizado. El próximo ensayo debe incluir cambio de alcance y una respuesta de autoridad identificada como fixture, con registro de diferencias e historial.

## Ensayo de reevaluación y conciliación

El [ensayo de conciliación](../../scripts/w05_boe_reconciliation_demo.py) lee dos versiones sintéticas del mismo W05. La descarga a calle de 04 pasa de candidata a excluida, mientras la condición de dirección de 03 permanece igual. El diagnóstico conserva las dos huellas, los resultados por revisión y sus referencias de evidencia. La respuesta de prueba identifica proyecto, jurisdicción y huella de la versión evaluada.

| Diferencia del ensayo | Revisión QA |
|---|---|
| Ítem 03 previsto y requerido en el fixture | Cotejar la coincidencia y su referencia. |
| Ítem 04 retirado tras el cambio y declarado no requerido en el fixture | Conservar el resultado anterior y la razón del cambio. |
| Ítem 17 incorporado en el fixture | Registrar el nuevo candidato para investigación. |
| Requisito del fixture que contradice una exclusión | Revisar la discrepancia antes de proponer un trámite. |
| Ítem omitido o modificado en el fixture | Pedir aclaración cuando esté omitido y citar el cambio cuando esté modificado. |

Para ejecutar el ensayo desde la raíz del repositorio:

```bash
python -B -m unittest discover -s tests -p test_w05_boe_reconciliation_demo.py
```

El comparador solo acepta respuestas identificadas como fixtures sintéticos. La salida mantiene la disposición municipal vacía y la publicación bloqueada. Conserva las dos revisiones como diagnóstico y deja al W05 designado como fuente del expediente.

## Dashboard local del ensayo

El mismo comparador genera un HTML autónomo y de solo lectura. Desde la raíz del repositorio, ejecutar con las dos revisiones sintéticas y el fixture:

```bash
python -B scripts/w05_boe_reconciliation_demo.py antes.xlsx despues.xlsx respuesta-fixture.json \
  --cutoff 2026-12-13 --test-only --format html > revision-qa.html
```

Abrir el HTML en el navegador. Buscar por ítem o combinar los filtros de comparación y cambio de aplicabilidad. Abrir «Ver evidencia» en una fila para consultar las dos revisiones, Evidence IDs, hoja y fila, fuente BOE y referencia de la respuesta ficticia. Las huellas de las dos revisiones se muestran al pie de la tabla. La salida JSON se conserva como predeterminada. El dashboard lee el diagnóstico y no crea un registro operativo adicional.

### Cobertura de las cinco reglas con W05 sintético

El lector admite selección explícita de 03, 04, 11, 13 y 17. Cada regla requiere la presencia documentada de su ítem CSW y el hecho declarado en el catálogo. Los casos se basan en hallazgos sintéticos «Yes» o «No» con referencia y estado verificado. Una fila ausente deja el dato desconocido.

| Ítem | Evidencia de CSW | Evidencia del hecho |
|---|---|---|
| 03 · Dirección | SIM-CSW-03 | SIM-SCOPE o SIM-ADDRESS |
| 04 · Descarga a calle | SIM-CSW-04 | SIM-STREET-DRAINAGE |
| 11 · Bicicletas en derecho de vía | SIM-CSW-11 | SIM-BICYCLE-ROW |
| 13 · Descarga a servidumbre pluvial | SIM-CSW-13 | SIM-STORM-DRAIN-EASEMENT |
| 17 · Cauces | SIM-CSW-17 | SIM-WATERCOURSE |

Para evaluar un ítem, pasar `--procedure LA-BOE-11` al lector de demostración. En el comparador, repetir `--procedure` por cada ítem que deba evaluarse en las dos revisiones. La selección predeterminada sigue siendo 03 y 04. Si el fixture requiere un ítem evaluado con evidencia insuficiente, el dashboard pide aclaración. Un ítem requerido que queda fuera de la selección se muestra como nuevo en la comparación.

### Vínculos QA por instancia dentro del dashboard

Para incluir los registros vinculados al W05 de la segunda revisión, agregar `--clearance-id LA-BOE-04:SIM-01` al comando de salida HTML. Repetir la opción para mostrar varias instancias evaluadas. Los vínculos deben coincidir con la huella, el proyecto y el diagnóstico de la revisión actual mostrada.

Dentro de «Ver evidencia» se muestran el ámbito QA1 o QA2 y el estado registrado, la revisión y la fila de origen. Los resultados de otras revisiones y los vínculos incompletos tienen indicación visible. Las solicitudes del Request Log se presentan como solicitudes de coordinación. La columna QA de la tabla resume la revisión de la diferencia de conciliación; permanece independiente de esos registros vinculados.
