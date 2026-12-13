# Paso 7C · Motor experimental de aplicabilidad y cobertura

El lector conserva el W05 como fuente única. El motor de aplicabilidad recibe una vista de Evidence Register, un dictamen preliminar de pertinencia, hechos con valores explícitos o desconocidos y reglas declarativas versionadas. Consume un corte fijo, genera diagnóstico determinista y conserva publication = BLOCKED. El informe privado y los parámetros de los expedientes de validación quedan fuera de Git.

| Capa | Contrato |
|---|---|
| Evidencia | Un ID conserva ubicación, revisión, estado, fuente, hallazgo, consulta y vigencia. La disponibilidad exige hallazgo registrado; la ruta de un archivo por sí sola se conserva como localizador. La elegibilidad exige pertinencia, fuente, fecha y decisión de reutilización. La suficiencia exige además estado verificado y un cotejo explícito para la decisión acotada. |
| Clasificación | Una evidencia puede tener varias banderas, incluidas EXPIRED, CONFLICTING y REQUIRES_SPECIALIZED_RESEARCH. La pertinencia sin resolver queda UNASSESSED. NOT_RELEVANT requiere un fundamento de alcance. |
| Reglas | ID, versión, naturaleza, asunto, condiciones, excepciones, dependencias, Evidence IDs, agencia cuando se conoce y prioridad. Las condiciones comparan valores explícitos; un valor desconocido conserva la incertidumbre. La evaluación no escribe ni deduce por patrón de nombre una obligación municipal. |
| Aprobación | Un registro oficial verificable debe corresponder a proyecto, jurisdicción, alcance, agencia y regla. Una regla con condición o excepción desconocida queda pendiente. Gestión, aplicabilidad y acción son campos distintos. |
| Duplicidad | Requiere identidad completa de proyecto, jurisdicción, APN, agencia, asunto, evidencia, solicitud, permiso, alcance y revisión. La coincidencia de agencia conserva los asuntos diferentes por separado. |

La cobertura de revisión usa IDs examinados / registrados. La cobertura de información usa IDs relevantes con hallazgo / IDs relevantes. La reutilización usa elegibles consumidos por las reglas / elegibles. La suficiencia usa relevantes suficientes para la decisión acotada / relevantes. La duplicidad usa propuestas equivalentes suprimidas / propuestas cotejadas. Se usa N/A con denominador cero. Las revisiones equivalentes del mismo proyecto se cotejan físicamente y se cuentan una sola vez en los KPI.

La validación mantiene 142 pruebas previas y añade 13 sintéticas sobre relevancia, vigencia, suficiencia, conflictos, requisitos técnicos, estudios, permisos separados, excepciones, datos desconocidos, duplicidad, alcance, aprobación e idempotencia. Las decisiones sobre pertinencia en la matriz privada son propuestas para revisión del coordinador. El Paso 7D puede validar fuentes, disparadores y dependencias por caso. Conviene mantener pendientes los clearances municipales y la elección de estudios hasta disponer de evidencia específica.
