# Datasheet del corpus RAG

Fecha: 2026-11-30. Alcance: tres documentos del repositorio oficial IMARPE autorizados individualmente: guía de peces de arrastre, artículo de pota y protocolo de concha de abanico. Jurel no tiene aún una fuente aprobada. El inventario detallado está en `inventario_corpus.md`; checksums, licencias y estado se guardan en `data/corpus/manifest.csv`.

## Composición y selección

Una guía ilustrada de peces capturados en pesquería de arrastre (2018, PDF 90 páginas), un artículo científico de biología/pesquería de pota (2018, PDF 64 páginas) y un protocolo de evaluación de concha de abanico (2011, PDF 14 páginas). Se seleccionaron por pertinencia para las especies piloto. La licencia se comprobó individualmente en los metadatos institucionales; la aprobación no se extiende a todo el repositorio IMARPE.

## Cobertura y calidad

La guía tiene cobertura geográfica y de profundidad acotada declarada por sus autores. El artículo de pota cubre Perú y aguas adyacentes según título y texto. El protocolo de concha aporta metodología, no una evaluación exhaustiva de la especie. No son una muestra representativa de normas, zonas, especies o conocimiento pesquero. Se extrajeron páginas con PyMuPDF; el artículo de pota tiene una página pendiente de OCR. Las figuras/tablas pueden perder estructura en extracción lineal.

## Sesgos, exclusiones y riesgos

Sesgo hacia publicaciones institucionales disponibles digitalmente y tres temas delimitados. Se excluyeron normas hasta verificar autoridad, vigencia y licencia. Un artículo sobre jurel se excluyó: la ficha indica CC BY 4.0, mientras que el propio PDF declara CC BY-NC-ND 3.0; otro artículo de jurel revisado declara también CC BY-NC-ND 3.0. Errores de OCR, nombres comunes ambiguos, términos taxonómicos históricos y cambios normativos pueden ocasionar omisiones o falsa actualidad.

## Actualización y acceso

No existe una frecuencia automática. Toda incorporación requiere verificar procedencia, derechos, fecha, vigencia, checksum y calidad antes de ingestión. Revisar normativa antes de cada uso regulatorio y resolver fuentes de jurel antes de afirmar cobertura de esa especie. No se incorporaron datos personales. Atribuir cada PDF según sus condiciones y metadatos comprobados.
