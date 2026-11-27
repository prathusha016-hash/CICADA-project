---
name: Government Observability & Intelligence
colors:
  surface: '#f8f9fb'
  surface-dim: '#d8dadc'
  surface-bright: '#f8f9fb'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#f2f4f6'
  surface-container: '#eceef0'
  surface-container-high: '#e6e8ea'
  surface-container-highest: '#e0e3e5'
  on-surface: '#191c1e'
  on-surface-variant: '#3f484b'
  inverse-surface: '#2d3133'
  inverse-on-surface: '#eff1f3'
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
  background: '#f8f9fb'
  on-background: '#191c1e'
  surface-variant: '#e0e3e5'
typography:
  display-lg:
    fontFamily: Inter
    fontSize: 36px
    fontWeight: '600'
    lineHeight: 44px
    letterSpacing: -0.02em
  display-lg-mobile:
    fontFamily: Inter
    fontSize: 28px
    fontWeight: '600'
    lineHeight: 36px
    letterSpacing: -0.01em
  headline-lg:
    fontFamily: Inter
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
    letterSpacing: -0.015em
  headline-md:
    fontFamily: Inter
    fontSize: 20px
    fontWeight: '600'
    lineHeight: 28px
    letterSpacing: -0.01em
  headline-sm:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '600'
    lineHeight: 24px
    letterSpacing: -0.005em
  body-lg:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
  body-md:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
  body-sm:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '400'
    lineHeight: 16px
  label-lg:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '500'
    lineHeight: 20px
  label-md:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '500'
    lineHeight: 16px
  label-sm:
    fontFamily: Inter
    fontSize: 11px
    fontWeight: '600'
    lineHeight: 14px
    letterSpacing: 0.02em
  code-metric:
    fontFamily: Inter
    fontSize: 13px
    fontWeight: '500'
    lineHeight: 18px
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  gutter: 1.5rem
  gutter-mobile: 1rem
  margin: 2rem
  margin-mobile: 1rem
  space-xs: 0.25rem
  space-sm: 0.5rem
  space-md: 1rem
  space-lg: 1.5rem
  space-xl: 2rem
---

## Brand & Style

This design system delivers an enterprise-grade, privacy-conscious AIOps platform tailored for public sector operations, mission-critical infrastructure, and high-compliance enterprise environments. The aesthetic leans into high-clarity minimalism and structured data presentation, merging institutional authority with contemporary operational tooling.

### Visual Signature
- **Clarity over embellishment:** Zero decorative blurs or non-functional gradients. Interfaces prioritize immediate situational awareness, rapid incident triaging, and zero visual ambiguity.
- **Controlled spatial density:** Data-dense layouts balanced with expansive, deliberate structural margins, ensuring complex metric arrays and privacy audit logs do not induce cognitive fatigue.
- **Architectural precision:** Crisp geometric divisions, subtle hair-thin borders, and prominent typography establish uncompromising order and accountability.

## Colors

The palette establishes strict hierarchical contrast anchored by deep institutional teal, engineered to meet or exceed WCAG 2.1 AAA contrast guidelines across data tables, telemetry monitors, and operational dashboards.

### Core Architecture
- **Primary (`#0F6E7C`):** Institutional Teal. Represents foundational command, primary actions, active navigation anchors, and focal metrics.
- **Neutral Canvas (`#F4F6F8`):** Off-white base canvas providing an intentional contrast layer behind white content containers.
- **Surface Layer (`#FFFFFF`):** High-clarity white surface dedicated to cards, table rows, and metric widgets.
- **Border Trim (`#E2E8F0` / `#E5E7EB`):** Subtle structural dividing line separating visual zones without adding visual mass.

### Operational State Color Rules
Health indicators must never rely solely on color hue; every status indicator pairs with an accessible badge, icon, and explicit typography label:
- **Excellent (`#16A34A` / Text: `#15803D`, Surface tint: `#F0FDF4`):** Stable telemetry, verified privacy guardrails, optimal throughput.
- **Good (`#2563EB`, Surface tint: `#EFF6FF`):** Normal operating conditions, automated balancing active.
- **Fair (`#D97706` / Text: `#B45309`, Surface tint: `#FFFBEB`):** Minor latency degradation, privacy policy throttle warning, metric variance.
- **Poor / Critical (`#DC2626` / Text: `#991B1B`, Surface tint: `#FEF2F2`):** Breached SLAs, systemic failure, or critical privacy redaction incident.

## Typography

Inter serves as the singular typographic standard across all interfaces, capitalizing on its tall x-height, clear numeric tabular spacing, and superior legibility on digital display panels.

### Application Rules
- **Tabular Figures:** Numbers in telemetry dashboards, latencies, timestamps, and uptime logs must render with tabular figures (`font-variant-numeric: tabular-nums`) to prevent horizontal shifting during live data streaming.
- **Hierarchy:** High-level system headlines use semi-bold (`600`) weights with tight letter-spacing to command authority without occupying undue vertical space. Operational tables and micro-metrics use `label-md` or `label-sm` with slight uppercase tracking to maintain scan-ability.

## Layout & Spacing

The system enforces a 12-column fluid grid system pinned to a maximum canvas width of `1600px`, anchored over an 8-point base rhythm.

