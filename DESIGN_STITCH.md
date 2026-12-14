---
name: RSU UNAB Intranet
colors:
  surface: '#f8f9ff'
  surface-dim: '#ccdbf4'
  surface-bright: '#f8f9ff'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#eff4ff'
  surface-container: '#e6eeff'
  surface-container-high: '#dde9ff'
  surface-container-highest: '#d5e3fd'
  on-surface: '#0d1c2f'
  on-surface-variant: '#44474e'
  inverse-surface: '#233144'
  inverse-on-surface: '#ebf1ff'
  outline: '#74777f'
  outline-variant: '#c4c6cf'
  surface-tint: '#485f83'
  primary: '#00142f'
  on-primary: '#ffffff'
  primary-container: '#0f294a'
  on-primary-container: '#7a91b7'
  inverse-primary: '#b0c8f1'
  secondary: '#455f88'
  on-secondary: '#ffffff'
  secondary-container: '#b6d0ff'
  on-secondary-container: '#3f5882'
  tertiary: '#001626'
  on-tertiary: '#ffffff'
  tertiary-container: '#002b45'
  on-tertiary-container: '#2f96db'
  error: '#ba1a1a'
  on-error: '#ffffff'
  error-container: '#ffdad6'
  on-error-container: '#93000a'
  primary-fixed: '#d5e3ff'
  primary-fixed-dim: '#b0c8f1'
  on-primary-fixed: '#001b3b'
  on-primary-fixed-variant: '#30476a'
  secondary-fixed: '#d6e3ff'
  secondary-fixed-dim: '#adc7f7'
  on-secondary-fixed: '#001b3c'
  on-secondary-fixed-variant: '#2d476f'
  tertiary-fixed: '#cce5ff'
  tertiary-fixed-dim: '#93ccff'
  on-tertiary-fixed: '#001d31'
  on-tertiary-fixed-variant: '#004b73'
  background: '#f8f9ff'
  on-background: '#0d1c2f'
  surface-variant: '#d5e3fd'
typography:
  headline-xl:
    fontFamily: Inter
    fontSize: 32px
    fontWeight: '700'
    lineHeight: 40px
    letterSpacing: -0.02em
  headline-xl-mobile:
    fontFamily: Inter
    fontSize: 24px
    fontWeight: '700'
    lineHeight: 32px
    letterSpacing: -0.01em
  headline-lg:
    fontFamily: Inter
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
    letterSpacing: -0.01em
  headline-sm:
    fontFamily: Inter
    fontSize: 18px
    fontWeight: '600'
    lineHeight: 26px
  title-md:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '600'
    lineHeight: 24px
  body-lg:
    fontFamily: Inter
    fontSize: 15px
    fontWeight: '400'
    lineHeight: 22px
  body-md:
    fontFamily: Inter
    fontSize: 13px
    fontWeight: '400'
    lineHeight: 20px
  body-sm:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '400'
    lineHeight: 16px
  label-md:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '600'
    lineHeight: 16px
    letterSpacing: 0.01em
  label-sm:
    fontFamily: Inter
    fontSize: 11px
    fontWeight: '600'
    lineHeight: 14px
    letterSpacing: 0.02em
  data-tabular:
    fontFamily: Inter
    fontSize: 13px
    fontWeight: '500'
    lineHeight: 18px
rounded:
  sm: 0.125rem
  DEFAULT: 0.25rem
  md: 0.375rem
  lg: 0.5rem
  xl: 0.75rem
  full: 9999px
spacing:
  gutter: 1rem
  gutter-desktop: 1.5rem
  margin: 1rem
  margin-desktop: 2rem
  space-xs: 0.25rem
  space-sm: 0.5rem
  space-md: 0.75rem
  space-lg: 1rem
  space-xl: 1.5rem
---

## Brand & Style

This design system establishes an institutional, authoritative, and modern operational environment for the University Social Responsibility (RSU) Intranet at the Universidad Nacional de Barranca (UNAB). It is engineered for university administrators, project coordinators, faculty, students, and institutional reviewers who manage social impact initiatives, community partnerships, sustainability projects, and regulatory reporting.

