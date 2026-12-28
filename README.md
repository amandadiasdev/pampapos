# PampaPós

![PampaPós cover with the coordination dashboard](docs/images/cover.png)

**Coursework** for Resolução de Problemas III (Problem Solving III, AL0337) at Unipampa, Campus Alegrete, first semester of 2026. Built by a team of five students.

PampaPós (Plataforma Acadêmica de Monitoramento da Pós-graduação) monitors students of graduate programs. It connects student records, advisors, work plans, credits, publications, examinations, deadlines and reports. The current configuration represents a master's program, and the coordination can adjust its rules.

## Screenshots

People and numbers in these screenshots are fictional.

| Coordination dashboard                                  | Student work plan                               |
| ------------------------------------------------------- | ----------------------------------------------- |
| ![Coordination dashboard](docs/images/coordination.png) | ![Student work plan](docs/images/work-plan.png) |

| Student credits                             | Advisor dashboard                             |
| ------------------------------------------- | --------------------------------------------- |
| ![Student credits](docs/images/credits.png) | ![Advisor dashboard](docs/images/advisor.png) |

## What the system provides

- Student, advisor, and coordination profiles with role-based navigation.
- Work plans with planned activities, stages, tasks, progress, and reusable templates.
- Configurable program parameters, requirements, normative instructions, and checklists.
- Credit validation, scholarly production registration, DOI-assisted data entry, and venues.
- Qualification and defense workflows, examining boards, final versions, and eligibility.
- Deadline extensions, enrollment locks, leaves, alerts, academic situation, and reports.
- Topic-based JSON and CSV data export/import with preview and confirmation.
- Firebase persistence isolated behind the backend data layer.

## Architecture

The repository is a monorepo with a FastAPI backend and a React frontend.

```text
backend/
├── engine/       hand-built logic-programming mechanism
├── knowledge/    facts and declarative academic rules
├── aspects/      authorization, audit, history, deadlines, and alerts
├── domain/       entities and use cases, independent of Firebase
├── data/         the only layer that accesses Firebase/Firestore
├── api/          thin FastAPI routers and request/response models
└── tests/        backend test suite

frontend/
└── src/
    ├── components/ reusable UI and shadcn components
    ├── features/   feature-specific views and services
    ├── pages/      route-level screens
    ├── services/   all backend HTTP calls
    └── index.css   Tailwind v4 design-system tokens
```

Two constraints shape the implementation:

1. Academic decisions are resolved through the hand-built logic engine. The
   rest of the backend queries it through `backend/engine/query.py`.
2. Cross-cutting concerns are implemented as native Python aspects and woven
   around domain operations. They do not leak into route handlers or business
   decisions.

## Requirements

- Python 3.12 or newer
- [`uv`](https://docs.astral.sh/uv/)
- Node.js LTS and npm
- Firebase/Firestore credentials for running the API against persistent data

## Quick start

Install dependencies once:

```bash
make install
```

If the repository is used without the optional convenience target, install
each side directly:

```bash
cd backend && uv sync
cd ../frontend && npm install
```

Configure Firebase before starting the API. Copy the backend environment
template, set the Firebase project id, and point
`GOOGLE_APPLICATION_CREDENTIALS` to a service-account JSON file kept outside
Git, for example under `backend/secrets/`.

```bash
cp backend/.env.example backend/.env
```

Start both applications with the Makefile:

```bash
make dev
```

The API is available at `http://localhost:8000` and its Swagger documentation
at `http://localhost:8000/docs`. The Vite frontend is normally available at
`http://localhost:5173`.

To run each process separately:

```bash
make backend-serve
make frontend-dev
```

If a port is already in use, stop the previous process or run the individual
command with another host/port. The Makefile uses `127.0.0.1:8000` for the API
and `127.0.0.1:5173` for Vite by default.

## Makefile commands

```text
make help            List available targets
make dev             Run backend and frontend together
make check           Run backend tests, frontend lint, and frontend build
make all             Alias for make check
make backend-test    Run the backend pytest suite
make frontend-lint   Run the frontend ESLint checks
make frontend-build  Create the production frontend build
make backend-serve   Run FastAPI with reload
make frontend-dev    Run Vite with the configured host and port
```

The validation command used before delivery is:

```bash
make check
```

## Testing and quality

The backend follows a red-green-refactor workflow. Tests cover the inference
engine in isolation, domain rules, aspects, API slices, work plans, templates,
requirements, examinations, dashboards, and data transfer.

Fourteen API tests read from Firestore and fail without Firebase credentials. The other 259 run offline.

Useful direct commands are:

```bash
cd backend && UV_CACHE_DIR=/tmp/uv-cache uv run pytest -v
cd backend && uv run black .
cd frontend && npm run lint
cd frontend && npm run build
```

Production code must keep the logic engine, knowledge base, aspects, domain,
data, and API boundaries intact. Frontend components must call backend services
through `frontend/src/services/`, not through direct `fetch` calls.

## Documentation

- `CONTEXT.md`: canonical domain vocabulary and English/PT-BR mappings.
- `docs/design-system.md`: visual language, tokens, typography, and component rules.
- `docs/adr/`: accepted architecture decisions and rejected alternatives.
- `backend/README.md`: backend architecture, Firebase setup, and tests.
- `frontend/README.md`: frontend structure, design system, and Vite commands.

## Team

| Name              | GitHub                                                                     |
| ----------------- | -------------------------------------------------------------------------- |
| Amanda Dias       | [@amandadiasdev](https://github.com/amandadiasdev)                         |
| Rafaela Pacheco   | [@rafaelapnunes](https://github.com/rafaelapnunes)                         |
| Milena Castro     | [@MilenaCastroo](https://github.com/MilenaCastroo)                         |
| Tauani Sauceda    | [@tauanisaucedaaluno-jp](https://github.com/tauanisaucedaaluno-jp)         |
| Izabel Boaventura | [@izabelboaventura-unipampa](https://github.com/izabelboaventura-unipampa) |

Faculty: Prof. Dr. Paulo Silas Severo de Souza and Prof. Dr. Silvio Ereno Quincozes.

## About this repository

This is the public copy of the team's private repository. It holds the final code, without the commit history, the course material and the internal notes.
