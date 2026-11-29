from datetime import date

import pytest
from pydantic import ValidationError

from src.vision.metadatos import resumen_metadatos, validar_registros


@pytest.fixture
def registro():
    return {
        "imagen_id": "img-001",
        "archivo": "imagenes/sesion-01/img-001.jpg",
        "sesion_id": "sesion-01",
        "ejemplar_id": "ejemplar-01",
        "fecha_captura": date(2026, 11, 29),
        "especie_propuesta": "pota",
        "estado_etiqueta": "pendiente",
        "angulo": "lateral",
        "luz": "natural",
        "fondo": "caleta",
        "escala_presente": True,
        "calidad": "alta",
        "dificultades": ["ninguna"],
        "origen": "captura_propia",
        "referencia_origen": None,
        "autor_fuente": None,
        "referencia_derechos": None,
        "autorizacion_id": "aut-001",
        "exif_revisado": True,
        "datos_sensibles_detectados": False,
        "estado_dataset": "pendiente",
        "observaciones": "",
    }


def test_registro_valido_y_resumen(registro):
    resumen = resumen_metadatos([registro])
    assert resumen == {
        "filas": 1,
        "por_estado_dataset": {"pendiente": 1},
        "por_estado_etiqueta": {"pendiente": 1},
        "por_origen": {"captura_propia": 1},
    }


def test_rechaza_ruta_insegura_y_duplicados(registro):
    registro["archivo"] = "../persona@example.org.jpg"
    with pytest.raises(ValidationError, match="ruta relativa segura"):
        validar_registros([registro])
    registro["archivo"] = "imagenes/sesion-01/img-001.jpg"
    otro = registro.copy()
    otro["archivo"] = "imagenes/sesion-01/img-002.jpg"
    with pytest.raises(ValueError, match="imagen_id"):
        validar_registros([registro, otro])


def test_rechaza_aprobacion_sin_revisiones_y_especie_desconocida(registro):
    registro["estado_dataset"] = "aprobada"
    with pytest.raises(ValidationError, match="etiqueta verificada"):
        validar_registros([registro])
    registro["estado_dataset"] = "pendiente"
    registro["especie_propuesta"] = "taxon-no-confirmado"
    with pytest.raises(ValueError, match="catálogo"):
        validar_registros([registro])


def test_no_identificable_y_datos_sensibles_tienen_reglas_protectoras(registro):
    registro.update(estado_etiqueta="no_identificable", especie_propuesta="pota")
    with pytest.raises(ValidationError, match="no puede proponer"):
        validar_registros([registro])
    registro.update(
        especie_propuesta="pota",
        estado_etiqueta="verificada",
        estado_dataset="aprobada",
        datos_sensibles_detectados=True,
    )
    with pytest.raises(ValidationError, match="datos sensibles"):
        validar_registros([registro])


def test_fuente_externa_exige_procedencia_autor_y_derechos(registro):
    registro.update(origen="commons", autorizacion_id=None)
    with pytest.raises(ValidationError, match="origen, autor y derechos"):
        validar_registros([registro])
    registro.update(
        referencia_origen="https://commons.wikimedia.org/wiki/File:Ejemplo.jpg",
        autor_fuente="Autora publicada",
        referencia_derechos="https://creativecommons.org/licenses/by/4.0/",
    )
    assert validar_registros([registro])[0].origen == "commons"
