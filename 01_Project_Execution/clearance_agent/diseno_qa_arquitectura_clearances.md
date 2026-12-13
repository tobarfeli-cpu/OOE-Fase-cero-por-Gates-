# Diseño de QA Arquitectura y Clearances · REV00 · TEST_ONLY

Propuesta para revisión interna. El [Sistema de gestión de calidad de OOE](../../SISTEMA_CALIDAD.md) rige las decisiones, las liberaciones de Gate y la custodia. El W05 designado es el registro operativo del expediente. El Property Brief conserva su estructura y el [contrato de entrada G0](contrato_g0.md). La publicación operativa permanece bloqueada.

## Decisión de diseño

Usar una vista de trabajo derivada del W05 y del catálogo versionado. QA1 revisa arquitectura, instrucciones y evidencia de planos. QA2 revisa jurisdicción, coordinación, dependencias y documentos entre disciplinas y agencias. Las fases QA-1, QA-2 y QA-3 conservan su significado en el sistema de calidad. Cada revisión registra su ámbito y su fase de forma independiente.

| Dato o decisión | Registro que se reutiliza | Regla de enlace |
|---|---|---|
| Identidad, jurisdicción, alcance y revisión | Project Control, PB Issue y evidencia del predio | Proyecto + revisión + ámbito. Un cambio de alcance genera reevaluación de los hechos afectados. |
| Fuente, plano, hallazgo y respuesta de agencia | Evidence Register y archivos privados vinculados | Proyecto + Evidence ID, con origen, fecha y revisión cuando consten. Los 116 códigos canónicos pueden repetirse entre expedientes. |
| Dato faltante, responsable, próxima acción e historial | PB Pending, PB History, PB Guidance y Request Log cuando exista | Reutilizar únicamente si proyecto, jurisdicción, objeto y alcance coinciden. Conservar vínculos al clearance y a su evidencia. |
| Base normativa e instrucciones de arquitectura | PB Codes, Design Requirements y Architectural Design Brief | PB Code → DR mediante vínculo explícito, instrucción, criterio de verificación y controles AR/P existentes. G0 puede tener candidatos sin DR. |
| Resultado QA | Ficha de revisión existente, Sheet Review o registro de QA aplicable | Ítem, ámbito QA, fase, revisor, fecha, revisión, resultado y evidencia. Registrar observaciones sin alterar el estado de agencia. |
| Cierre, evidencia vigente y autorización | Gate Control, Permit Readiness y constancia de la decisión correspondiente | El cierre exige la comprobación y la decisión que ya establece el sistema de calidad. El diagnóstico conserva su carácter informativo. |

## Cuatro dimensiones independientes

| Dimensión | Ejemplos de estado | Evidencia para cambiar el estado |
|---|---|---|
| Aplicabilidad | Información insuficiente, candidato, exclusión justificada, requerido por autoridad, no requerido por autoridad | Hecho trazable y fuente de regla; una confirmación requiere documento vinculado de la autoridad. |
| Gestión del trámite | Por iniciar, en preparación, presentado, en revisión, respuesta recibida, cerrado conforme al procedimiento | Entregable, comprobante de presentación, respuesta o constancia de cierre, según la transición. |
| QA | Pendiente, observación, verificado en la revisión, volver a revisar | Revisor, criterio y evidencia en la misma revisión. QA1 y QA2 pueden registrar resultados distintos sobre el mismo ítem. |
| Disposición oficial | Sin disposición, requerido, no requerido, condicionado, aprobado, exento | Respuesta emitida para el proyecto, alcance, ítem y revisión pertinentes. Si la identidad o alcance difieren, registrar la aclaración. |

## Puntos de trabajo por Gate

Esta tabla describe entradas y salidas propuestas del agente. La autoridad de cada Gate y sus criterios de cierre permanecen en el sistema maestro.

