# Verificación de presentación y preparación del Property Brief

**Fecha:** 10 de diciembre de 2026. **Ámbito:** PR #18, G1 de ensayo TEST_ONLY.  
**Base:** commit `b9d760778b35b819b45589db91aca1b29e9a6c4f`.  
**Instrucción:** [Presentación y preparación de pendientes](PRESENTACION_Y_PENDIENTES.md).

## Resultado

La revisión organiza el contenido recibido en tablas, conserva gráficos e imágenes con procedencia y emojis con texto, y presenta un solo pendiente a la vez en chat. La intervención de Felipe se prepara después de documentar el intento de investigación, su resultado y limitación. Una guía incompleta conserva el trabajo en ChatGPT.

| Comprobación | Resultado observado |
| --- | --- |
| Suite completa | 79/79 pruebas aprobadas: 37 de documentación/recuperación y 42 de Property Brief. |
| Tres XLSX de ensayo | 46 comprobaciones de comportamiento y 102 cotejos de campos CODE/PB/PB Actions, todos aprobados. |
| Conservación del contenido | 18 narrativas por revisión en su orden; campos, fuentes, enlaces, imagen incrustada y alcance presentes. |
| Traspaso al ADB | Los tres TSV coinciden byte por byte con los resultados de la base verificada. |
| Chat y panel | Un único ítem actual; inventario completo en Word y consulta desplegable en HTML. |
| Investigación previa | Sin guía vigente y completa no se formula una solicitud a Felipe. Con ella se muestran intento, fuente, resultado, enlace, pasos, burbuja y evidencia de retorno. |
| Presentación Word/PDF | Ejemplo sintético con tablas, gráfico 60/40 sobre base ficticia de 100 unidades, imagen de envelope y emojis. PDF de cinco páginas inspeccionado; tablas completas en el ejemplo. |
| Custodia | W05 originales, plantilla y evidencias de ensayo conservan sus huellas. La generación abre W05 solo para lectura. |
| Gates | G1 permanece OPEN - TEST_ONLY. No se registró avance ni aprobación municipal. |

Las revisiones REV00, REV01 y REV02 conservan dos, uno y cero pendientes activos respectivamente. La selección explícita `--pending-id` cambia únicamente la ficha presentada. Una guía con revisión anterior, enlace ausente, instrucciones insuficientes o texto copiable vacío no habilita una solicitud al usuario.

## Cobertura y límites

Las comprobaciones anteriores acreditan conservación de los datos recibidos y comportamiento del generador. **No certifican la cobertura completa de los requisitos DRAFT08**, la vigencia de normativa, la aplicabilidad a un predio ni la autenticidad de una consulta registrada. ChatGPT debe realizar ese cotejo durante la preparación y registrar faltantes o N/A fundamentados en el único W05.

El programa no navega ni consulta fuentes por sí solo. ChatGPT realiza y documenta la investigación. Los enlaces de los ensayos son marcadores ficticios y no constituyen rutas oficiales para un expediente.

Las pruebas verifican el texto literal y el escape de las burbujas, y la estructura del panel. La interacción real del portapapeles queda pendiente de comprobación en navegador: el entorno disponible contiene un lanzador Chromium sin su ejecutable y no permitió iniciar la prueba. El bloque Markdown conserva el texto para copiar.

Entorno de aceptación local: Python 3.12.16, python-docx 1.2.0, openpyxl 3.1.5 y Pillow 12.2.0 compatible con las dependencias declaradas.

## Identificación de las fuentes comprobadas

| Archivo | SHA-256 |
| --- | --- |
| [Generador](../../scripts/property_brief.py) | `a7006f0bdb3e4b02278dd9596808404416f8710e7ce5768f1801bd05f5d03a81` |
| [Presentación de acciones](../../scripts/property_brief_actions.py) | `71f3882f7e25a8e89173c5c1cbc8a9ae3b853f9b5c54ec9a7edc33de31787661` |
| [Plantilla DRAFT09 TEST_ONLY](OOE_Property_Brief_Template_EN_V2.1_DRAFT09_TEST_ONLY.docx) | `a23995af851bed634530aed7adf4a1b0c96c33a8f49b407b3f2e3c1412b9f326` |

La plantilla DRAFT09 permanece idéntica a la base. Esta revisión no corrige sus etiquetas heredadas de DRAFT08 ni modifica su definición técnica; esa concordancia documental sigue identificada en la auditoría anterior.

## Repetición

Desde la raíz, con las dependencias del [módulo](README.md) instaladas:

```bash
python -B scripts/auditar_documentacion.py
python -B -m unittest discover -s tests -v
```

Las [pruebas de integración](../../tests/test_property_brief.py) y [pruebas de acciones](../../tests/test_property_brief_actions.py) usan datos TEST_ONLY y no guardan los W05 originales.

[Volver al módulo](README.md)
