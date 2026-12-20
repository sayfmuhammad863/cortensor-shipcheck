# Qualification evidence — Cortensor Hackathon #5

One-page map from the published qualification criteria to the evidence in
this repo, for reviewers cross-referencing the DoraHacks submission
(build 55315) and cortensor/community-projects PR #265.

| Criterion | Evidence |
|---|---|
| Working OpenMinion SDK integration | `app.py` builds an `Agent` with `tools=[audit_submission, deadline_status]`, `forced_tools`, explicit `session_id`, `timeout_seconds`, `ProviderError`/`TurnTimeoutError` handling; pinned `openminion==0.1.25` in `requirements.txt`. Building blocks itemised in `docs/BUILDING_BLOCKS_TESTED.md` and `docs/SDK_WORKFLOW.md`. |
| Accessible source code | This repo (public). Deterministic tools and tests also run without the SDK installed: `SHIPCHECK_TOOLS_ONLY=1 python app.py ./sample-broken-repo` -> NO-GO 15/100; `python app.py .` tools-only -> GO 100/100. |
| Accessible demo | `docs/demo/shipcheck-demo.mp4` (110s, voice-over + burned captions): broken sample NO-GO 15/100, this repo GO 100/100, real model run labelled with provider + model on screen. |
| Credible real-model execution | `examples/model-run-2026-12-18.md`: provider ollama (local shim), model qwen2.5:0.5b, real tool call emitted and executed by OpenMinion, honest limit recorded (0.5B model could not satisfy the closure judge schema, turn marked unverified; deterministic verdict is the reproducible output). No echo-provider run is presented as a model run. |
| Useful functionality | Audits a submission folder for README/run/demo/tests/secret-leak/.gitignore/manifest, returns GO/NO-GO + score/100 + top fix; secret leak forces NO-GO. `deadline_status` reports hours-left and urgency. |
| Tests | `test_app.py` — 4 tests over the deterministic tool logic, no model needed. |

Known limits, stated plainly: no Portal access was available, so the
model-backed run used a tiny local model; a Portal/bigger model is
expected to close the turn cleanly. Scoring never depends on the model.
