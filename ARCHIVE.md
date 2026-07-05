# Archive notice

This repository is **preserved, not abandoned**. `main` holds only this marker —
it is intentionally kept minimal so the repo never again looks empty by accident.
The substantive material lives on other branches; see below.

## Where the real content is

| Branch | Contents |
|---|---|
| `research` | Full early Mistral-7B/T4 LoRA training pipeline, ~870KB of generated lyric training data (`training/distill/`), Librarian vector-DB bootstrap, monitoring dashboard, 9 research-team charters, `MASTER_BLUEPRINT.md`, `RESEARCH_INFRASTRUCTURE.md`, `EXECUTION_MANIFEST.md`. Its head is byte-identical to the `research` branch in `hermes-lyric-server`. |
| `engineering` | LoRA training guide (`docs/models/LORA_TRAINING_GUIDE.md`, ~37KB) and the shared blueprint/manifest docs. |
| `editorial` | Editorial quality gates and rigor framework (`docs/EDITORIAL_QUALITY_GATES.md`, ~31KB). |
| `vector-db` | Vector-DB architecture spec (`docs/VECTOR_DB_ARCHITECTURE.md`, ~56KB). |
| `security-threat-model` | Threat model and defense-in-depth framework (`docs/security/THREAT_MODEL.md`, ~44KB) plus a fuller agent-registry snapshot. |
| `master` | Early snapshot of the hermes agent charters, monitoring dashboard, and the original Mistral 7B LoRA training notebook. |

**None of these branches should be deleted.** Do not judge this repo's contents by its
default branch alone — enumerate all branches before assuming anything here is empty.

## Current implementation truth

This repo is historical planning/research material. The **current, live architecture**
lives in:

- `hermes-lyric-server` (GitHub: `KudbeeZero/hermes-lyric-server`, branch `master`) —
  the backend/model server, its `PROJECT_STATE.md` (living ledger) and
  `ARCHITECTURE_TRUTH.md` (point-in-time deep audit).
- `kudbee-music` (GitHub: `KudbeeZero/kudbee-music`, branch `main`) — the frontend
  app and the deterministic HERMES songwriting brain.

The Mistral-7B/T4-era documents on the branches above describe a **superseded**
architecture (the project has since moved to Qwen2.5-14B + LoRA for SCRIBE, and a
separate KUDBEECODEV0 lane for code-generation). Treat them as historical record of
how the research program was originally scoped, not as current fact.

## Reusable later (not yet extracted)

These assets have not been copied anywhere yet and remain here as the source of
record until a concrete use case pulls from them:

- The lyric training JSONLs on `research` (`training/distill/*.jsonl`, ~870KB) —
  candidate raw material for the KUDBEEV1 lyric-generation dataset lane.
- The LoRA training guide on `engineering`.
- The vector-DB architecture spec on `vector-db`.
- The threat model on `security-threat-model`.
- The editorial quality gates on `editorial`.
- The original agent charter documents (present across several branches).

## Possible future role

This repo may become a dedicated **Kudbee Engine / Agent OS / IDE control-plane**
repo — i.e., a home for cross-cutting agent orchestration, tooling, and IDE-adjacent
infrastructure that doesn't belong inside either `hermes-lyric-server` or
`kudbee-music`. That decision has not been made; this note exists so a future reader
understands the option is open rather than assuming the repo is simply dead.
