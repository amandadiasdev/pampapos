# PampaPós Design System

The PampaPós visual identity, restructured on Google's Material Design 3 (m3.material.io) while keeping the PPGES brand palette. This document is the usage and governance reference. The source of truth is the code, not this file: design tokens live in `frontend/src/index.css` (CSS variables consumed by Tailwind v4) and component conventions live in `frontend/src/components/ui/`. The self-contained HTML previews under `docs/*-design-system-*.html` are historical validation artifacts from the previous (pre-M3) system, not the source of truth.

## Stack

- Tailwind CSS v4 (CSS-first config via `@theme` in `src/index.css`).
- shadcn/ui (Radix primitives) restyled to the M3 component specs through CSS variables.
- Icons: `lucide-react`.
- Fonts self-hosted (no CDN): Poppins (`@fontsource/poppins`) for display/headline/title roles, Inter (`@fontsource-variable/inter`) for body and label roles. M3 ships Roboto by default but supports brand typefaces; PampaPós keeps its own.

Dark mode is deferred. M3 defines the dark scheme as different tones of the same tonal palettes (e.g. primary = P80 instead of P40), so adding a `.dark` block later requires no component changes.

## Color

M3 does not pick colors by hand: brand colors act as seeds, and the system derives tonal palettes (the same hue/chroma swept across tones 0–100 in the HCT color space) from them. Equal tone means equal perceived lightness, which is what guarantees contrast: every `on-X` role sits at least 50 tones away from `X`, giving ≥ 4.5:1 (WCAG AA).

Seeds and palettes, generated with Google's `material-color-utilities`:

