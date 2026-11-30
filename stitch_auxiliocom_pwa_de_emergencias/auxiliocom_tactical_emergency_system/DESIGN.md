---
name: AuxilioCom Tactical Emergency System
colors:
  surface: '#0f131c'
  surface-dim: '#0f131c'
  surface-bright: '#353942'
  surface-container-lowest: '#0a0e16'
  surface-container-low: '#181c24'
  surface-container: '#1c2028'
  surface-container-high: '#262a33'
  surface-container-highest: '#31353e'
  on-surface: '#dfe2ee'
  on-surface-variant: '#e4beba'
  inverse-surface: '#dfe2ee'
  inverse-on-surface: '#2c3039'
  outline: '#ab8986'
  outline-variant: '#5b403e'
  surface-tint: '#ffb3ad'
  primary: '#ffb3ad'
  on-primary: '#68000a'
  primary-container: '#ff5451'
  on-primary-container: '#5c0008'
  inverse-primary: '#b91a24'
  secondary: '#89ceff'
  on-secondary: '#00344d'
  secondary-container: '#00a2e6'
  on-secondary-container: '#00344e'
  tertiary: '#4edea3'
  on-tertiary: '#003824'
  tertiary-container: '#00a572'
  on-tertiary-container: '#00311f'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#ffdad7'
  primary-fixed-dim: '#ffb3ad'
  on-primary-fixed: '#410004'
  on-primary-fixed-variant: '#930013'
  secondary-fixed: '#c9e6ff'
  secondary-fixed-dim: '#89ceff'
  on-secondary-fixed: '#001e2f'
  on-secondary-fixed-variant: '#004c6e'
  tertiary-fixed: '#6ffbbe'
  tertiary-fixed-dim: '#4edea3'
  on-tertiary-fixed: '#002113'
  on-tertiary-fixed-variant: '#005236'
  background: '#0f131c'
  on-background: '#dfe2ee'
  surface-variant: '#31353e'
typography:
  headline-xl:
    fontFamily: Plus Jakarta Sans
    fontSize: 36px
    fontWeight: '800'
    lineHeight: 44px
    letterSpacing: -0.02em
  headline-xl-mobile:
    fontFamily: Plus Jakarta Sans
    fontSize: 28px
    fontWeight: '800'
    lineHeight: 34px
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: Plus Jakarta Sans
    fontSize: 28px
    fontWeight: '700'
    lineHeight: 36px
    letterSpacing: -0.01em
  headline-lg-mobile:
    fontFamily: Plus Jakarta Sans
    fontSize: 22px
    fontWeight: '700'
    lineHeight: 28px
    letterSpacing: -0.01em
  headline-md:
    fontFamily: Plus Jakarta Sans
    fontSize: 20px
    fontWeight: '700'
    lineHeight: 26px
    letterSpacing: '0'
  headline-sm:
    fontFamily: Plus Jakarta Sans
    fontSize: 16px
    fontWeight: '600'
    lineHeight: 22px
    letterSpacing: '0'
  body-lg:
    fontFamily: Inter
    fontSize: 18px
    fontWeight: '500'
    lineHeight: 28px
    letterSpacing: -0.01em
  body-md:
    fontFamily: Inter
    fontSize: 15px
    fontWeight: '400'
    lineHeight: 22px
    letterSpacing: '0'
  body-sm:
    fontFamily: Inter
    fontSize: 13px
    fontWeight: '400'
    lineHeight: 18px
    letterSpacing: 0.01em
  label-lg:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '600'
    lineHeight: 18px
    letterSpacing: 0.02em
  label-md:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '600'
    lineHeight: 16px
    letterSpacing: 0.04em
  label-sm:
    fontFamily: Inter
    fontSize: 10px
    fontWeight: '700'
    lineHeight: 12px
    letterSpacing: 0.06em
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  gutter: 1rem
  gutter-sm: 0.75rem
  gutter-lg: 1.5rem
  margin: 1rem
  margin-sm: 0.75rem
  margin-lg: 2rem
  space-xs: 0.25rem
  space-sm: 0.5rem
  space-md: 1rem
  space-lg: 1.5rem
  space-xl: 2.5rem
---

## Brand & Style

