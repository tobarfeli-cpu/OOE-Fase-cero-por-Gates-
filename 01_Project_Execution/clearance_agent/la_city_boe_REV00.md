# Paso 8A.1 · Catálogo BOE de Los Ángeles

13 de diciembre de 2026 · TEST_ONLY · publication = BLOCKED

El catálogo JSON REV00 es la fuente estructurada. El Excel es una vista de auditoría generada a partir de esa revisión. Ninguna regla ni permiso relacionado está habilitado.

## Alcance de la investigación

Se cotejaron las dos páginas públicas del índice CSW. La primera muestra 12 fichas y la segunda 10. Se recuperaron los cuerpos de las 22. La ficha 00 es el marco CSW/PCIS, y la ficha 18 dice expresamente que ya no se usa, sin identificar en esa ficha fecha o sustitución. El índice incluye 17 Watercourse, 20 Marquee Approval, 21 Street Frontage y 22 LID. El número 19 no apareció en las dos páginas. El resumen 00 menciona CPIO y remite a las matrices de Planning. Se deja como referencia, sin ficha CSW independiente identificada. [Índice CSW](https://permitmanual.engineering.lacity.gov/building-safety-clearances/technical-procedures/clearance-summary-worksheet-clearances) · [Segunda página](https://permitmanual.engineering.lacity.gov/building-safety-clearances/technical-procedures/clearance-summary-worksheet-clearances?page=1)

El índice padre separa CSW de ACOS. Se recuperaron cinco fichas ACOS de ocupación, dedicación, permisos abiertos, sewer e inundación y se registraron como referencias complementarias. No comparten el mismo acto administrativo que un clearance previo al permiso. El inventario siguió además materiales de referencia y enlaces seleccionados a Hillside Referral, Sewer Permit, Dedication Processing, tarifario, flood, LID y portales. La cobertura se limita al índice CSW observado y las fuentes complementarias inventariadas. [Índice ACOS](https://permitmanual.engineering.lacity.gov/building-safety-clearances/technical-procedures/acos-clearances)

| Resultado | Cantidad |
|---|---:|
| Referencias iniciales | 19 |
| Fuentes inventariadas, incluidos índices | 51 |
| Respuestas 200 | 47 |
| Cuerpos o secciones de contenido cotejados | 37 |
| Accesos incompletos | 4 |
| Fichas CSW | 22 |
| Procedimientos descritos, excluido marco 00 e ítem 18 | 20 |
| Reglas de simulación acotada | 5 |
| Fichas con excepción o límite documentado | 22 |
| Formularios o checklist localizados por nombre | 4 |
| Importes de tarifa vigente confirmados | 0 |
| Mapeos de Property Brief propuestos | 21 |
| Dependencias explícitas en catálogo | 16 |
| Fichas pendientes de revisión humana | 22 |

Las observaciones de límites y excepciones en fichas no certifican vigencia de la norma. No se pudo recuperar HTTP útil del Handbook LADBS o del PDF de Ord. 186481 (503), del Stormwater Observation Report (403), ni del contenido legislativo enlazado para 22-0600-S54 (202). La ficha BOE LID sí proporciona la fecha de entrada en vigor de Ord. 188125. Es una fecha citada por el manual, sujeta a cotejar la cadena normativa vigente.

La tarifa de la ficha 01 se describe **por solicitud**, con tratamiento Hillside/no Hillside. El importe actual y el plazo por expediente quedan desconocidos. El contacto de Clean Water para flood se cotejó en la ficha y en su PDF complementario. Una ruta de CSR se conserva como canal de contacto y queda separada del canal formal de trámite.

## Dependencias

```mermaid
flowchart LR
    PB[Property Brief: hechos del predio y alcance] --> CSW[CSW del expediente y solicitud LADBS]
    CSW --> BOE[BOE revisa el ítem y documenta en PCIS]
    BOE --> ADMIN[Dirección y tarifa por solicitud]
    BOE --> TECH[Revisión técnica y de condiciones del expediente]
    TECH --> PERMIT[Si procede: permiso independiente S / E / A-B / R / W / Storm Drain]
    BOE --> F12[F12: evidencia oficial de disposición]
    PERMIT --> F12
    F12 --> P20[P20: preparación integral de presentación]
    CSW --> ACOS[ACOS citado por separado para ocupación]
```

Relaciones de la ficha: 08 remite a 05 para conexión sewer; 15 anticipa revisión de 02 y 07; 11, 12 y 20 pueden vincular un R Permit; 17 puede vincular un W Permit. El paquete de drenaje distingue 04, 13 y la revisión LID 22. La validación de una dependencia requiere el alcance y la respuesta aplicables al caso. El mapeo de Evidence IDs es una propuesta del equipo OOE y carece de autoridad municipal.

## Simulación, pruebas y decisión

Las cinco reglas reproducen solo cribados documentados para dirección, descarga a calle, estacionamiento de bicicletas en ROW, descarga a storm drain easement y Watercourse. Exigen jurisdicción LA City y presencia explícita del ítem en el CSW. Un candidato implica revisar, sin disposición municipal. UNKNOWN, contradicción y jurisdicción distinta se conservan como resultados separados. Las demás fichas quedan con revisión humana. El umbral BHO/ADU, determinación de dedicación, el significado de condiciones particulares y el tratamiento de CPIO quedan fuera de la simulación.

La línea base 7D tuvo 159 pruebas. La suite final ejecutó 167. La matriz registra 30 casos de aceptación por ficha, sin contar los subcasos de jurisdicción y los controles adicionales de seguridad. Las disposiciones, autorizaciones y estados de trabajo quedan fuera de esta implementación.

Para 8A.2, el Project Coordinator debe aprobar el alcance del próximo catálogo, resolver la edición y la vigencia de las fuentes y los anexos con acceso incompleto, y cotejar límites de los mapeos con Property Brief. GO para investigación documental adicional y casos sintéticos bajo revisión humana. NO-GO para activar reglas operativas, confirmar obligaciones o publicar.
