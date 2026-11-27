---
name: Sovereign Observability
colors:
  surface: '#f8f9ff'
  surface-dim: '#cbdbf5'
  surface-bright: '#f8f9ff'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#eff4ff'
  surface-container: '#e5eeff'
  surface-container-high: '#dce9ff'
  surface-container-highest: '#d3e4fe'
  on-surface: '#0b1c30'
  on-surface-variant: '#3f484b'
  inverse-surface: '#213145'
  inverse-on-surface: '#eaf1ff'
  outline: '#6f797b'
  outline-variant: '#bec8cb'
  surface-tint: '#006876'
  primary: '#005460'
  on-primary: '#ffffff'
  primary-container: '#0f6e7c'
  on-primary-container: '#a0eefe'
  inverse-primary: '#85d2e2'
  secondary: '#0051d5'
  on-secondary: '#ffffff'
  secondary-container: '#316bf3'
  on-secondary-container: '#fefcff'
  tertiary: '#005923'
  on-tertiary: '#ffffff'
  tertiary-container: '#007431'
  on-tertiary-container: '#7efb96'
  error: '#ba1a1a'
  on-error: '#ffffff'
  error-container: '#ffdad6'
  on-error-container: '#93000a'
  primary-fixed: '#a1efff'
  primary-fixed-dim: '#85d2e2'
  on-primary-fixed: '#001f25'
  on-primary-fixed-variant: '#004e59'
  secondary-fixed: '#dbe1ff'
  secondary-fixed-dim: '#b4c5ff'
  on-secondary-fixed: '#00174b'
  on-secondary-fixed-variant: '#003ea8'
  tertiary-fixed: '#7ffc97'
  tertiary-fixed-dim: '#62df7d'
  on-tertiary-fixed: '#002109'
  on-tertiary-fixed-variant: '#005320'
  background: '#f8f9ff'
  on-background: '#0b1c30'
  surface-variant: '#d3e4fe'
typography:
  headline-xl:
    fontFamily: Inter
    fontSize: 2rem
    fontWeight: '600'
    lineHeight: 2.5rem
    letterSpacing: -0.025em
  headline-lg:
    fontFamily: Inter
    fontSize: 1.5rem
    fontWeight: '600'
    lineHeight: 2rem
    letterSpacing: -0.02em
  headline-sm:
    fontFamily: Inter
    fontSize: 1.125rem
    fontWeight: '600'
    lineHeight: 1.5rem
    letterSpacing: -0.01em
  body-lg:
    fontFamily: Inter
    fontSize: 1rem
    fontWeight: '400'
    lineHeight: 1.5rem
  body-md:
    fontFamily: Inter
    fontSize: 0.875rem
    fontWeight: '400'
    lineHeight: 1.25rem
  body-sm:
    fontFamily: Inter
    fontSize: 0.75rem
    fontWeight: '400'
    lineHeight: 1rem
  label-md:
    fontFamily: Inter
    fontSize: 0.875rem
    fontWeight: '500'
    lineHeight: 1.25rem
  label-sm:
    fontFamily: Inter
    fontSize: 0.75rem
    fontWeight: '600'
    lineHeight: 1rem
    letterSpacing: 0.05em
  code-md:
    fontFamily: JetBrains Mono
    fontSize: 0.8125rem
    fontWeight: '400'
    lineHeight: 1.25rem
  code-sm:
    fontFamily: JetBrains Mono
    fontSize: 0.75rem
    fontWeight: '400'
    lineHeight: 1rem
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  gutter: 1rem
  gutter-desktop: 1.5rem
  margin: 1rem
  margin-desktop: 2rem
  space-xs: 0.25rem
  space-sm: 0.5rem
  space-md: 1rem
  space-lg: 1.5rem
  space-xl: 2rem
---

## Brand & Style

This design system delivers a calm, high-assurance enterprise dashboard aesthetic tailored specifically for government IT operators, privacy compliance officers, and public-sector site reliability engineers. The visual identity emphasizes institutional trust, sovereign data protection, operational precision, and stress-reducing clarity.

