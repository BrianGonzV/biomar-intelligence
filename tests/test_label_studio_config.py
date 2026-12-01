from pathlib import Path
from xml.etree import ElementTree

import yaml


def _opciones(raiz: ElementTree.Element, nombre: str) -> set[str]:
    control = raiz.find(f"Choices[@name='{nombre}']")
    assert control is not None
    return {opcion.attrib["value"] for opcion in control.findall("Choice")}


def test_xml_de_label_studio_es_valido_y_refleja_el_contrato():
    raiz = Path(__file__).resolve().parents[1]
    configuracion = yaml.safe_load(
        (raiz / "configs" / "anotacion_vision.yaml").read_text(encoding="utf-8")
    )
    xml = ElementTree.parse(raiz / "configs" / "label_studio_vision.xml").getroot()

    assert xml.tag == "View"
    assert xml.find("Image[@name='imagen'][@value='$image']") is not None
    assert configuracion["proyecto"]["plataforma_seleccionada"] == "Label Studio"
    assert configuracion["proyecto"]["artefacto_configuracion"] == (
        "configs/label_studio_vision.xml"
    )

    for campo in ("taxon", "angulo", "luz", "calidad", "dificultades"):
        assert _opciones(xml, campo) == set(configuracion["campos"][campo]["opciones"])


def test_xml_obliga_capturar_campos_y_no_crea_nuevas_clases():
    raiz = Path(__file__).resolve().parents[1]
    xml = ElementTree.parse(raiz / "configs" / "label_studio_vision.xml").getroot()

    for nombre in ("taxon", "angulo", "luz", "calidad", "dificultades"):
        control = xml.find(f"Choices[@name='{nombre}']")
        assert control is not None
        assert control.attrib["required"] == "true"
    assert _opciones(xml, "requiere_revision_especialista") == {"false", "true"}
    assert _opciones(xml, "taxon") == {
        "pota",
        "concha_de_abanico",
        "merluza",
        "jurel",
        "no_identificable",
    }
