# PampaPós — Backend

FastAPI backend for PampaPós, built around two paradigms: a hand-written Logic
Programming inference engine and Aspect-Oriented Programming with native Python
only. No external logic-programming or AOP library is used.

## Architecture

```
backend/
├── engine/          logic engine mechanism: terms, unification, substitution, resolution
│   └── query.py     the single query interface the rest of the system uses
├── knowledge/
│   ├── facts.py     fact base (derived from registered data)
│   └── rules.py     rule base (program policies as named clauses)
├── aspects/         one module per aspect (authz, audit, history, deadlines, alerts)
├── domain/          entities and operations, free of cross-cutting code
├── data/            thin data layer; the only place that talks to Firebase
├── api/             FastAPI routers (thin, delegate to domain)
└── tests/           test suite (TDD; engine tested in isolation first)
```

Hard boundaries keep the paradigms separable:

- `engine/` holds the mechanism only. The rest of the system queries logic
  exclusively through `engine/query.py` and never reaches into resolution
  internals.
- `knowledge/facts.py` and `knowledge/rules.py` hold the fact and rule bases,
  separate from the engine.
- `domain/` resolves academic decisions as queries to the engine, never as
  if/else chains. It depends on the `data/` interface, never on the Firebase
  SDK directly.
- Cross-cutting concerns live in `aspects/`, woven into operations, never
  written inside route handlers or domain operations.

## Requirements

- Python >= 3.12
- [uv](https://docs.astral.sh/uv/) for dependency management

## Setup

```bash
cd backend
uv sync
```

## Firebase configuration

The data layer talks to Cloud Firestore, so the API needs a service account
credential and a `.env` file. The logic engine, the aspects, and the test suite
do not need Firebase (tests use in-memory fakes).

1. In the Firebase console: Project settings → Service accounts → Generate new
   private key. A JSON file downloads.
2. Place it at `backend/secrets/serviceAccount.json` (the `secrets/` folder is
   gitignored, so the key never reaches the repository).
3. Copy the env template and fill in your values:
   ```bash
   cp .env.example .env
   ```
   Set `GOOGLE_APPLICATION_CREDENTIALS` to the absolute path of the JSON above
   and `FIREBASE_PROJECT_ID` to your project id.
4. In the Firebase console: Firestore Database → Create database (test mode is
   enough for development).

## Running the API

```bash
uv run uvicorn api.main:app --reload --port 8000
```

Interactive API docs (Swagger UI) are then at `http://localhost:8000/docs`,
where every endpoint can be tried without a frontend.

## Running the tests

```bash
uv run python -B -m pytest -v
```

TDD is mandatory: write a failing test first, make it pass with the simplest
code, then refactor. The logic engine is tested in isolation (unification,
substitution, resolution on small fact/rule sets) before being wired to the
academic domain.

## Formatting

```bash
uv run black .
```

Formatter: black, line length 120.