### Aesthetics & Tone
- **Calm, High-Information Density:** Interfaces prioritize structured scannability over decorative flair. The workspace eliminates sensory noise to prevent alert fatigue during mission-critical incidents.
- **Architectural Flat Modernism:** Visual hierarchy relies on razor-thin micro-borders, clean division planes, and intentional whitespace rather than dramatic depth, complex gradients, or decorative skeuomorphism.
- **Privacy-Forward Grounding:** Data obfuscation, synthetic tokenization, and sovereign boundary markers are rendered with deliberate visual distinction, treating audit trails and compliance postures as first-class UI citizens.
- **Visual Discipline:** Zero stock imagery, zero decorative illustrations, zero multi-stop gradients. Every pixel serves informational fidelity, contextual telemetry, and rapid remediation.

## Colors

The palette is engineered for prolonged daylight operational shifts in institutional command environments. The default base layer is a cool slate-tinted canvas `#F4F6F8` supporting crisp, elevated pure-white `#FFFFFF` operational surfaces.

### Primary & Functional Roles
- **Brand Teal (`#0F6E7C`):** Anchors global navigation, primary command executions, focus states, and the primary platform wordmark.
- **Border & Structure Neutral (`#E2E8F0` / `#E5E7EB`):** Subtle, non-intrusive container dividers and data table grid lines that delineate without high-contrast visual clutter.
- **Text & Telemetry Neutral:** Ink Primary (`#0F172A`) for high-contrast legibility, Ink Secondary (`#475569`) for metadata, and Muted (`#94A3B8`) for timestamps and passive labels.

### Telemetry & Health States
Color alone must never be used to communicate state; every telemetry indicator must pair these precise chromatic tokens with persistent, explicit textual badges:
- **Excellent (`#16A34A`):** Low-latency nominal operations, compliant PII scrub pipelines, healthy synthetic probes. Badge: `EXCELLENT`.
- **Good (`#2563EB`):** Stable secondary thresholds, minor non-blocking latency, standard maintenance window. Badge: `GOOD`.
- **Fair (`#D97706`):** Degraded anomaly threshold, privacy-scrubber queue backlog, elevated memory utilization. Badge: `FAIR`.
- **Poor (`#DC2626`):** Critical threshold breach, data-sovereignty leak warning, service disruption. Badge: `POOR`.

## Typography

The typographic hierarchy utilizes `Inter` for all administrative interfaces, analytical readouts, and systemic prose, capitalizing on its tall x-height and mechanical legibility across high-density layouts. `JetBrains Mono` handles all technical telemetry payloads, raw AIOps anomaly traces, sanitized JSON logs, SQL queries, and sample data mock IDs.

### Rules of Application
- **Section & Platform Headings:** Rendered in semi-bold weights (`600`) with tight letter tracking to maintain structural compactness.
- **Numeric Telemetry & Key Metrics:** Monospaced tabular numerals (`font-feature-settings: 'tnum' 1`) are mandatory within analytical dashboards, ensuring metric values align seamlessly during live updates.
- **Log and Payload Rendering:** Pure monospaced typefaces (`JetBrains Mono`) must be enclosed within dedicated background shields, with line-height preserved at `1.25rem` to avoid baseline shifts during horizontal code scanning.

## Layout & Spacing

The system implements a rigid desktop-first 12-column analytical grid with fixed outer bounds (`max-width: 1600px`) centered on widescreen command monitors, collapsing cleanly across smaller screens.

### Grid & Viewport Breakdown
- **Desktop (1280px+):** Fixed 240px persistent collateral sidebar, dynamic 12-column canvas with 24px (`space-lg`) gutters, and 32px (`space-xl`) canvas margins.
- **Tablet / Small Workstation (768px - 1279px):** Collapsible icon rail navigation (64px), 8-column layout with 16px (`space-md`) gutters and 24px margins. Heavy multi-metric cards wrap cleanly into two columns.
- **Mobile (Below 768px):** Single-column stacked stream, sheet-drawer navigation, 16px margins, edge-to-edge telemetry tables with sticky indicator columns.

### Density & Vertical Rhythm
Component internal padding scales tightly: `space-sm` (8px) for badges, chips, and compact inputs; `space-md` (16px) for standard table cell padding and interactive elements; `space-lg` (24px) for parent analytical cards and metric widget enclosures.

## Elevation & Depth

To preserve an austere, reliable, and high-performance government workstation feel, this design system avoids multi-tier stacked drop-shadows and heavy blurs. Visual elevation is attained primarily through planar layering, color division, and crisp micro-borders.