| Gate | Trabajo observable | Salida para el coordinador |
|---|---|---|
| 0 | Leer identidad, autoridad, condiciones del predio y alcance. Evaluar lo documentado y registrar lo desconocido. | Matriz inicial de candidatos y pendientes de jurisdicción o datos. |
| 1 | Cotejar el Property Brief y resolver qué hallazgos necesitan DR. | Regla y evidencia por candidato; vínculos explícitos a PB Code y DR cuando existan. |
| 2 | QA1 verifica el impacto en diseño y láminas. QA2 revisa dependencias y coordinación. | Hallazgos, responsables y criterio de revalidación por revisión del plano. |
| 3 | Revisar el paquete técnico y el canal del trámite cuando el alcance y la autoridad estén sustentados. | Lista de documentos y faltantes vinculada al expediente. |
| 4 | Registrar la presentación y los comentarios de agencia cuando existan. | Número oficial, fecha, evidencia y acciones de corrección. |
| 5 | Conciliar la respuesta con el diagnóstico de la revisión correspondiente. | Previsto, retirado, nuevo, modificado o pendiente de aclaración con evidencia por diferencia. |
| 6 | Entregar al registro de cierre las disposiciones y condiciones comprobadas. | Trazabilidad para verificación, archivo e historial de decisiones. |

## Qué muestra la ficha del Project Coordinator

1. Ítem y revisión de la regla, jurisdicción, agencia y fuente oficial.
2. Aplicabilidad, gestión, QA1/QA2 y disposición oficial en campos distintos.
3. Evidencias con localizador, fecha de corte y motivo de elegibilidad, incertidumbre o exclusión.
4. Acción siguiente, responsable, dependencia, fecha objetivo y vínculo al pendiente existente.
5. Instrucción de diseño vinculada cuando la evidencia y los controles están documentados.
6. Diagnóstico anterior, resultado reevaluado y motivo del cambio, con referencias inmutables a las dos revisiones.

## Extensión mínima del W05, sujeta a prueba

El dashboard de conciliación es una vista de solo lectura. Para persistir un expediente con varias revisiones del mismo trámite, probar en una copia sintética una hoja Clearance Log únicamente si los registros actuales no pueden conservar de forma inequívoca la relación entre ítem, revisión, estado y disposición.

Campos propuestos: Clearance ID, procedimiento y versión, jurisdicción y agencia, revisión y fecha de corte, estado de aplicabilidad, estado de gestión, referencias de evidencia y de pendiente, referencia de revisión QA, referencia de disposición oficial y referencia a la fila anterior. Cada revisión incorpora una fila y conserva la anterior. El plano, documento y texto de respuesta siguen custodiados en sus registros existentes. Un cambio de estado QA o una nueva revisión del W05 requiere reevaluación de los vínculos afectados.

## Casos de verificación antes de un piloto operativo

| Prueba | Criterio de aceptación |
|---|---|
| G0 sin DR | El candidato conserva fuente y datos faltantes. Se puede continuar la investigación. |
| Evidencia vencida, futura o contradictoria | El resultado requiere información o aclaración y conserva la fila del hallazgo. |
| QA1 conforme y QA2 pendiente | Ambas evaluaciones quedan visibles; el estado de agencia conserva su evidencia. |
| Cambio de alcance o lámina | El diagnóstico anterior permanece consultable y el nuevo identifica hechos y vínculos afectados. |
| Respuesta con ítem omitido | El ítem se mantiene pendiente de aclaración. |
| Respuesta oficial en otra revisión | Se conserva en historial y se solicita confirmar su alcance antes de aplicarla al diagnóstico actual. |
| Unicidad y custodia | El W05 designado se mantiene como registro operativo único; la prueba verifica sus huellas y conserva los archivos privados fuera de Git. |

El [ensayo de conciliación](revision_qa_clearances.md) ya cubre parte de estos casos con fixtures. La correspondencia del catálogo BOE con los Evidence IDs es propuesta y requiere revisión por expediente. Los controles AR/P y las correspondencias auxiliares del anexo LA County REV00 pueden referenciarse cuando la relación está documentada; esta propuesta conserva sus definiciones y aplicabilidad. La prueba con respuesta oficial y la aceptación de cualquier extensión del W05 permanecen pendientes.

