# Paso 7A · Integración progresiva TEST_ONLY

## Responsabilidades

| Actividad | Dueño | Uso compartido y validación |
|---|---|---|
| Dirección, APN, jurisdicción administrativa y autoridades territoriales | A · Property Brief | C · Identidad y procedencia disponibles para el agente. D · Coordinator resuelve discrepancias. |
| Zoning, General Plan, overlays, histórico, Fire Hazard, flood, geotecnia y aeropuerto | A · Property Brief | C · Hallazgos parcelarios y capas fechadas. E · Especialistas interpretan límites y condiciones técnicas cuando aplica. |
| Mejoras existentes, permisos anteriores, CO, servicios, easements, ROW, árboles y ambiente | A · Property Brief | C · El agente reutiliza hechos y evidencia. E · Validación profesional cuando corresponde a título, levantamiento, ingeniería o diseño. |
| Alcance recibido y características del predio | A · Property Brief | C · Alcance versionado. D · Coordinator concilia la versión aplicable. |
| Activación, excepciones, agencia tramitadora, procedimiento, formulario y expediente mínimo | B · Clearance Agent | C · Fuente oficial y referencias F12. D · Coordinator revisa aplicabilidad. |
| Tasa y plazo documentados, dependencias, secuencia, momento e impacto sobre diseño | B · Clearance Agent | E · Profesional valida consecuencias técnicas. D · Coordinator valida cronograma y responsables. |
| Solicitar información, priorizar intervención y controlar pendientes | D · Project Coordinator | B · El agente genera una propuesta. A/C · Reusar PB Pending, PB Actions, PB Guidance, PB History y Request Log. |
| Evidencia de cierre y disposición escrita | D/E · Coordinator y profesional según alcance | B · Identifica documento esperado. C · F12 conserva la evidencia. La autoridad conserva su decisión. |

La revisión del PR #18 encontró el contrato de lectura con PB Issue, PB Codes, PB Pending, PB Actions, PB Guidance, PB History y Design Requirements. El diagnóstico 6B coteja IDs explícitos con Sheet Review y Evidence Register. Se localizaron referencias a W04 en índices, pero queda por confirmar su versión y disposición concreta para el piloto. No se asignan funciones a W04 por inferencia. W05 sigue siendo el registro operativo único.

El prototipo anterior incluía investigación predial en su función de rutas y en el intake. Esa responsabilidad se mantiene en Property Brief. Esta integración consume una proyección de Evidence Register por ID y deja al agente los faltantes especializados. Se preservan prototipo, generador y controles. PB Codes mantiene su propósito normativo, Design Requirements y Sheet Review conservan la coordinación de diseño, F12 conserva evidencia oficial de clearances y P20 sigue siendo la comprobación integral de preparación de presentación. Gate Control queda fuera del procesamiento.

```mermaid
flowchart LR
    PB[Property Brief: investigación general] --> ER[Evidence Register y W05 designado]
    ER --> V[Vista compartida de solo lectura]
    V --> EV[Evento local TEST_ONLY]
    EV --> R[Reglas afectadas por dependencia]
    R --> D[Diagnóstico y solicitudes propuestas]
    D --> C[Project Coordinator y revisión profesional]
    C -. revisión humana .-> PB
```

## Contrato de intercambio 1.0

La API local recibe un evento, las reglas del escenario y una vista de referencias de evidencia; puede recibir el resultado diagnóstico previo y pendientes vigentes de origen. La proyección puede serializarse para reanudar una prueba. Sus datos son derivados y el procesamiento no crea ni actualiza un archivo operativo.

| Bloque | Campos |
|---|---|
| Identidad y dato | Project ID, Evidence ID de origen, categoría, campo, valor y unidad opcional. Conservar valores desconocidos como nulos. |
| Procedencia | Fuente, URL o referencia, documento, página, fecha de consulta, vigencia inicial y vencimiento si se conocen, investigador y revisión de origen. |
| Aplicabilidad | Contexto aplicable en pares campo/valor, dependencias obligatorias, consumidores, suficiente para la decisión y motivo de actualización. La vista conserva las evidencias cuyo alcance no coincide para diagnóstico; el evaluador las excluye de reutilización. |
| Verificación | VERIFIED, PENDING, UNKNOWN, CONFLICTING, EXPIRED y NOT_APPLICABLE. El último exige motivo dentro de una evidencia sustentada. Un vencimiento declarado o anterior al corte produce propuesta de actualización. |
| Solicitud propuesta | ID estable por proyecto, contexto y campo. Motivo, clearances afectados, evidencia esperada, decisión pendiente, prioridad, responsable, fuente recomendada, ruta y estado TEST_ONLY. Las solicitudes vigentes de origen o la evidencia PENDING evitan repetir la petición. |
| Salida | Clearance ID, proyecto, permiso si existe, jurisdicción, agencia, trámite, activador, evidencias reutilizadas/faltantes, investigación especializada, justificación, fuente, responsable, prioridad, dependencias, documentos, costo y plazo documentados si existen, impacto, próxima acción y revisión. Aplicabilidad, gestión y aprobación son campos independientes. |

La comprobación de reutilización contrasta proyecto, condiciones aplicables, dependencias, vigencia, procedencia, revisión, suficiencia y desacuerdos. Una fecha de vencimiento desconocida se conserva vacía. Se reutiliza solo si la vista de origen certifica suficiencia, con fecha de consulta y procedencia identificable. Para el piloto, quien construya la vista debe vincular cada evidencia parcelaria a APN, jurisdicción y alcance cuando condicione su aplicación. Las decisiones son REUSE_EXISTING_EVIDENCE, REQUEST_MISSING_INFORMATION, REFRESH_EXPIRED_EVIDENCE, RESOLVE_CONFLICT y SPECIALIZED_RESEARCH_REQUIRED. Las propuestas son locales y no se registran en PB Pending, PB Actions ni Request Log.

