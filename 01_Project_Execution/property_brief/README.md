# G1 Property Brief · candidato hacia OOE IPD V4

Esta revisión incorpora la estructura del ensayo DRAFT09 al flujo de G1. Felipe Tobar conserva la decisión de avance. El informe presenta evidencia y pendientes del W05 designado del expediente.

## Generación

Desde la raíz del repositorio, con Python 3.10 o posterior:

```bash
python -m pip install -r 01_Project_Execution/property_brief/requirements.txt
python scripts/property_brief.py /ruta/privada/W05.xlsx /ruta/privada/Property_Brief.docx
```

El generador lee el W05 y produce el Word, el Markdown para presentar en chat, un panel HTML local y un TSV para el Architectural Design Brief. Abrir el HTML junto al Word. El botón copia la solicitud que se puede pegar en el chat de OOE. Antes de entregar el Markdown, sustituir sus rutas relativas por los enlaces de los archivos entregados. Conservar la evidencia, el libro y las salidas del expediente en la carpeta privada autorizada.

El Word usa emojis a color en portada, resumen, etapas, capítulos, imágenes de evidencia, requisitos, fuentes y pendientes. Los estados también se identifican por escrito. Los emojis se incrustan en el Word para que se conserven al renderizarlo como PDF.

## Campos del W05

Los encabezados del código son el esquema de entrada. Las secciones de G1 se alimentan así:

- **PB Issue**. Dos columnas sin encabezado, clave y valor. Expediente, fecha, revisión, idioma EN, jurisdicción, dirección, alcance, resumen y estado G1.
- **PB Narrative**. Encabezado y hallazgo. Usar los nombres de capítulos de la plantilla, con fuentes, contactos, CO/TCO, riesgos e historial donde corresponda.
- **PB Figures**. Imagen PNG o JPEG dentro de la carpeta privada del W05. Usar `ENVELOPE`, `PLANS` o `MAPS` según el bloque. Incluir título, evidencia o fuente, revisión, unidades, escala, condición y enlace si existe. Incluir imágenes de las evidencias y del desarrollo siempre que estén disponibles y pertenezcan al expediente. Usar lámina anotada con geometría sustentada para la envolvente verde, con linderos, retiros, BSL, servidumbres y condición preliminar o verificada. Usar filas adicionales para ampliaciones. Si falta una imagen, dejar Image vacío y vincular un pendiente abierto.
- **PB Measures**. Opcional. Etiqueta, porcentaje, evidencia, revisión, unidades y limitación. Incluir solo porcentajes medidos sobre una base común que sumen 100.
- **PB Codes y Design Requirements**. Registrar disposiciones por sistema, emitir su ID estable y documentar jurisdicción, fuente, aplicabilidad, ubicación y control AR/P. Mantener el vínculo Property Brief → Design Requirements Register → Architectural Design Brief → revisión del plano.
- **PB Pending y PB History**. Registrar cada pendiente por ID, prioridad 1–3, estado, motivo, evidencia, coordinador, acción y enlace. Agregar una fila al historial con ID, revisión y estado por cambio. Mantener el pasado y verificar cierres con evidencia.
- **PB Actions**. Opcional para libros existentes. Columnas `ID, Mode, Limitation, Copy text`. Usar `Research` cuando ChatGPT pueda avanzar con fuentes autorizadas. Usar `External` cuando haga falta acceso, evidencia de campo, una solicitud formal o una intervención profesional. En ese caso registrar el motivo de la limitación, la ruta oficial en PB Pending y los datos exactos para copiar, por ejemplo una consulta por APN. Si aún no hay ruta, avisar en la presentación y dejar la acción registrada. El modo describe el próximo paso, sin cambiar el estado del pendiente.

## Instrucciones para el chat de OOE

