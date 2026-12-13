# Clearance Agent V0.1 · Contrato de entrada para G0

Propuesta TEST_ONLY para revisión. Publication = BLOCKED.

El agente recibiría una fotografía del expediente identificada por Project ID, revisión y fecha de corte. Un proyecto en G0 puede carecer de planos o Design Requirements. Ambos vínculos son opcionales. La identificación de una agencia responsable exige jurisdicción y competencia sustentadas para la condición que se evalúa.

| Grupo | Campos |
|---|---|
| Identidad | Project ID, revisión, dirección, APN, jurisdicción real documentada y organismo competente cuando se conoce. |
| Alcance | Tipo de proyecto, alcance existente y propuesto, áreas con unidad y base de medición, unidades existentes y propuestas, demolición completa o parcial y su alcance. |
| Planeamiento | Zoning, overlays con nombre y revisión, historicidad del predio, distrito o inventario y decisión documentada cuando exista. |
| Condiciones | Fire, flood, geotechnical, grading, right-of-way (ROW), utilities y vegetación. Registrar el hallazgo específico y su capa o registro. |
| Historial | Antecedentes de permisos, números y estados documentados, planos o finales asociados, discrepancias y preguntas pendientes. |
| Vínculos opcionales | Referencias a planos, DR, Evidence ID, PB Pending, PB Codes y registros de alcance. |

Cada dato se representa con **valor**, **estado** y **procedencia**. Puede tener unidad, fecha de consulta, vigencia y condición de aplicabilidad. Estados sugeridos: known, unknown, conflicting, not_applicable. Para unknown, conservar valor nulo y describir la evidencia faltante. Para conflicting, conservar cada versión y su fuente. Para not_applicable, exigir justificación. La procedencia contiene Evidence ID o localizador estable, autoridad emisora, revisión, fecha y hoja/fila o equivalente. Los datos declarados y confirmados conservan su tipo de fuente y limitaciones.

El diagnóstico puede proponer investigación, verificación documental o coordinación técnica con el material disponible. Un clearance confirmado requiere determinación verificable de la autoridad correspondiente al caso, condición y alcance actuales. Solo se consolidan propuestas que comparten proyecto, jurisdicción, agencia, permiso, trámite y condición concreta de activación. Cada propuesta conserva todos los DR y evidencias relacionados. G0 admite una lista de DR vacía.

Para ejecutar el diagnóstico previo al Property Brief:

    python -B scripts/w05_reconciliation.py /ruta/privada/W05.xlsx --cutoff AAAA-MM-DD --test-only

El comando lee y verifica huellas, emite JSON de diagnóstico y mantiene bloqueada la publicación. El generador de Property Brief conserva su punto de entrada y sus salidas. Los expedientes y diagnósticos con datos de clientes se custodian fuera de Git.

El Paso 7A deberá validar este contrato con casos sintéticos incompletos, jurisdicciones superpuestas y revisiones de alcance. La decisión de incorporar el control de publicación al generador requiere revisar qué conciliaciones son obligatorias para cada destino documental.
