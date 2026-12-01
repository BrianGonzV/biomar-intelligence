# Runtime Validation Report

**Generated:** 2026-11-30  
**Target:** `D:\ISP\PROY FINAL\biomar-intelligence`

## Summary

| Step | Status | Exit code | Details |
|---|---|---:|---|
| Startup | PASS | 0 | Streamlit started; `/_stcore/health` returned HTTP 200 `ok`. |
| Focused tests | PASS | 0 | 52 passed, 0 failed; includes agent graph, RAG, adversarial guards, vision grouping and kiosk timeout helper. |
| Full test suite | PASS | 0 | `uv run pytest -q`: 158 passed, 0 failed; 28 warnings. |
| Browser E2E: offline RAG | PASS | 0 | Selected offline mode, submitted a corpus question, and verified the local-passage response. |
| Browser E2E: kiosk reset | PASS | 0 | With a 5-second test timeout, inactivity cleared session data and displayed the reset confirmation. Production default is 180 seconds. |
| Full scenario validation | PARTIAL/BLOCKED | n/a | Escenario 1 llegó a pausa HITL con concha clasificada, forecast, monitoreo y ficha RAG pertinente; faltan una decisión humana y el informe final. Escenario 3 sigue con aprobación automatizada por harness. No se revalidó desde clon limpio. Evidencia: [escenario_1_concha.json](../../eval/escenario_1_concha.json). |

**Overall:** NEEDS_SIGNOFF — Gate 3 remains **NO APROBADO**; see
[gate_3_estado.md](gate_3_estado.md).

## Environment

- **Docker:** UNAVAILABLE — `docker info` failed because the daemon did not
  respond. The Streamlit app has no container-backed test dependency.
- **Node.js:** AVAILABLE — `v22.23.3`.
- **Playwright:** AVAILABLE — Chromium installed and browser flows completed.
- **Browser tier:** PRIMARY (Playwright); no fallback used.
- **Startup command:** `uv run streamlit run app.py --server.headless true
  --server.address 127.0.0.1 --server.port 8501`.
- **Readiness:** `http://127.0.0.1:8501/_stcore/health` → HTTP 200 `ok`.
- **Short-timeout kiosk run:** same command on port 8502 with
  `BIOMAR_KIOSCO_TIMEOUT_SECONDS=5`; verifies the inactivity branch without
  waiting for the normal 180-second interval.

## Test evidence

- Focused command: `uv run pytest -q tests/test_rag.py
  tests/test_rag_adversarial.py tests/test_no_leakage_vision.py
  tests/test_ui_session.py tests/test_vision.py tests/test_agent_graph.py`.
- Result: 52 passed, 0 failed, 17 third-party deprecation warnings.
- Ruff command: `uv run ruff check src/agents/graph.py tests/test_agent_graph.py`;
  exit code 0.
- Browser flow 1: app → offline mode → assistant → submit a question → local
  passage shown without invoking an LLM provider.
- Browser flow 2: app → enable kiosk → wait without interaction → session reset
  notice appears. The timeout override is only for the test.

## Boundaries and gaps

- The prototype has no authentication flow or writable application database;
  authentication-failure and write/read persistence flows are not applicable.
- The offline RAG flow reads the existing local corpus; it does not prove that a
  full answer is semantically faithful or that generated citations are correct.
- Docker unavailability did not cause Playwright to be skipped. Node and
  Chromium were available, so browser E2E was executed.
- LLM and DVC remote were explicitly deferred by the user. The offline RAG flow
  displays local passages but does not generate an answer; local image/model
  artifacts do not prove clone-clean reproducibility.
- BGE-M3 ran from cache; multilingual-E5 could not be downloaded because the
  Hugging Face connection was reset. The retrieval report records the available
  metrics and limitations.
