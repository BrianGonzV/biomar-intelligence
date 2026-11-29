# Capa geoespacial de Piura (E1-P1-08)

El CSV conserva los 15 nombres originales normalizados. Ocho ubicaciones públicas
corresponden a referencias de caleta o puerto del cuadro 1.7 del Compendio Piura
2017 del INEI, con fuente Dirección de Hidrografía y Navegación. Se convirtieron
los grados, minutos y segundos sur y oeste a grados decimales con signo negativo.
Son referencias de localidad, sujetas a la precisión y al datum del cuadro.
[Compendio, página impresa 25](https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib1505/libro.pdf)

Yacila usa la ubicación del almacenamiento de la infraestructura DPA, según ANA,
convertida de WGS84 UTM 17S (480931 E, 9432872 N) a EPSG:4326.
El TPZ Parachique y los cinco privados anónimos mantienen coordenadas vacías.
[ANA RD 0893-2020](https://www.ana.gob.pe/sites/default/files/normatividad/files/RD-0893-2020.pdf)

El límite departamental es referencial. El GeoJSON se consultó al servicio IDEP/IGN
en su capa departamental 3, con código 20, salida EPSG:4326, precisión de 5 decimales
y generalización de 0,001 grados. El atributo de la entidad indica INEI. El catálogo
de límites departamentales del IGN publica la licencia ODC-BY.
[Servicio IDEP/IGN](https://www.idep.gob.pe/geoportal/rest/services/DATOS_GEOESPACIALES/L%C3%8DMITES/MapServer/3)
[Licencia](https://www.datosabiertos.gob.pe/dataset/limites-departamentales)
