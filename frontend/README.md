# PampaPós — Frontend

React single-page application for PampaPós. UI text is in Portuguese (PT-BR); code
and identifiers are in English.

## Stack

- React with TypeScript
- Vite (build tooling and dev server)
- React Router for routing
- Tailwind CSS v4 with shadcn/ui (Nova preset) for styling, themed with the
  PPGES identity. See the design system below.
- ESLint and Prettier

## Structure

```
frontend/
├── src/
│   ├── components/
│   │   └── ui/       shadcn/ui components, themed with the PPGES identity
│   ├── pages/        route views (DesignSystem.tsx is the living showcase)
│   ├── services/     API calls to the backend (no fetch/axios in components)
│   ├── hooks/        shared logic
│   ├── lib/utils.ts  cn() class-name helper (shadcn)
│   ├── index.css     Tailwind v4 entry + the design-system theme tokens
│   ├── App.tsx       root component
│   └── main.tsx      entry point
└── ...               Vite-owned config (see "Vite-owned files" below)
```

Conventions:

- Components in PascalCase, one per file; the file name matches the component.
- Function components with hooks only; no class components.
- All backend calls go through `services/`; components never call fetch/axios
  directly.
- Keep state local; lift it only when shared. No global state library unless a
  concrete need appears.

## Design system

The PPGES visual identity is codified as Tailwind v4 tokens in `src/index.css`
(CSS variables consumed via `@theme`) and shadcn/ui components in
`src/components/ui/`. Blue (`#1F4E9B`) is primary, orange (`#F58220`) is the
brand accent; headings use Poppins, body uses Inter (both self-hosted, no CDN).
The living showcase is `src/pages/DesignSystem.tsx`. Full usage and governance
rules are in [`../docs/design-system.md`](../docs/design-system.md). Add a
component with `npx shadcn@latest add <name>`, then theme it with existing
tokens; never use raw hex in a component.

## Requirements

- Node.js (LTS) and npm

## Setup

```bash
cd frontend
npm install
```

## Running the dev server

```bash
npm run dev
```

The app expects the backend running at `http://localhost:8000` (see
[`../backend/README.md`](../backend/README.md)); the service functions in
`src/services/` call it, and CORS is enabled there for the Vite dev origin.
Open the URL Vite prints (usually `http://localhost:5173`).

## Build and lint

```bash
npm run build
npm run lint
```

## Vite-owned files

These started from `npm create vite@latest frontend -- --template react-ts`:
`tsconfig.node.json`, `index.html`, `eslint.config.js`, and `.gitignore`.
Others have since been customized and are now project-owned: `package.json`
(Tailwind, shadcn, fonts), `vite.config.ts` (Tailwind plugin, `@` alias),
`tsconfig.json`/`tsconfig.app.json` (path alias), `src/main.tsx`, `src/App.tsx`,
and `src/index.css` (the design-system theme). The Vite demo's `src/App.css` was
removed.
