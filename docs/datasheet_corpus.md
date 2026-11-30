# Datasheet del corpus RAG

Fecha: 2026-11-30. Alcance: dos documentos del repositorio oficial IMARPE autorizados individualmente. El inventario detallado está en `inventario_corpus.md`; checksums, licencia y estado se guardan en `data/corpus/manifest.csv`.

## Composición y selección

Una guía ilustrada de peces capturados en pesquería de arrastre (2018, PDF 90 páginas) y un artículo científico de biología/pesquería de pota (2018, PDF 64 páginas). Se seleccionaron por pertinencia demostrativa para identificación y consulta de contexto científico. Cada uno fue verificado en el repositorio institucional y su `rights.uri` marca Creative Commons Attribution 4.0. La aprobación/licencia se refiere a estos dos objetos, no a todo el repositorio IMARPE.

## Cobertura y calidad

La guía tiene cobertura geográfica y de profundidad acotada declarada por sus autores. El artículo de pota cubre Perú y aguas adyacentes según título y texto. No son una muestra representativa de normas, zonas, especies o conocimiento pesquero. Se extrajeron páginas con PyMuPDF. La guía contiene texto extraíble en 90 páginas; el artículo, en 63 de 64; una página se marca pendiente de OCR. Las figuras/tablas pueden perder estructura en extracción lineal.

## Sesgos, exclusiones y riesgos

Sesgo hacia publicaciones institucionales disponibles digitalmente, dos temáticas y año 2018. Se excluyeron normas hasta verificar autoridad, vigencia y licencia. No se añadieron fuentes con licencia incierta. Errores de OCR, nombres comunes ambiguos, términos taxonómicos históricos y cambios normativos pueden ocasionar omisiones o falsa actualidad.

## Actualización y acceso

No existe una frecuencia automática. Toda incorporación requiere verificar procedencia, derechos, fecha, vigencia, checksum y calidad antes de ingestión. Revisar normativa antes de cada uso regulatorio. No se incorporaron datos personales. Atribuir cada PDF a sus autores/IMARPE, URI persistente y CC BY 4.0.