### Breakpoints & Canvas Logic
- **Desktop (1280px+):** 12-column grid, `margin`: `2rem` (32px), `gutter`: `1.5rem` (24px). Accommodates concurrent visual panels: side navigation, global health ribbon, multi-series timecharts, and raw telemetry log views.
- **Tablet (768px - 1279px):** 8-column grid, `margin`: `1.5rem` (24px), `gutter`: `1rem` (16px). Secondary telemetry panels collapse into tabbed interfaces.
- **Mobile (< 768px):** 4-column grid, `margin-mobile`: `1rem` (16px), `gutter-mobile`: `1rem` (16px). Data streams stack linearly into single-column cards; dense metric matrices convert into expandable accordion modules.

### Component Spacing Rules
- Card inner padding strictly adheres to `space-lg` (24px) for analytical views and `space-md` (16px) for compact status feeds.
- Metric key-value pairings maintain a tight `space-xs` (4px) vertical distance to associate value and label immediately.

## Elevation & Depth

Visual hierarchy is communicated via clean planar surface changes and hairline borders rather than heavy drop shadows. This preserves a lightweight, authoritative government computing look and feel.

### Planar Architecture
- **Layer 0 (Canvas Base):** System backdrop `#F4F6F8`.
- **Layer 1 (Data Cards & Workspaces):** Pure white surfaces (`#FFFFFF`) framed with a 1px border of `#E2E8F0`. Shadows are deliberately omitted or kept to an ultra-subtle ambient floor: `0 1px 2px 0 rgba(0, 0, 0, 0.05)`.
- **Layer 2 (Dropdowns, Flyouts & Modals):** Pure white surfaces (`#FFFFFF`) with a 1px border of `#CBD5E1` and an elevated structural drop: `0 10px 15px -3px rgba(0, 0, 0, 0.08), 0 4px 6px -4px rgba(0, 0, 0, 0.04)`.
- **Focus & Selection:** Active elements use a sharp 2px outline of the primary brand color (`#0F6E7C`) with an offset of 2px for clear accessibility demarcation.

## Shapes

The design system standardizes on a balanced, professional radius system to deliver modern software ergonomics while retaining a structured, institutional form factor.

### Corner Radius System
- **Core Cards & Metric Panels (`rounded-lg`):** Fixed at `8px` (`0.5rem`). This defines the signature profile for dashboard widgets, data visualization containers, and telemetry tables.
- **Input Fields & Buttons (`rounded-md`):** Fixed at `6px` (`0.375rem`) for crisp actionable targets.
- **Badges & Status Chips (`rounded-full`):** Standard pill radius (`9999px`) used exclusively for operational health states, categorization tags, and privacy enforcement indicators.

## Components

### Buttons
- **Primary:** Background `#0F6E7C`, text `#FFFFFF`, border none, 8px padding vertical by 16px horizontal (`space-sm` x `space-md`). Focused state triggers a `#0F6E7C` 2px ring offset by 2px white.
- **Secondary / Outline:** Background `#FFFFFF`, text `#0F6E7C`, border 1px solid `#CBD5E1`. Hover states invoke `#F8FAFC`.
- **Destructive:** Background `#DC2626`, text `#FFFFFF`. Used for decommissioning clusters or overriding privacy locks.

### Badges & Status Indicators
- **Standard Structure:** 20px height, uppercase `label-sm` font, inline icon (8px circular dot or semantic SVG symbol), and visible label text.
- **Excellent:** Background `#F0FDF4`, border 1px solid `#BBF7D0`, text `#15803D`.
- **Good:** Background `#EFF6FF`, border 1px solid `#BFDBFE`, text `#1D4ED8`.
- **Fair:** Background `#FFFBEB`, border 1px solid `#FDE68A`, text `#B45309`.
- **Poor:** Background `#FEF2F2`, border 1px solid `#FECACA`, text `#991B1B`.

### Data Cards
- Pure `#FFFFFF` background, exactly 8px border-radius, 1px solid `#E2E8F0` border.
- Header contains component title (`headline-sm`), an optional timestamp, and a right-aligned slot for status chips or telemetry time selectors.
- Cards host internal chart areas with zero bleed, maintaining minimum `16px` padding around SVG canvases.

### Form Inputs & Telemetry Filters
- Field heights locked to 36px (compact) or 40px (default). Background `#FFFFFF`, border 1px solid `#CBD5E1`, text `#0F172A`.
- Placeholder text in `#64748B`. Focused state transitions border to `#0F6E7C` with a 1px matching box shadow.

### Checkboxes & Radio Controls
- Square 16px boxes with 4px border radius for checkboxes; circular 16px rings for radios.
- Unchecked: `#FFFFFF` fill with 1.5px `#94A3B8` border.
- Checked: `#0F6E7C` fill with white checkmark or inner dot.

### Specialized Telemetry & Privacy Elements
- **Redaction Chips:** Used when displaying sanitised customer metrics; styled with `#F1F5F9` background, `#475569` text, and a locked padlock icon.
- **Metric Micro-Card:** Compact, stat-first card displaying value (`display-lg`), trend indicator arrow, and secondary text explaining standard deviation or privacy sample size.