## Resultado del ensayo con hojas existentes

El [ensayo de registros QA](../../tests/test_w05_boe_qa_registers.py) utiliza un W05 sintético de LA City con el ítem 04 del CSW. Sheet Review conserva F01 y la revisión arquitectónica verificada, Design Requirements conserva la instrucción y su vínculo a F01, y Request Log conserva un requerimiento de coordinación abierto que comparte el Evidence ID de descarga. El diagnóstico del clearance permanece en candidato preliminar, Gate Control conserva su criterio pendiente y la disposición municipal queda vacía.

La prueba detectó que Project Control.Mode podía ocultar Current issue al formar la referencia de revisión. El lector ahora da precedencia a la revisión de PB Issue, seguida de Current issue, con Mode como respaldo para los libros sintéticos existentes. En el ensayo, la evidencia queda trazada a SIM-REV01.

**Decisión para esta fase.** Las hojas existentes bastan para conservar los tres resultados del ensayo sin una hoja Clearance Log. El ámbito QA1 y el ámbito QA2 se identificaron por el papel de los registros de prueba. Antes de automatizar una asociación en expedientes reales, se requiere un vínculo explícito por clearance y revisión. Compartir un Evidence ID por sí solo puede ayudar a recuperar registros, pero no valida que correspondan al mismo trámite. Se mantiene pendiente decidir cómo persistir ese identificador si el modelo existente resulta insuficiente en un piloto autorizado.

## Ensayo de vínculo a instancia y revisión

La [prueba de vínculo explícito](../../tests/test_w05_boe_qa_registers.py) añade campos opcionales únicamente al W05 sintético. Sheet Review y Request Log pueden declarar Clearance ID y Clearance revision. Sheet Review agrega QA scope con QA1 o QA2. El identificador de ensayo contiene el procedimiento y la instancia, por ejemplo `LA-BOE-04:SIM-01`. El proyecto viene del W05 y la revisión vigente de PB Issue o de Current issue en Project Control. Mode no suple la revisión en este ensayo.

El [lector de vínculos](../../scripts/w05_boe_qa_links.py) recupera únicamente filas ligadas al identificador exacto. Una fila de otra revisión se conserva visible como histórica. Una fila con vínculos incompletos se muestra con esa condición. Las filas que solo comparten Evidence ID o pertenecen a otra instancia no se asocian al clearance. Los identificadores ambiguos bloquean la lectura del conjunto vinculado. Una solicitud de coordinación mantiene el estado registrado sin convertirse en una revisión QA2.

```bash
python -B scripts/w05_boe_qa_links.py W05-SYN-QA.xlsx LA-BOE-04:SIM-01 \
  --cutoff 2026-12-13 --test-only
```

**Decisión para TEST_ONLY.** Ensayar estos campos opcionales dentro de las hojas existentes antes de considerar una hoja Clearance Log. La aprobación del formato y de las convenciones para expedientes operativos sigue pendiente del piloto autorizado. El diagnóstico mantiene publicación bloqueada y disposición municipal vacía.

### Conflictos dentro del vínculo QA

Una revisión puede indicar la revisión actual en Clearance revision y otra distinta en Rechecked issue. El lector muestra ese caso como conflicto de revisión y conserva ambas referencias. Una marca de Verified en Sheet Review requiere la revisión comprobada, el dato del revisor y fecha, y la referencia de cierre para presentarse como vigente. Si falta cualquiera, el dashboard muestra «Verificación sin respaldo documentado» y conserva el estado que estaba anotado en el libro. Un ID duplicado en la misma hoja, incluso en otra instancia, impide resolver la referencia. Estos controles no alteran la disposición de autoridad, los estados del W05 ni la decisión de Gate.
