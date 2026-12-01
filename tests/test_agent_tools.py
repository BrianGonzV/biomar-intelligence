from src.agents.tools import responder_con_rag


def test_responder_con_rag_respeta_el_umbral_pendiente(monkeypatch):
    monkeypatch.setattr(
        "src.rag.local.cargar_umbral_aprobado",
        lambda: (None, "Umbral pendiente de aprobación."),
    )
    monkeypatch.setattr("src.llm.client.create_chat_model", lambda: object())

    resultado = responder_con_rag(
        "¿Qué especie nombra el artículo de pota?",
        [
            {
                "chunk_id": "pota-1",
                "doc_id": "IMARPE-POTA-BIOLOGIA-2018",
                "page_number": 2,
                "content": "La pota o calamar gigante es Dosidicus gigas.",
            }
        ],
    )

    assert resultado["threshold_calibrated"] is False
    assert resultado["sin_respaldo"] is True