This design system is engineered for life-critical, community-driven emergency response and offline-first first aid dispatch. In crisis contexts—such as blackouts, direct high-glare sunlight, or night rescues—users experience acute physiological stress, tunnel vision, and degraded motor coordination. The UI operates under a "Zero Latency, High-Readability Tactile" doctrine. 

The aesthetic marries utilitarian mission-control brutalism with high-performance OLED ergonomics. It relies on deep, near-true black bases to minimize power consumption on OLED screens during extended grid outages, overlaid with tactical, non-negotiable chromatic alerts. Elements communicate immediate structural clarity: no decorative fuzziness, no extraneous animations, and no ambiguous icons. The tone is disciplined, dependable, rapid, and authoritative. Every micro-interaction provides instant, tactile confirmation so that responders and victims never doubt whether an action was registered.

## Colors

The palette is tuned specifically for sub-optimal perceptual environments, meeting WCAG AAA contrast standards against deep dark backdrops.

- **Background & Canvas:**
  - `canvas-root`: `#0B0F17` (Deep carbon base for absolute battery preservation on OLED devices).
  - `surface-elevated`: `#131B2E` (Deep navy-slate for cards, action sheets, and modal bottom containers).
  - `surface-subtle`: `#1E293B` (Tactile surface for input fields and nested container blocks).
  - `border-structural`: `#334155` (Slate-700 equivalent; provides definitive edge definition without high visual noise).
  - `border-muted`: `#1E293B` (Slate-800 equivalent; structural separators).

- **Signaling & Alerts:**
  - **Emergency Red (Primary):** `#EF4444` (Default panic trigger), `#DC2626` (Active press / high-intensity broadcast). Used exclusively for critical calls to action, sos beacons, and severe hemorrhage/cardiac protocols.
  - **Tactical Sky (Secondary):** `#0EA5E9` (Assistance, civic coordination, map vectors, and routing).
  - **Emerald Secure (Tertiary / Status):** `#10B981` (Offline database synchronization status, confirmed heart rate/breathing, secure shelter).
  - **Amber Caution:** `#F59E0B` (Hazards, moderate triage, pending mesh-network connectivity).

- **Text & Content Contrast:**
  - `text-high-contrast`: `#F8FAFC` (Pure legibility for metrics, vitals, step-by-step instructions).
  - `text-secondary`: `#94A3B8` (System metadata, geocoordinates, secondary timestamps).
  - `text-disabled`: `#475569` (Unavailable modules in dead zones).

## Typography

The pairing of **Plus Jakarta Sans** for structural headers and **Inter** for operational copy delivers instant scanning under duress. 

- **Display & Headings (Plus Jakarta Sans):** Employs tight letter tracking and robust geometric builds to anchor emergency protocols (e.g., "RCP EN PROCESO", "TORNIQUETE APLICADO"). Headers must never wrap awkwardly or collapse under narrow screen widths.
- **Body & Data Displays (Inter):** Uses neutral grotesque metrics with generous x-heights and open apertures to prevent misreading dosage numbers, triage timings, or GPS coordinates in shaky hands or moving vehicles.
- **Micro-labels and Status Tags:** Set in uppercase with expanded letter-spacing (`0.04em` - `0.06em`) to ensure legibility when rendered as physical badges or high-contrast tags.

## Layout & Spacing

AuxilioCom uses a deterministic fluid grid configured for high-reach mobile usage, single-handed thumbs, and immediate physical access.

- **Grid Systems & Viewports:**
  - **Compact (Mobile < 640px):** Single column fluid canvas, 4-column internal component sub-grid. Lateral screen margins fixed at `1rem` (`16px`) to maximize surface density while avoiding accidental screen-edge activation.
  - **Medium (Tablet 640px - 1024px):** 8-column layout with `1.5rem` gutters. Splits layout into an active checklist panel (left) and offline reference/map schematic (right).
  - **Expanded (Desktop / Incident Command Console > 1024px):** 12-column system, max-width bounded at `1280px` to maintain focused focal planes during situational tracking.

- **Hit Target & Spacing Ergonomics:**
  - All critical interactive triggers (Panic, SOS, Call 911, Confirm Pulse) must observe a minimum target area of `56px × 56px` regardless of padding variables.
  - Secondary touch controls maintain a strict minimum bounding box of `44px × 44px` with a minimum spatial clearance of `space-sm` (`8px`) between contiguous interactive boundaries.

## Elevation & Depth

