from pathlib import Path


def test_antecedentes_tienen_doi_y_limites_de_transferencia():
    raiz = Path(__file__).resolve().parents[1]
    documento = (raiz / "docs" / "antecedentes_vision.md").read_text(encoding="utf-8")
    bibliografia = (raiz / "docs" / "antecedentes_vision.bib").read_text(
        encoding="utf-8"
    )
    dois = {
        "10.1002/ece3.9987",
        "10.1007/s10489-020-02154-9",
        "10.1002/eng2.12992",
    }

    assert len(dois) >= 2
    assert all(f"doi = {{{doi}}}" in bibliografia for doi in dois)
    assert all(f"https://doi.org/{doi}" in documento for doi in dois)
    assert "no es una meta ni una métrica de BioMar" in documento
    assert "No se fijan metas numéricas" in documento