- PPGES blue `#1F4E9B` seeds the primary, secondary (low-chroma blue), neutral, and neutral-variant palettes.
- PPGES orange `#F58220` seeds the tertiary palette (overriding M3's default hue+60° rule so the brand orange survives).
- The error palette is the M3 standard (hue 25, chroma 84).
- Success `#3AA935` and warning `#F2B705` enter as M3 custom colors, harmonized toward the blue seed.

The brand hexes are not pasted into roles: light-scheme roles take fixed tones of each palette, so the seed blue (≈ tone 35) yields `primary` = P40 `#315CAA`, and the seed orange (≈ tone 60) yields `tertiary` = T40 `#964900` (dark enough for white text). The brand hues are intact; the tones are contrast-corrected.

Light scheme (role = palette tone):

| M3 role                                      | Hex                   | Tone        | shadcn alias                                                                  |
| -------------------------------------------- | --------------------- | ----------- | ----------------------------------------------------------------------------- |
| primary / on-primary                         | `#315CAA` / `#FFFFFF` | P40 / P100  | `--primary` / `--primary-foreground`                                          |
| primary-container / on-primary-container     | `#D8E2FF` / `#0F4491` | P90 / P30   | `--info-bg` / `--info-foreground`                                             |
| secondary-container / on-secondary-container | `#DBE2F9` / `#3F4759` | S90 / S30   | `--secondary` / `--secondary-foreground`                                      |
| tertiary / on-tertiary                       | `#964900` / `#FFFFFF` | T40 / T100  | `--brand` / `--brand-foreground`                                              |
| tertiary-container / on-tertiary-container   | `#FFDCC6` / `#723600` | T90 / T30   | —                                                                             |
| error / error-container                      | `#BA1A1A` / `#FFDAD6` | E40 / E90   | `--destructive` / —                                                           |
| surface                                      | `#FAF8FD`             | N98         | `--background`                                                                |
| surface-container-lowest → highest           | `#FFFFFF` → `#E3E2E6` | N100 → N90  | low = `--card`, default = `--popover`, high = `--muted`, highest = `--accent` |
| on-surface / on-surface-variant              | `#1B1B1F` / `#44474F` | N10 / NV30  | `--foreground` / `--muted-foreground`                                         |
| outline / outline-variant                    | `#75777F` / `#C5C6D0` | NV50 / NV80 | `--input` / `--border`                                                        |
| inverse-surface / inverse-primary            | `#303034` / `#AEC6FF` | N20 / P80   | —                                                                             |

Custom colors (harmonized, container pattern): success `#006D3F` with `-bg` `#76FCAE` and `-foreground` `#00522E`; warning `#855400` with `-bg` `#FFDDB7` and `-foreground` `#653E00`; info reuses the primary roles.

Usage: non-container roles (`primary`, `tertiary`, `error`) are high-emphasis fills paired only with their `on-` color; container roles are low-emphasis fills for badges, tonal buttons, and banners. The surface-container ladder (lowest → highest) replaces shadows as the main separation mechanism: the page sits on `surface`, cards on `surface-container-low`, menus on `surface-container`, dialogs on `surface-container-high`. Tertiary (the PPGES orange) remains a deliberate accent: one emphasis per view at most. Don't use raw hex in components; don't tint large areas with tertiary.

## Typography

The full M3 type scale, 15 roles exposed as Tailwind tokens (`text-display-large` … `text-label-small`), with the spec's sizes, line heights, weights, and tracking. Brand typefaces replace Roboto: Poppins (`font-heading`) for display, headline, and title-large; Inter (`font-sans`) for title-medium and below, body, and label.

| Role group | Sizes (large/medium/small) | Weight  | Use                                       |
| ---------- | -------------------------- | ------- | ----------------------------------------- |
| Display    | 57 / 45 / 36               | 400     | hero headlines                            |
| Headline   | 32 / 28 / 24               | 400     | page and dialog titles                    |
| Title      | 22 / 16 / 14               | 400/500 | card titles, table headers, list headers  |
| Body       | 16 / 14 / 12               | 400     | running text (body-medium is the default) |
| Label      | 14 / 12 / 11               | 500     | buttons, badges, menu items               |

Eyebrows and technical identifiers (enrollment, domain codes) keep mono, uppercase, letter-spacing 0.12em — a PampaPós convention outside the M3 scale. Rules: no heading-level skips; `tabular-nums` for table numbers; never mono in running prose.

## Spacing and layout

All spacing sits on the M3 4px grid: every margin, padding, and gap is a multiple of 4 (Tailwind units 1 = 4px, 2 = 8px, 3 = 12px, 4 = 16px, 6 = 24px, 8 = 32px). No arbitrary values (`p-[18px]`).

- Page container: 24px padding (`p-6`) on desktop, 16px (`p-4`) on mobile; content max-width per layout, centered.
- Between sections of a page: 32px (`gap-8` / `space-y-8`).
- Between cards in a grid or list: 16px (`gap-4`).
- Card internal padding: 16px (`p-4`); dialogs: 24px (`p-6`).
- Between form fields: 16px (`space-y-4`); between a label and its field: 8px; between groups of fields: 24px.
- Between an icon and its text: 8px (`gap-2`).
- Action rows (dialog/form footers): 8px between buttons, right-aligned.

## Shape, elevation, motion, states

- Shape scale (`md.sys.shape.corner.*`): `rounded-xs` 4px (text fields, menus, snackbars), `rounded-sm` 8px (chips), `rounded-md` 12px (cards), `rounded-lg` 16px (large panels), `rounded-xl` 28px (dialogs), `rounded-full` (buttons, badges, navigation indicators). Buttons are pills; fields are near-rectangular — that contrast is the M3 signature.
- Elevation: 6 levels as `shadow-level1` … `shadow-level5` utilities with the M3 shadow values. Tonal separation via surface-container roles is primary; shadows are secondary. Resting levels: filled buttons 0, cards and elevated buttons 1, menus 2, dialogs 3.
- Motion: M3 easing tokens `ease-standard` (cubic-bezier(0.2, 0, 0, 1)), `ease-emphasized-decelerate`, `ease-emphasized-accelerate`; durations 150–300ms for component transitions. `prefers-reduced-motion` is honored globally.
- Interaction states: state layers blend the content color over the container — hover 8%, focus/pressed 10% (implemented with `color-mix`). Disabled is on-surface at 12% (container) and 38% (label). Focus is a visible 3px ring (`--ring`) with 2px offset, never removed.

## Components

shadcn/ui component APIs kept intact; each restyled to its M3 spec. Variant names map to M3 as follows.

### Button (`components/ui/button.tsx`)

| Variant       | M3 button         | Container / label                            |
| ------------- | ----------------- | -------------------------------------------- |
| `default`     | Filled            | primary / on-primary                         |
| `secondary`   | Filled tonal      | secondary-container / on-secondary-container |
| `elevated`    | Elevated          | surface-container-low / primary, level 1     |
| `outline`     | Outlined          | transparent, outline border / primary        |
| `ghost`       | Text              | transparent / primary                        |
| `brand`       | Filled (tertiary) | tertiary / on-tertiary                       |
| `destructive` | Filled (error)    | error / on-error                             |

Structure: pill shape, height 40 (`default`; 32/36/56 for `xs`/`sm`/`lg`), `label-large` typography, 18px icons, hover applies the 8% state layer plus a one-level elevation lift. Do: one filled primary action per view; `brand` for a single standout; `destructive` solid for irreversible confirmations. Don't: stack multiple filled primaries.

### Form fields

M3 outlined text fields: 56px tall, 4px radius, 1px `outline` border; hover darkens the border to on-surface; focus switches it to primary at 2px; error state uses the error role. Label on top (`label-large`), helper or error caption below. Select triggers match; menus follow the menu spec.

### Feedback

`Alert` uses the container pattern: `destructive` = error-container / on-error-container; semantic alerts use the success/warning/info `-bg` + `-foreground` pairs. No left-border accent — the container color is the signal, per M3.

### Containers and navigation

`Card` = M3 elevated card: surface-container-low, 12px radius, level-1 shadow, no border. `Dialog` = M3 basic dialog: surface-container-high, 28px radius, level-3 shadow, 24px padding, `headline-small` title, right-aligned text-button actions, 32% scrim. `DropdownMenu`/`Select` menus: surface-container, 4px radius, level-2 shadow, `label-large` items with 8px vertical container padding. Navigation active items are full-rounded pills on `secondary-container` (the M3 navigation-drawer indicator).

### Selection controls

Checkbox: 18px, 2px radius, 2px on-surface-variant border; checked fills primary. Radio: 20px, 2px border; checked shows a primary ring and dot (no fill).

### Empty and loading states

Empty state: centered lucide glyph in `outline`, heading, one line, optional filled action. Loading: `Skeleton` (surface-container-highest, 8px radius) shaped like the incoming content; spinner (`loader-2`, primary) for point actions.

### Domain components (UI in PT-BR)

Status badges (`Badge`, full-rounded, `label-small`, container colors):

| Concept             | Code value     | UI label (PT-BR) | Variant     |
| ------------------- | -------------- | ---------------- | ----------- |
| AcademicSituation   | `regular`      | Regular          | info        |
| AcademicSituation   | `in_extension` | Em prorrogação   | warning     |
| AcademicSituation   | `concluded`    | Concluído        | success     |
| AcademicSituation   | `dismissed`    | Desligado        | destructive |
| ChecklistItemStatus | `fulfilled`    | Cumprido         | success     |
| ChecklistItemStatus | `pending`      | Pendente         | neutral     |

Tables: M3 has no data-table spec; PampaPós composes one from tokens — `title-small` headers, `body-medium` cells, outline-variant dividers, `tabular-nums` right-aligned numerics, status badge in the last column.

## Iconography

`lucide-react`, outline style: 18px inside buttons (M3 button icon size), 20px in `lg` controls, 24px standalone. No emoji as icons.

## Voice and tone (UI copy, PT-BR)

Formal and direct, the register of program coordination. Short labels carry no terminal period (`Cadastrar atividade`); full sentences in helper text do. Use the domain's canonical PT-BR terms from `CONTEXT.md` (discente, orientador, situação, crédito). Error messages state what to do, not just what failed.

## Accessibility

- Contrast is structural: the tone system guarantees ≥ 4.5:1 for every on-role pair (WCAG AA).
- Focus is always a visible 3px ring with 2px offset; never removed.
- Keyboard navigation and ARIA via the Radix primitives; `aria-busy` on loading buttons, `aria-invalid` on errored fields.
- Respect `prefers-reduced-motion`.

## Deviations from the M3 spec

Documented deliberately rather than blended silently:

- Typefaces: Poppins + Inter instead of Roboto (M3 explicitly allows brand typefaces).
- Density: menu items and table rows are denser than the 48/52px spec values, fitting an administrative web app; shape, color, and type follow the spec.
- Tertiary palette is seeded by the brand orange instead of the default hue+60° derivation — this is the mechanism M3 itself prescribes for preserving a second brand color.
- The dialog default width is 448px, within the spec's 280–560 range.

## Governance

- Source of truth: `frontend/src/index.css` (tokens) and `frontend/src/components/ui/` (components). This document explains intent and usage.
- Regenerating the palettes (e.g. new seed, dark scheme): use Google's `@material/material-color-utilities` (`CorePalette.of(seed)` + `TonalPalette.fromInt` for tertiary; `Blend.harmonize` for custom colors) and transcribe the tones listed above.
- Adding a component: `npx shadcn@latest add <component>` (run the local binary, since the `npx` wrapper is intercepted in this environment), then restyle it to its M3 spec with the tokens above. Do not introduce raw hex.
- A new color, type, or radius value is a token first (CSS variable + `@theme` mapping), then used by name.
- The HTML previews in `docs/` are append-only history; the live showcase page is `frontend/src/pages/DesignSystem.tsx`.