1. Lee el W05 del expediente. Usa emoji y texto para mostrar el paso actual y los estados, por ejemplo 🔎 investigación, 📎 evidencia documental, ⚠️ pendiente y ✅ verificado cuando el registro lo respalde.
2. Antes de cerrar la investigación, presenta expediente, revisión, Word, estado G1 y el inventario completo. Destaca la prioridad y muestra ID, estado, motivo, evidencia, coordinador, acción y enlace en cada pendiente. Indica explícitamente cuando no queden abiertos.
3. En cada fila con ruta `Research`, muestra **🤖 Desarrollar con ChatGPT** y el bloque de solicitud. Cuando el usuario seleccione o pegue esa solicitud, intenta resolver el pendiente con las fuentes autorizadas, registra lo obtenido en el W05 y vuelve a presentar el inventario. No envíes solicitudes externas sin autorización.
4. En cada fila `External`, explica por qué debe conseguirse la información, muestra **Abrir fuente** en la barra y ofrece burbujas copiables con los datos exactos. Si el chat solo admite Markdown, usa una barra de enlaces en una línea y bloques de texto.
5. Mantén G1 según la decisión documentada de Felipe. Continúa por la primera acción autorizada y formula una sola pregunta si una decisión de Felipe es indispensable.

La revisión de integración de V4 queda sujeta a verificar la aplicación en un W05 operativo y documentar la decisión de Felipe.

## Validaciones del traspaso

La primera fila de **Design Requirements** es el encabezado. Las primeras nueve columnas conservan este orden: `DR ID`, tema, aplicabilidad, fuente o decisión, instrucción de diseño, verificación prevista, controles, responsable y evidencia de aceptación. Se admiten columnas adicionales después de estas. Las filas totalmente vacías se omiten; una fila poblada debe tener ID y al menos nueve columnas.

- Los DR ID deben ser únicos. Se eliminan espacios exteriores para cotejarlos y cualquier duplicado detiene la generación con el ID y las dos filas que deben conciliarse.
- Toda referencia DR no vacía en PB Codes debe existir, incluso cuando la instrucción esté vacía. La instrucción, verificación y controles deben coincidir entre ambos registros también en ese caso. La fuente del DR debe contener el ID CODE completo: `CODE-01` no coincide con `CODE-010`. Se admiten varias referencias completas separadas por espacios, comas, punto y coma o barras.
- Una evidencia de aceptación no aportada se exporta como campo vacío, nunca como el texto `None`. El borrador puede generarse con ese vacío; la ausencia sigue pendiente de documentar y verificar en el W05. No se inventa evidencia ni se modifica un estado de cierre o G1.
- El traspaso TSV se prepara y valida antes de guardar las salidas. Los controles AR/P y la instrucción y verificación mantienen sus comprobaciones de correspondencia.

## Emisión y conservación de salidas

Usar una ruta con extensión `.docx` y un nombre de revisión nuevo para conservar el historial. El generador prepara DOCX, TSV, HTML y Markdown completos en una carpeta temporal dentro del directorio de salida. Solo después publica los cuatro archivos con sus nombres definitivos. Los enlaces conservan esos nombres.

Si una escritura o publicación produce un error capturado, se retiran los archivos nuevos y se restauran las salidas anteriores que ya se hubieran sustituido. Las salidas existentes se respaldan antes de publicar y se conservan sus permisos. Si la restauración también falla, se conserva la carpeta temporal con los respaldos y el error indica dónde recuperarlos. Este mecanismo no garantiza una transacción indivisible entre cuatro archivos frente a una interrupción abrupta del proceso o del sistema; ejecutar una generación a la vez por destino.

Se rechazan destinos que sean enlaces o directorios, y los que coincidan con el W05 o la plantilla, incluidos enlaces físicos. El W05 se abre solo para lectura y se cierra también cuando falla una validación. La generación no registra decisiones de Gate.

## Pruebas de regresión

Con las dependencias declaradas instaladas, ejecutar desde la raíz:

```bash
python -B -m unittest discover -s tests -v
```

Las pruebas del Property Brief usan datos TEST_ONLY y la plantilla del repositorio. Cubren los cuatro defectos de integridad, los rechazos existentes, la salida completa y la recuperación frente a fallos de escritura/publicación. La CI instala las mismas dependencias antes de ejecutarlas. La interacción del portapapeles del panel sigue requiriendo una comprobación en navegador.
