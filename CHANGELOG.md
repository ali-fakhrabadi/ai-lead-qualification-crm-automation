# Changelog

## Unreleased

Found by reading the code line by line and running every step in a lab. The code fixes have
regression tests; three container and response details do not (Ollama network, dispatcher secrets,
honeypot reference).

### Fixed

- `LEAD_CRM_PROVIDER=none` stopped every qualified lead at the draft step (`409`); so did a draft
  step resumed after a workflow error.
- A new inquiry from the address of a `failed` lead was answered with `409` and lost.
- A re-qualified lead with an open draft could not be approved any more.
- Settings such as `LEAD_RUBRIC_FILE`, `LEAD_RATE_LIMIT_*`, `LEAD_DISPATCH_*` or
  `LEAD_RETENTION_DAYS` in `.env` never reached the containers. `compose.yaml` now passes them all
  and mounts `config/` for the two configuration files.
- A process killed between sending a follow-up and storing the result sent it again on the next run.
- With two dispatchers, the first commit released the locks of a whole batch and events could be
  delivered twice.
- A message that arrived while the model was reading the previous one was never assessed.
- Review reasons of an old assessment stayed on the lead for ever.
- A contact or company deleted in the CRM made every later sync of the lead fail.
- Two simultaneous refreshes with one token both succeeded, past the reuse detection.
- `_` in a mailbox name worked as a wildcard in the duplicate search.
- Concurrent replays overwrote each other's `replay_count`.
- The lead form kept its submission id after an edit, so a corrected retry could be refused.
- Zero-width (non-)joiners, part of Persian and other spelling, were removed inside words.
- The integration tests empty their database; they now refuse one without `test` in its name.
- `docker compose --profile ollama`: the container had no way to download a model.

### Security

- The honeypot answered with a reference no real lead has.
- The prompt fence could be rebuilt from nested angle brackets.
- An answer without any evidence quote no longer qualifies a lead.
- Model drafts with bare domains or prices are replaced by the template.
- The application's database role cannot update or delete audit events (migration `0002`).
- The dispatcher container gets 4 secrets instead of 8.
- Interactive API docs are off in production by default, as documented.
- Log redaction covers quoted JSON values.

## 1.0.0 - 2026-12-10

First tagged release.

### Added

- Demo GIF at the top of the README, cut from the walkthrough video.
- Issue templates and private vulnerability reporting.
- GoHighLevel connector (`LEAD_CRM_PROVIDER=gohighlevel`, API v2, one location): contacts by
  upsert, businesses, contact-business link, notes; `GOHIGHLEVEL_MAP` for its field names.
  Tested against a local mock of the API (`backend/tests/mocks/gohighlevel.py`) with 16 unit and
  5 integration tests; not verified against a real GoHighLevel account.
- `backend/app/crm/base.py`: the `CrmConnector` protocol and the shared retry and
  error-classification core (`HttpCrmClient`), now used by both connectors.
- `docs/integration-case-study.md`: the integration layer as built (signed webhooks,
  idempotency, retries in three layers, transient versus permanent errors, the CRM adapter and
  how a second connector plugs in), with the benchmark's measured numbers.
- `docs/ci-cd-and-deployment.md`: the CI jobs and a measured run, the image builds, Compose
  deployment, backup/restore and rollback with the lab deployment's results.

### Changed

- `LEAD_CRM_BASE_URL` defaults to empty, meaning the provider's own default (the code's old
  default named a `demo-crm` host that does not exist; Compose already set `crm-demo`).

## 0.1.0 - 2026-11-19

First public version of the reference project.

### Added

- FastAPI backend: public lead form and HMAC-signed partner webhooks, validation and
  normalisation, idempotency and duplicate rules, lead lifecycle state machine, transactional
  outbox and dispatcher, AI qualification (Ollama / OpenAI / fixture) with a strict schema and
  deterministic rules, HubSpot-style CRM adapter and demo CRM, follow-up drafts with human
  approval and sink-only delivery, audit log, Argon2id + JWT auth with refresh rotation and
  roles, PostgreSQL rate limits, retention purge.
- n8n workflows (lead pipeline, follow-up delivery, error handler) generated from one
  definition, with tested Code nodes, a setup service that imports credentials from secrets, and
  external task runners.
- React operator dashboard: pipeline overview, leads, lead detail (qualification, CRM sync,
  duplicates, draft editor, workflow runs, history), duplicate review, follow-up approvals,
  workflow runs, audit log; public demo form.
- Docker Compose deployment with hardened containers, least-privilege database roles, internal
  network, evaluation overlay for fault injection.
- Tests: unit and integration (PostgreSQL), Code node tests, workflow harness (disposable n8n),
  15 end-to-end scenarios with Playwright, 128-scenario benchmark with the real model, k6.
- CI: lint, types, tests with coverage, frontend checks, workflow checks and harness, pip/npm
  audit, gitleaks, dependency review, Docker builds, Trivy, full-stack end-to-end in fixture mode.

### Fixed during verification

- Trivy in CI found 6 fixed HIGH/CRITICAL findings (3 + 3) in the web image's nginx 1.30.6
  packages; nginx is now upgraded to 1.30.7 from nginx.org's signed repository and the unused dynamic modules removed.
- The public form crashed over plain HTTP (`crypto.randomUUID` needs a secure context).
- The n8n error workflow never ran: n8n 2.x skips unpublished error workflows; and its Code node
  read the Settings output instead of the trigger's.
- Repeated or already-answered "missing information" items from the model lowered the score.
- A follow-up could be approved while a duplicate/conflict review was open on the lead.
- Deleting a lead failed on its events (ORM cascade).
- The API refused to start when `LEAD_LLM_NUM_THREAD` was left unset (Compose passed an empty
  string).
- `docker compose up --wait` failed because the dispatcher had no health check; it now reports
  a heartbeat written by each completed loop round.
- The benchmark found a prompt-injection attempt worded as an order to "the AI model" that the
  pattern check missed and that was auto-qualified (synced and drafted, not sent). The check was
  extended without flagging ordinary automation requests; all 8 attempts are held in a re-run.
- Benchmark tooling: nine dataset leads lacked the required company; the harness waited for
  leads that intake had refused; the metrics counted operator notifications as messages to leads.