To maximize battery life and render performance in low-spec devices without hardware GPU acceleration, this system rejects complex Gaussian drop shadows in favor of **structural tonal layering** combined with **luminous high-contrast keylines**.

- **Level 0 (Base Layer):** Hex `#0B0F17`. The root viewport background.
- **Level 1 (Card & Section Containers):** Hex `#131B2E` with a crisp `1px solid #1E293B` or `#334155` border. This distinguishes functional blocks from the void base.
- **Level 2 (Interactive Floating Triggers & Sticky Footers):** Hex `#1E293B` raised with an acute `1px` top-edge highlight (`rgba(255, 255, 255, 0.08)`) and an inset boundary.
- **Level 3 (Emergency Alert / Active Modal State):** High-priority overlays discard diffused drop shadows. Instead, they incorporate an external 2px high-visibility stroke in the alert's semantic color (`#EF4444` for Panic, `#F59E0B` for Hazard) to create an indisputable visual fence.

## Shapes

The interface balances modern ergonomics with technical precision. Standard surfaces and touch targets use **0.5rem (8px)** corner rounding, ensuring elements look purpose-built and modern without feeling whimsical or loose.

- **Base Components (Inputs, Cards, Secondary Buttons):** `0.5rem` (`rounded-md`).
- **Surface Overlays & Large Modals:** `1rem` (`rounded-lg`).
- **Status Pills, Offline Indicators, and Badges:** Full pill-shaped geometry (`9999px`) to immediately distinguish informational status markers from rectangular interactive cards.
- **Panic Action Triggers:** Large rounded square or full circular token (`rounded-full`) optimized to prevent tactile slip during panic input.

## Components

### Panic Button (Primary Life Safety Trigger)
- **Visuals:** Heavy `#EF4444` solid fill with `#FFFFFF` text. Centered icon accompanied by clear uppercase typography ("SOS - PRESIONAR 3s"). 
- **States:** Idle presents a subtle glowing perimeter line (`2px solid #EF4444`). Active hold triggers an immediate `#DC2626` fill, a radial circular fill timer, and instant device vibration feedback (`navigator.vibrate([100, 50, 100])`).
- **Geometry:** Minimum `64px` height on full-width mobile triggers, or minimum `120px × 120px` floating circle.

### Buttons (Tactical & Secondary)
- **Secondary (Rescue Action):** Outlined or semi-filled `#0EA5E9` against `#131B2E` container; `1px solid #0EA5E9`; high-contrast white text.
- **Tertiary / Utility:** Background `#1E293B`, border `#334155`, text `#F8FAFC`. Active state snaps instantly to `#334155` with no sluggish transitions (`transition-duration: 75ms`).

### Offline State Badges & Indicators
- **Offline Safe (Pill):** Solid `#10B981` background at 15% opacity with an opaque `1px solid #10B981` boundary, `#10B981` text, accompanied by an explicit connected/cached checkmark icon. Never rely solely on color; accompany with text: "MODO OFFLINE ACTIVO".
- **Mesh / Sync Warning:** Solid `#F59E0B` at 15% opacity, `#F59E0B` border, text: "SINCRONIZACIÓN PENDIENTE".

### Triage & First Aid Cards
- **Structure:** Background `#131B2E`, border `#334155`, internal padding `space-md` (`16px`).
- **Card Header:** High-contrast step numbering badge (`01`, `02`, `03`) with accent line on the left border (4px solid `#EF4444` or `#0EA5E9`).
- **Interactive Checklists:** Dense rows with large checkbox elements (`24px × 24px`) aligned at the right hand for thumb reachability, providing audible/haptic confirmation upon toggle.

### Form Inputs & Emergency Notes
- **Input Fields:** Background `#0B0F17`, border `1px solid #334155`, active/focused border `2px solid #0EA5E9`.
- **Text:** Font size minimum `16px` to prevent iOS auto-zoom, high contrast white `#F8FAFC`, placeholder text `#64748B`.

### Vital Metrics & Telemetry Display
- Dedicated modular readouts with numerical indicators set in monospaced or tabular numbers (`font-variant-numeric: tabular-nums; font-family: Inter; font-weight: 700; font-size: 24px`).
- Labeled above with `label-sm` in all caps (`text-secondary`), providing immediate recognition for pulse, blood loss level, or distance in meters.