## Eventos y dependencias

| Evento interno | Delta habitual | Reevaluación |
|---|---|---|
| PROJECT_INTAKE_RECEIVED | Identidad, dirección y alcance disponibles | Inicializa el catálogo del escenario. |
| JURISDICTION_VERIFIED | Jurisdicción sustentada | Reglas dependientes de jurisdicción y evidencia ligada a ella. |
| PARCEL_VERIFIED | APN y hallazgos recibidos | Reglas dependientes del predio y hallazgos modificados. |
| ZONING_UPDATED | Zoning, General Plan u overlay | Reglas que declaran dependencia de los campos modificados. |
| HAZARDS_UPDATED | Fire, flood, geotecnia u otros riesgos | Solo reglas que consumen las condiciones modificadas. |
| EXISTING_CONDITIONS_UPDATED | Mejoras, servicios, ROW o easements | Solo reglas que consumen esas condiciones. |
| PERMIT_HISTORY_UPDATED | Permisos anteriores, finales o CO | Solo reglas que dependen de dichos antecedentes. |
| SCOPE_UPDATED | Alcance y condiciones vinculadas | Reglas sensibles al alcance y a la evidencia que pierde aplicabilidad. |
| EVIDENCE_UPDATED | Sustitución de la proyección de fuentes de un campo | Consumidores del campo. También se detecta el cruce de una fecha de consulta o vigencia al avanzar la fecha de corte. |
| PROPERTY_BRIEF_REVISED | Nueva revisión con delta declarado | Reglas afectadas por el delta. La revisión por sí sola conserva resultados válidos anteriores. |

Los eventos identifican la causa registrada. La selección depende del delta y las dependencias declaradas, por lo que el nombre del evento no amplía el conjunto de reglas. Un ID con carga idéntica permite reanudar sin repetir la mutación. Un ID reutilizado para otra carga se rechaza. Cuando se reevalúa, la versión anterior del resultado se conserva con la causa y estado REVIEW_REQUIRED.

## Ejecución sintética verificada

| Evento | Evidencias reutilizadas / disponibles | Investigación especializada nueva / propuestas | Reglas reevaluadas / total | Reglas conservadas / total | Decisiones reutilizadas o solicitudes duplicadas evitadas / decisiones evaluadas | Tiempo local |
|---|---:|---:|---:|---:|---:|---:|
| Intake con dirección | 0/0 | 0/6 | 3/3 | 0/3 | 6/12 | 0.244 ms |
| APN, jurisdicción y alcance con tres evidencias | 3/3 | 0/0 | 3/3 | 0/3 | 3/3 | 1.221 ms |
| Cambio de Fire Hazard | 1/3 | 1/1 | 1/3 | 2/3 | 1/2 | 0.182 ms |

En el intake, seis propuestas consolidadas resultaron de doce decisiones de entrada. Solo la pregunta de alcance quedó marcada como intervención del usuario en este ejemplo; el resto se dirige a Property Brief o coordinación. Al incorporarse Fire Hazard, Historic y Sewer, las evidencias se reutilizaron. Al cambiar Fire Hazard, se mantuvieron los resultados de Historic y Sewer y se propuso únicamente investigar el procedimiento de Fire. En los tres eventos hubo 3/3 resultados con revisión y justificación, cero pendientes previamente abiertos y cero actualizaciones por vencimiento. Los escenarios 07 y 15 sí prueban respectivamente vencimiento y solicitud previamente abierta. Los tiempos corresponden a una ejecución local sintética y los conteos de ahorro se limitan a decisiones que el simulador evitó repetir. Un denominador de cero indica que no hubo oportunidades de esa clase.

## Pruebas y cierre

| Estado | Escenarios |
|---|---|
| PASS | 01 dirección; 02 jurisdicción; 03 zoning; 04 histórico; 05 Fire Hazard; 06 reutilización; 07 vencimiento; 08 conflicto registrado; 09 faltantes. |
| PASS | 10 cambio de alcance; 11 jurisdicción; 12 APN; 13 Fire; 14 Historic; 15 pendiente previo; 16 varias agencias; 17 varios clearances. |
| PASS | 18 revisiones; 19 sin planos o DR; 20 sin W05; 21 repetición idempotente; 22 deduplicación de solicitudes; 23 otro proyecto; 24 reanudación; 25 dos fuentes contradictorias. |
| PASS | 105 pruebas existentes y 25 nuevas. |
| PENDING | Cotejar el mapeo de la proyección con W04 y un W05 de piloto autorizado. Verificar el catálogo real y sus dependencias antes de interpretar resultados como requisitos. |
| FAIL | Ninguno en la suite final. |

Riesgos para 7B: una dependencia omitida puede conservar un resultado que deba revisarse; una evidencia sin contexto parcelario fiable puede inducir una reutilización incorrecta; el flujo actual depende de que la entrada marque correctamente los pendientes e identifique la revisión. La arquitectura se limita a datos suministrados, sin fuentes externas ni actuación municipal. Los ejemplos emplean agencias sintéticas. GO para una prueba controlada de proyección y dependencias desde Property Brief, con revisión humana. NO-GO para escritura W05, aprobaciones, consultas automáticas o publicación.
