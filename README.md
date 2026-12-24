# PaperForge

PaperForge turns one to five PDFs into a research report. Readers can trace findings to source pages, inspect excerpts, and export JSON, Markdown, HTML, PDF or editable DOCX. Authors can revise sections and lock approved text. Optional SuperDocs review shows the proposed Executive Summary edit before a person approves or rejects it.

**Try it locally.** Follow [Getting started](#getting-started), then upload [the two-page research note](backend/sample.pdf). It compares two search methods using invented data. Inspect the 68% and 81% hit rates on page 2, check the report against the source and download the PDF or editable DOCX. The example measures no real service.

## Why PaperForge

AI can make a useful summary quickly, but a useful research workflow needs more than fluent prose. Readers need to know which source supports a finding, and document changes that affect a published artifact need visible scope and human control.

PaperForge treats the report as a grounded, persisted publication rather than a transient chat response. It keeps provenance visible in the report, preserves the canonical PaperForge artifacts during review, and requires an explicit approve or reject action before a proposed document edit can be committed.

## What it does

1. Upload one PDF or two to five ordered source PDFs.
2. Parse and chunk each source independently.
3. Extract structured knowledge and synthesize one grounded research report.
4. Inspect reader-facing findings with source labels such as `sample.pdf · p. 2`.
5. Request one controlled Executive Summary editorial improvement.
6. Review the exact before/after proposal and explicitly approve or reject it.
7. Download a verified reviewed DOCX when the approved change is confirmed in the export.

## Demo workflow

A typical demonstrated flow is:

```text
3 PDFs
  → one multi-document report
  → source-aware findings and publication preview
  → Executive Summary review proposal
  → human approval
  → verified reviewed DOCX
```

The original JSON, Markdown, HTML, PDF, and editable DOCX artifacts remain available throughout this review stage. The optional SuperDocs workflow produces a separate human-reviewed DOCX.

## Architecture

```mermaid
flowchart LR
    A[1–5 source PDFs] --> B[Parser]
    B --> C[Independent chunking]
    C --> D[Knowledge extraction]
    D --> E[Research synthesis]
    E --> F[Document synthesis]
    F --> G[Report intelligence]
    G --> H[Immutable presentation model]
    H --> I[HTML / Markdown / PDF / DOCX]
    I --> J[SuperDocs review]
    J --> K[Human approve / reject]
    K --> L[Verified reviewed DOCX]
    C -. filename + PDF page identity .-> H
```

The backend owns document processing, SQLite project persistence, report artifacts, and review orchestration. The React frontend consumes the API: it uploads PDFs, manages durable local projects, previews persisted report HTML in an iframe, displays source metadata, and presents the controlled review state. It does not recreate the report renderer or call AI providers or SuperDocs directly from the browser.

## Key design decisions

### Preserve source boundaries

Multiple PDFs are not raw-concatenated into a pretend single document. Each source is parsed and chunked independently, with its original filename retained. This makes it possible for the final publication to identify supporting evidence by document and excerpt.

### Keep canonical reports immutable

The canonical report and its `PresentationModel` are generated and persisted before review. The review stage reads the persisted report HTML and operates in a separate SuperDocs session. It does not mutate `report.json`, regenerate the pipeline, or rewrite the canonical PaperForge report.

### Make provider failure safe

Malformed or unavailable model output follows existing deterministic fallback behavior rather than silently weakening validation. This keeps the report workflow available while preserving clear fallback metadata.

### Curate reader-facing evidence with provenance

Professional and executive presentation views use curated findings, retain source identifiers, and balance useful evidence across documents in multi-source reports. The report labels source support with real document/chunk identity rather than invented confidence claims.

### Place SuperDocs after report generation

SuperDocs is a controlled document-action layer, not part of canonical research synthesis. PaperForge sends the already persisted `report.html` to an `ask_every_time` review session for one bounded Executive Summary improvement.

### Require a human decision and verify the result

PaperForge never automatically approves a proposed edit. Each change is approved or rejected by its exact change ID. Once the provider job completes, PaperForge exports DOCX and inspects `word/document.xml` to verify that approved edit/create text exists, or that approved delete text is absent.

## Example provenance

```text
SUPPORTED BY
sample.pdf · p. 2
```

These labels come from actual document filenames and chunk order. They let a reader follow a report finding back to its supporting source excerpt without exposing internal UUIDs in the publication.

## Human review

```text
Persisted PaperForge report.html
  → SuperDocs approval_mode=ask_every_time
  → proposed change
  → exact BEFORE / AFTER
  → explicit approve or reject
  → DOCX export
  → verification of approved text
```

The local `review.json` state holds only the small review record needed by the UI: status, pending changes, approved changes, rejected changes, and DOCX availability. It does not store API keys, authorization headers, provider stack traces, complete provider responses, or full report HTML.

If a browser reload occurs, the frontend restores a report from `?report=<report_id>` by reading persisted metadata and, if present, the local review state. Recovery is GET-only: it does not start a new SuperDocs job, poll SuperDocs from the browser, or infer approval.

## Product UI

The React interface presents PaperForge as one coherent research product:

- An editorial landing page explains the evidence-grounded workflow through a product-native preview.
- A responsive application shell provides an overview, new-report flow, connection state, and mobile navigation.
- Completed reports are associated with SQLite-backed projects and remain available across browsers and backend restarts.
- The dashboard shows searchable recent projects; the dedicated Projects screen supports opening, renaming, and removing workspace records.
- Existing completed report folders are indexed into the project database automatically on first startup.
- Project storage contains report identifiers and display metadata only; source PDF contents and credentials are never placed in browser storage.
- A seven-step new-report wizard collects project information, audience and purpose, up to five ordered PDFs, report structure, writing tone, citation policy, visual direction, institutional publication details, a final review, and explicit generation.
- Phase 2 settings use a versioned contract that keeps report structure, content direction, visual theme, citation style, and publication metadata independent. Existing Phase 1 flat settings are migrated automatically when loaded.
- Three production report formats are available: Classic Academic, Modern Research, and IEEE-Inspired Technical. Each has a dedicated screen and print stylesheet while legacy template identifiers remain readable.
- Before generation, PaperForge scans the selected PDFs and saves an evidence-aware outline proposal. Users can rename, reorder, remove, or add sections; the backend permits generation only for the exact approved revision.
- Professional, Executive, Technical, and Full presets select ordered section sets and real composition budgets. Section headings and order are now data, rather than renderer assumptions.
- Title, subtitle, author, organisation, university, department, publication type, research domain, audience, tone, citation style, structure, and theme are validated by the backend and persisted with report metadata.
- Report generation runs as a persistent background job with real parsing, chunking, extraction, synthesis, review, composition, and rendering stages.
- The processing page polls durable SQLite progress, permits navigation elsewhere, and restores the active job from its URL or browser marker after a reload.
- Provider exhaustion, invalid documents, and storage failures become clear terminal job states rather than leaving the interface blocked on an HTTP request.
- The report workspace provides a real document outline, anchored section navigation, a reloadable publication preview, source inspection, evidence confidence, export controls, version metadata, and controlled SuperDocs review.
- The report editor persists direct section edits, offers bounded rewrite/shorten/expand actions through the configured provider failover chain, and lets approved sections be locked against accidental changes.
- Classic Academic, Modern Research, and IEEE-Inspired Technical can be switched after generation. PaperForge rerenders HTML, Markdown, and PDF from the same saved content model without rereading sources or regenerating prose.
- PDF parsing retains one-based page spans through chunking, so inline evidence can identify a page or page range instead of only an excerpt number.
- APA, IEEE, Harvard, and source-linked citation projections are independent from report content. Bibliographies are deduplicated by source document.
- Every saved presentation includes deterministic unsupported-claim, empty-section, bibliography, and formatting checks shown in the report workspace.
- A normal editable DOCX is generated with every report and refreshed after section edits or template changes; the reviewed SuperDocs DOCX remains a separate artifact.
- Permanently deleting a completed project removes its SQLite record, persisted job records, uploaded sources, and generated report directory.
- Safe regeneration reuses the persisted source PDFs and wizard settings to create a new background report job while leaving the current report unchanged.
- Job-status polling uses a lightweight SQLite reader, so checking progress does not repeatedly initialize configured AI providers.
- Existing report URLs still restore metadata and review state through GET-only recovery.

Provider-supplied `old_html` and `new_html` are never injected into the React tree. The UI converts them to plain text with `DOMParser`, trims common prefix/suffix context, and displays a bounded changed region as text.

## API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `POST` | `/reports/jobs` | Upload one PDF, persist a queued job, and return `202 Accepted` before generation completes. |
| `POST` | `/reports/jobs/multi` | Upload two to five ordered PDFs and start one persistent background job. |
| `GET` | `/reports/jobs/{job_id}` | Retrieve the job’s current stage, progress, safe error, and completed provider metadata. |
| `POST` | `/reports/{report_id}/regenerate` | Create a new background report job from a completed report’s saved sources and settings. |
| `POST` | `/reports` | Upload one PDF and create a report, optionally with JSON wizard settings in the multipart `settings` field. |
| `POST` | `/reports/multi` | Upload two to five ordered PDFs and create one report, optionally with JSON wizard settings. |
| `GET` | `/reports/{report_id}` | Retrieve the persisted presentation model. |
| `GET` | `/reports/{report_id}/editing` | Retrieve editable section text, locks, template and revision. |
| `PATCH` | `/reports/{report_id}/sections/{section_key}` | Save user-edited section prose and rerender report exports. |
| `POST` | `/reports/{report_id}/sections/{section_key}/transform` | Rewrite, shorten or expand one unlocked section. |
| `PATCH` | `/reports/{report_id}/sections/{section_key}/lock` | Lock or unlock one approved section. |
| `PATCH` | `/reports/{report_id}/template` | Switch among the three Phase 2 formats without regenerating content. |
| `GET` | `/reports/{report_id}/html` | Retrieve standalone report HTML. |
| `GET` | `/reports/{report_id}/pdf` | Retrieve the original publication PDF. |
| `GET` | `/reports/{report_id}/markdown` | Retrieve report Markdown. |
| `GET` | `/reports/{report_id}/editable-docx` | Retrieve the normal locally generated editable Word document. |
| `GET` | `/reports/{report_id}/metadata` | Retrieve source and generation metadata. |
| `POST` | `/reports/{report_id}/review` | Start or safely recover a controlled review. |
| `GET` | `/reports/{report_id}/review` | Retrieve persisted local review state only. |
| `POST` | `/reports/{report_id}/review/approve` | Approve one pending change. |
| `POST` | `/reports/{report_id}/review/reject` | Reject one pending change, optionally with feedback. |
| `GET` | `/reports/{report_id}/docx` | Retrieve the separate verified SuperDocs-reviewed DOCX when available. |

Interactive API documentation is available locally at `http://127.0.0.1:8000/docs`.

## Tech stack

**Backend**

- Python, FastAPI, and Pydantic
- pypdf for PDF extraction, destinations and metadata
- Ordered BYOK providers (Gemini, Mistral, Groq, or a generic OpenAI-compatible endpoint) with deterministic fallback
- Playwright for professional publication-style PDF rendering
- httpx for the narrow SuperDocs client
- python-docx for normal editable Word exports
- Python standard-library ZIP/XML inspection for post-review DOCX verification

**Frontend**

- React, TypeScript, and Vite
- Native `fetch` with a narrow typed API client
- Vitest and React Testing Library

**Editing and review**

- Native persisted section editing, assisted section transforms and approval locks
- SuperDocs API, with explicit per-change human approval

## Getting started

Tested with Python 3.12 and Node.js 24. Use two terminals from the repository root. For a local demo set both `AI_PROVIDER` and `AI_PROVIDER_ORDER` to `deterministic` in `backend/.env` and leave provider keys blank. No external account is required.

### Backend

From the repository root:

```bash
cd backend
python -m venv .venv
```

Activate the environment:

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Install dependencies and Chromium for PDF rendering:

```bash
pip install -r requirements.txt
python -m playwright install chromium
```

Copy `.env.example` to `.env`, choose the preferred `AI_PROVIDER`, and configure any providers you want in `AI_PROVIDER_ORDER`. Supported values are `gemini`, `mistral`, `groq`, `openai_compatible`, and `deterministic`. Incomplete providers are skipped and the deterministic provider needs no API key. Configure `SUPERDOCS_API_KEY` only when using the human-review workflow; the application starts normally without it, and only review functionality is unavailable.

Run the API:

```bash
uvicorn app.main:app --reload
```

### Frontend

In a second terminal:

```bash
cd frontend
npm ci
```

Copy `.env.example` to `.env`, then run:

```bash
npm run dev
```

Default local URLs:

- Frontend: `http://localhost:5173`
- Backend: `http://127.0.0.1:8000`
- API docs: `http://127.0.0.1:8000/docs`

The frontend environment contains only `VITE_API_BASE_URL`. Never place AI-provider or SuperDocs keys in Vite environment files or browser storage.

To try the API directly, run this from the repository root with the backend running.

```bash
curl -f -F file=@backend/sample.pdf http://127.0.0.1:8000/reports
# Use the returned report_id in GET /reports/{report_id}/pdf or /editable-docx.
```

## Configuration

### Backend

| Variable | Required | Purpose |
| --- | --- | --- |
| `AI_PROVIDER` | No | `gemini`, `mistral`, `groq`, `openai_compatible`, or `deterministic`; defaults to `groq` for backward compatibility. |
| `AI_PROVIDER_ORDER` | No | Comma-separated failover order. Defaults to the preferred `AI_PROVIDER`, then the remaining providers, and always ends with `deterministic`. |
| `AI_MAX_RETRIES` | No | Retries for 429, timeout, network, and 5xx failures on compatible providers. |
| `AI_RETRY_BASE_SECONDS` | No | Base delay for bounded exponential retry. |
| `AI_TIMEOUT_SECONDS` | No | Request timeout for compatible providers. |
| `GEMINI_API_KEY` / `GEMINI_MODEL` | When Gemini is in the order | Google AI Studio key and Gemini model; the default model is `gemini-3.6-flash`. |
| `GEMINI_BASE_URL` | No | Official native Gemini API base URL. Legacy values ending in `/openai` are normalized automatically. |
| `MISTRAL_API_KEY` / `MISTRAL_MODEL` | When Mistral is in the order | Mistral key and model. |
| `MISTRAL_BASE_URL` | No | Official Mistral API base URL. |
| `GROQ_API_KEY` / `GROQ_MODEL` | When Groq is in the order | Groq key and model. Existing configuration remains supported. |
| `OPENAI_COMPATIBLE_API_KEY` | When generic selected | Backend-only key for OpenRouter, Cerebras, NVIDIA, or another compatible service. |
| `OPENAI_COMPATIBLE_MODEL` | When generic selected | Provider-specific model identifier. |
| `OPENAI_COMPATIBLE_BASE_URL` | When generic selected | HTTPS API base URL ending before `/chat/completions`; localhost HTTP is allowed for development. |
| `SUPERDOCS_API_KEY` | For human review | SuperDocs API key. Keep secret. |
| `SUPERDOCS_API_BASE_URL` | No | SuperDocs API base URL. |
| `SUPERDOCS_POLL_INTERVAL_SECONDS` | No | Bounded review polling interval. |
| `SUPERDOCS_MAX_WAIT_SECONDS` | No | Bounded review polling duration. |
| `CORS_ORIGINS` | No | Comma-separated permitted local frontend origins. |
| `REPORT_STORAGE_DIR` | No | Local persisted-report directory. |
| `API_HOST` | No | FastAPI bind host. |
| `API_PORT` | No | FastAPI port. |
| `LOG_LEVEL` | No | Application log level. |

PaperForge tries fully configured providers in `AI_PROVIDER_ORDER`. After retries, authentication, configuration, quota, network, model-response, and request failures advance to the next provider; if every remote provider fails, local deterministic generation completes the report instead of returning HTTP 503. This means source content is sent to the next configured provider after a failure. Logs record only provider names and normalized failure categories, never keys, prompts, or response bodies. Report metadata identifies the provider that actually produced the synthesis, or `fallback` for local output.

Gemini uses Google's native `generateContent` API with the `x-goog-api-key` header, including for newer `AQ.` authorization keys. Mistral and generic OpenAI-compatible providers use Bearer authentication.

To run a small live provider contract check without uploading a real document:

```bash
cd backend
python -m scripts.verify_ai_providers gemini mistral groq openai_compatible
```

Providers without complete configuration are reported as `SKIP`. The command prints only provider names, model names, and normalized exception classes; it never prints keys, prompts, or response bodies.

### Frontend

| Variable | Required | Purpose |
| --- | --- | --- |
| `VITE_API_BASE_URL` | No | PaperForge backend URL; defaults to local development API. |

## Testing

Backend tests:

```bash
cd backend
python -m pip install -r requirements-dev.txt
python -m pytest tests -q
```

Frontend validation:

```bash
cd frontend
npm run typecheck
npm run test -- --run
npm run build
```

Frontend typecheck, tests, and production build pass locally.

## Release progression

- **v0.9** — API and resilient live pipeline
- **v0.10** — grounded multi-document reports
- **v0.11** — SuperDocs human review and verified DOCX export
- **v0.12** — demo-ready React product UI and URL-based workspace recovery
- **Phase 2** — configurable formats, outline approval, editing, page-aware citations, quality checks, editable DOCX, and deployable Docker workflow

## Current scope

The current release intentionally focuses on a single-workspace research-to-document workflow. Its SQLite project and job databases are local stores, and background work runs inside the API process rather than a distributed worker queue. It does not include authentication, multi-user history, billing, horizontally scaled deployment, arbitrary document chat, or reviewed PDF generation. These are deliberate scope boundaries.

## Repository structure

```text
backend/
  app/
    api/
    chunking/
    integrations/
    jobs/
    models/
    reports/
    services/
  tests/

frontend/
  src/
    api/
    components/
    styles/
    utils/

docs/
examples/
```

## Limitations and data handling

- Use PDFs with selectable text. Scans require separate OCR. Password-protected PDFs are unsupported. Reading order and page attribution can vary with complex layouts. Verify citations against the original pages.
- The local provider is deterministic. Remote AI providers can receive source text and SuperDocs receives report HTML for review. Check permissions before processing sensitive material. Keep keys on the server.
- Uploaded sources and outputs persist locally. Keep this unauthenticated workspace off the public internet.

## Planned Exa integration

Exa is **planned**. The current release uses uploaded PDFs only.

1. Offer semantic search for research discovery from a user-entered question. Keep private source text out of queries by default.
2. Retrieve external evidence from selected results. Store the URL, title, retrieval date and excerpt separately from PDF page references.
3. Support citation verification by showing claims alongside passages and flagging missing or conflicting support for human review. Compare retrieval against keyword search using labeled public queries.

## Contributing

Open an issue with reproducible steps and synthetic inputs. Keep pull requests focused, include regression tests and run the [checks](#testing). Exclude credentials, personal documents, local databases and browser chrome from contributions. Preserve the [frontend notices](frontend/public/THIRD_PARTY_NOTICES.txt) with distributed builds.

## License

PaperForge is licensed under [Apache 2.0](LICENSE). Third-party components retain their own terms.