### Structural Planes
- **Ground Floor Canvas (`#F4F6F8`):** The structural underpinning holding grid gutters and platform frame boundaries.
- **Surface Layer (`#FFFFFF`):** All analytical modules, card enclosures, operational tables, and control ribbons live on pure white `#FFFFFF`.
- **Micro-Borders (Low-Contrast Outlines):** Surfaces are demarcated strictly with a crisp `1px solid #E2E8F0` or `#E5E7EB` outline. No borderless cards on canvas.
- **Operational Shadows:** Reserved exclusively for floating modal overlays, dropdown flyouts, and critical alert sheets. These elements utilize a single, restrained ambient diffusion: `0 4px 6px -1px rgba(15, 23, 42, 0.05), 0 2px 4px -2px rgba(15, 23, 42, 0.05)`.

## Shapes

The design system maintains an intentional corner radius profile of exactly `8px` (`0.5rem`) for standard operational containers. This subtle softening removes visual hostility while maintaining the structured, squared rigor demanded by mission-critical government infrastructure.

### Curvature Guidelines
- **Cards & Data Modules:** Explicitly locked to `8px` (`roundedness: 2`). Inner nested surfaces (such as raw log windows or sample payload frames) step down to `4px` to maintain concentricity.
- **Buttons, Form Inputs, & Select Triggers:** Standardized at `6px` or `8px` (`roundedness: 2`) to maintain continuity with card shells.
- **Status Pills & Operational Badges:** Rendered as full pill contours (`9999px`) to immediately visually differentiate dynamic operational status chips from structural, square-cornered UI buttons and cards.

## Components

### Buttons & Interactive Controls
- **Primary Action:** Solid Deep Teal (`#0F6E7C`) background, white text (`#FFFFFF`), `font-weight: 500`, 8px radius. Hover state advances to darker teal (`#0B525D`). Active state to `#083C44`.
- **Secondary / Utility:** Surface white `#FFFFFF` with 1px border `#E2E8F0`, slate text `#334155`. Hover applies background `#F8FAFC` and border `#CBD5E1`.
- **Destructive:** Crimson border `#DC2626`, crimson text `#DC2626`, soft background hover `#FEF2F2`.

### Health Status Badges
Status indicators must always contain both a 6px solid dot indicator and capitalized text:
- **Excellent:** Background `#F0FDF4`, border `#BBF7D0`, text `#16A34A`, label: `● EXCELLENT`.
- **Good:** Background `#EFF6FF`, border `#BFDBFE`, text `#2563EB`, label: `● GOOD`.
- **Fair:** Background `#FFFBEB`, border `#FDE68A`, text `#D97706`, label: `● FAIR`.
- **Poor:** Background `#FEF2F2`, border `#FECACA`, text `#DC2626`, label: `● POOR`.

### Analytical Cards & Data Tables
- **Cards:** Pure white `#FFFFFF` surface, 8px radius, 1px border `#E2E8F0`, 24px internal padding. Header row features a standardized bottom-divider border (`#F1F5F9`) separating the card title from the metric body.
- **Data Tables:** Outer wrapper enclosed in 1px `#E2E8F0`. Header row uses `#F8FAFC` background with all-caps monospaced subheadings (`label-sm`). Table row borders use `#F1F5F9`. Hover state switches row to `#F8FAFC`.

### Form Fields & Inputs
- **Base Style:** 36px height, pure white surface `#FFFFFF`, 1px border `#CBD5E1`, 8px radius, text `0.875rem`.
- **Focus State:** 1px border `#0F6E7C` with a matching `0 0 0 3px rgba(15, 110, 124, 0.15)` focus ring.
- **Checkboxes & Radios:** Teal fill `#0F6E7C` when checked, 1px border `#94A3B8` when unchecked.

### Specialized Government Telemetry Components
- **Payload & Log Viewer:** Inset dark or light-gray terminal box (`#F8FAFC`) with 1px border `#E2E8F0`, using `code-md` (`JetBrains Mono`). Sensitive applicant PII (SSN, income, address) is displayed with explicit `[TOKENIZED_REDACTION]` tags styled with a subtle amber badge.
- **Data-Origin Flags:** Explicit metadata tags attached to log events labeling compliance scope: `[FEDRAMP-HIGH]`, `[SOC2-PII-SCRUBBED]`, or `[STATE-LOCAL-SECURE]`.