The aesthetic fuses **Corporate / Modern** precision with functional **Academic Utilitarianism**:
- **Trust & Rigor:** High structural legibility that aligns with official public sector governance and academic audit requirements.
- **Clarity & Efficiency:** High-density data dashboards, clear KPI reporting tiers, and low visual noise to facilitate complex document tracking and evaluation flows.
- **Civic Pride & Modernity:** Deep governmental navy tones combined with vibrant coastal-intellectual cyan/teal accents that evoke civic engagement and institutional vitality.

## Colors

The palette balances public administration gravitas with contemporary digital workspace readability.

### Structural Roles
- **Primary (`#0F294A`):** Deep institutional blue. Anchors persistent shell elements, primary actions, heavy table headers, and structural headings.
- **Secondary (`#1A365D`):** Classic navy blue. Used for sidebar sub-menus, card headers, active state accents, and secondary navigation markers.
- **Tertiary / Accent (`#0284C7` & `#0D9488`):** Academic cyan and teal. Highlights interactive touchpoints, key progress bars, active tab indicator lines, and highlighted metric indicators.
- **Neutral Surface & Background (`#F8FAFC`, `#F1F5F9`, `#FFFFFF`):** High-efficiency backgrounds that reduce optical fatigue during extended review sessions while preserving crisp card segmentation via `#E2E8F0` borders.
- **High-Contrast Text (`#0F172A` & `#334155`):** Dark slate tones delivering WCAG AAA-compliant contrast for data tables and dense legal or administrative criteria text.

### Semantic Tiers
- **Approved / Open / Active:** Emerald green (`#059669` fill, `#ECFDF5` container, `#065F46` label).
- **In Evaluation / In Progress:** Amber/Ochre (`#D97706` fill, `#FFFBEB` container) or Tertiary Blue (`#0284C7` fill, `#F0F9FF` container).
- **Observed / Non-Compliant:** Crimson red (`#DC2626` fill, `#FEF2F2` container, `#991B1B` label).
- **Closed / Archived:** Neutral slate (`#64748B` fill, `#F1F5F9` container, `#334155` label).

## Typography

The type system relies on **Inter** to ensure maximum legibility across complex multi-column spreadsheets, document validation checklists, and high-density forms.

- **Numbers & Metrics:** Use `font-variant-numeric: tabular-nums` across all KPI displays, table row values, budget listings, and date timestamps to maintain vertical alignment.
- **Hierarchy:** Strict weight distribution (400 for continuous descriptive text, 500 for secondary technical labels, 600 for card headers/table headers, and 700 for executive summaries).
- **Scale Compactness:** Base desktop reading size defaults to `13px` (`body-md`) for content grids and tables to support information-dense workflows without compromising WCAG readability thresholds.

## Layout & Spacing

The intranet architecture operates on a responsive fluid-grid framework paired with a collapsible structured sidebar.

- **Sidebar Navigation:** Fixed width of `260px` on desktop screen widths (`>=1024px`), collapsing to an icon rail (`68px`) or off-canvas drawer on mobile/tablet screens.
- **Main Canvas:** Fluid workspace with a max constraint of `1600px` for high-resolution desktop terminals, centered with dynamic auto margins on ultra-wide displays.
- **Grid Architecture:** 12-column layout with standard `1.5rem` (`24px`) gutters on desktop, adapting to a 4-column layout with `1rem` (`16px`) gutters on mobile devices.
- **Density Controls:** Component internal padding uses compact steps (`space-sm` for table cells and chips, `space-md` for standard forms, `space-lg` for KPI metric cards) to preserve screen real estate for substantive administrative information.

## Elevation & Depth

Visual hierarchy is maintained via **Tonal Layering** and **Low-Contrast Structural Outlines**, minimizing drop shadows to keep data views crisp and print-friendly:

- **Canvas Level (Elevation 0):** Background surface in `#F8FAFC` or `#F1F5F9`.
- **Surface Level (Elevation 1):** Primary cards, table bodies, and data containers in pure `#FFFFFF`, bounded by a single-pixel structural stroke (`#E2E8F0`).
- **Accentuated Surface (Elevation 2):** Hover states on actionable table rows and selected KPI cards, featuring a light diffuse shadow: `0 2px 4px -1px rgba(15, 41, 74, 0.04), 0 4px 6px -2px rgba(15, 41, 74, 0.03)` with a border shift to `#CBD5E1`.
- **Overlay Level (Elevation 3):** Modal evaluation dialogs, context filters, and drop-down menus elevated with `0 10px 15px -3px rgba(15, 41, 74, 0.08), 0 4px 6px -4px rgba(15, 41, 74, 0.03)` over a `#0F172A` backdrop mask at 45% opacity.

## Shapes

The interface utilizes a **Soft (`1`)** shape language, communicating institutional order and professional restraint:

- **Structural Containers:** Cards, data tables, and major panels use `rounded` (`0.25rem` / `4px`) or `rounded-lg` (`0.5rem` / `8px`) corners.
- **Interactive Controls:** Form inputs, action buttons, select fields, and modal containers use `rounded` (`4px`) geometry.
- **Status Badges & Chips:** Fully pill-rounded (`9999px`) to create an immediate visual distinction between functional buttons and non-clickable informational metadata.

## Components

### Buttons
- **Primary:** Solid `#0F294A` background, white label, `4px` radius, `36px` height. Hover transitions to `#1A365D`. Focus ring uses `#0284C7` with a 2px offset.
- **Secondary:** Surface `#FFFFFF`, border `1px solid #CBD5E1`, text `#1A365D`. Hover brings `#F8FAFC` fill.
- **Tertiary / Subdued:** Ghost button with `#334155` text, background transparent, active hover in `#F1F5F9`.

### Badges & Status Indicators
- **Form:** Pill-shaped (`rounded-full`), height `22px`, font size `11px`, font weight `600`, horizontal padding `8px`.
- **Approved / Aprobado:** Fill `#ECFDF5`, text `#065F46`, left-aligned 6px dot in `#059669`.
- **In Evaluation / En Evaluación:** Fill `#FEF3C7`, text `#92400E`, dot in `#D97706`.
- **Observed / Observado:** Fill `#FEF2F2`, text `#991B1B`, dot in `#DC2626`.
- **Closed / Concluido:** Fill `#F1F5F9`, text `#475569`, dot in `#64748B`.

### Tables (Data-Dense & Auditable)
- **Header:** Sticky `#F8FAFC` background with subtle bottom border (`1px solid #E2E8F0`), uppercase `11px` tracking with `#64748B` text color.
- **Rows:** Minimum height of `44px`, vertical cell padding `8px 12px`, alternating zebra tint (optional for >50 rows: `#FFFFFF` / `#FAFAFA`). Hover state triggers `#F8FAFC`.
- **Alignment:** Financial amounts, percentages, and student participant counts are right-aligned with tabular numbers; statuses and dates are centered; initiative titles are left-aligned.

### KPI Metric Cards
- **Structure:** Surface white, `1px solid #E2E8F0`, padding `16px`, `rounded-lg`.
- **Hierarchy:** Top row houses the indicator label (`12px`, `#64748B`) and contextual icon in institutional accent; middle row features the raw metric (`28px`, bold, `#0F172A`); bottom row presents comparative semester trends (e.g., `+12.4% vs 2023-II` in `#059669`).

### Form Elements & Text Inputs
- **Base Input:** Height `38px`, padding `0 12px`, border `1px solid #CBD5E1`, text `13px` `#0F172A`. Placeholder `#94A3B8`.
- **Active / Focus:** Border `#0284C7` with a subtle outline glow (`box-shadow: 0 0 0 3px rgba(2, 132, 199, 0.15)`).
- **Validation State:** Red outline `#DC2626` accompanied by a micro-copy error label below the field (`11px`, `#DC2626`).

### Navigation Sidebar
- **Header:** Houses the UNAB emblem alongside "RSU Intranet" titling.
- **Item States:** Default text `#64748B` with matching iconography. Active items feature an `#EFF6FF` background, `#0284C7` text, and a solid `3px` left border marker in `#0284C7`.