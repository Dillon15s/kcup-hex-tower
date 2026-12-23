# Hexagonal K-Cup Pod Tower (Bambu Lab P1S)

A clean, minimalist, **6-sided hexagonal Keurig K-Cup tower** designed for **single-piece, support-free, 0%-infill** 3D printing on a **Bambu Lab P1S** (`256 × 256 × 256 mm`). No decorative inlays and zero hardware required.

> **Interactive 3D Viewer:** Open [`index.html`](index.html) locally in any modern browser (or enable GitHub Pages) to orbit 360°, zoom, inspect the **Half-Section (45° Roof)** cutaway, close-up **Smooth Edges**, animate dropping a K-Cup, switch filament colors, and toggle `mm` / `in`. Includes both WebGL and a built-in software 3D fallback.

## Preview Renders

| 3/4 Hero View (24 K-Cups) | Half-Section Cutaway (0% Infill, 45° Roof) |
| :---: | :---: |
| ![3/4 Hero View](docs/images/hero.png) | ![Half-Section Cutaway](docs/images/section.png) |

| Smooth Edges Close-Up | Internal Z-Slice Cross-Section |
| :---: | :---: |
| ![Smooth Edges Close-Up](docs/images/smooth-edges.png) | ![Internal Z-Slice](docs/images/zslice.png) |

| Top Hex View | Hollow Core View |
| :---: | :---: |
| ![Top Hex View](docs/images/top-hex.png) | ![Hollow Core View](docs/images/hollow-core.png) |

## Specifications

| Spec | Value (mm) | Value (in) | Notes |
| --- | ---: | ---: | --- |
| **Pod compatibility** | Ø51.5 rim × 44.5 depth | Ø2.03 × 1.75 in | Standard Keurig K-Cup (foil, compostable, reusable) |
| **Capacity** | 6 sides × 4 = **24 K-Cups** | — | Max single-piece stack for P1S (`5/side` = 275 mm, exceeds `256 mm` Z) |
| **Total height** | **222.8 mm** | **8.77 in** | 33 mm Z headroom on Bambu Lab P1S |
| **Base diameter** | **152.0 mm** | **5.98 in** | Fixed beveled pedestal (`10.0 mm` tall, zero hardware) |
| **Loaded diameter** | **198.5 mm** | **7.81 in** | Full footprint with all 24 K-Cups installed |
| **Hex flat face width** | **62.5 mm** | **2.46 in** | `108.3 mm` flat-to-flat core |
| **Outer rail-tip diameter** | **135.0 mm** | **5.31 in** | Measured across outer rail corners |
| **Rail channel width** | **53.0 mm** | **2.09 in** | `0.75 mm` clearance per side on Ø51.5 mm rim |
| **Front lip opening** | **46.2 mm** | **1.82 in** | Clears ~45 mm body; `2.65 mm` rim capture/side |
| **Slot groove depth** | **3.5 mm** | **0.14 in** | Smooth top-down sliding without binding |
| **Core wall / floor / top cap** | **3.0 / 3.2 / 3.0 mm** | — | Hollow chamber removes ~1.6 L (66%) of interior volume |
| **Internal roof taper** | **45° → 14 mm flat apex** | — | Self-supporting closed top (`Z = 175.7 → 219.8 mm`) |

## Smooth Edges & Ergonomics
- **All 12 vertical outer rail corners:** continuous `R2.2 mm` rounded fillets (`R0.8 mm` soft inner retaining lip edges)
- **Pedestal base:** `1.5 mm` bottom chamfer (reduces elephant's foot) + `R5.0 mm` rounded upper shoulder
- **Closed flat top:** `2.0 mm` chamfer around the 6-sided top perimeter
- **Top rail entry:** `8.0 mm` tapered inner flare for snag-free top loading

## Recommended Bambu Studio Settings (P1S)
- **Orientation:** Upright on circular pedestal base
- **Supports:** None
- **Infill:** `0%` (center cavity is completely hollow with a 45° self-supporting tapered ceiling)
- **Wall loops:** `6` (with `0.4 mm` nozzle / `0.42 mm` line width ≈ `2.5–3.0 mm` solid shell)
- **Layer height:** `0.20 mm` (use `0.16 mm` if you want extra-smooth fillets)
- **Estimated filament (PLA):** ~`415–465 g`

## Files & Download
- **[`kcup-hex-tower-24pod-p1s.3mf`](kcup-hex-tower-24pod-p1s.3mf)** — Watertight, millimeter-unit `.3mf` ready for Bambu Studio / OrcaSlicer on a Bambu Lab P1S (`152.0 × 152.0 × 222.8 mm`, `5,452` triangles, `1` body, `Euler = 4` sealed hollow cavity, `52.9 KB`)
- **[`generate_3mf.py`](generate_3mf.py)** — Parametric Python (`manifold3d` + `trimesh`) generator script so you can tweak clearances, wall thickness, or pod count and rebuild the `.3mf` anytime
- **[`index.html`](index.html)** — Standalone interactive 3D viewer

### Verified Export Checks
- `Manifold status`: `No error`
- `Watertight`: `True` · `Winding consistent`: `True`
- `Bounds Z`: `0.000 – 222.800 mm` (flat foot contact Ø`149.0 mm`, `1.5 mm` bevel up to Ø`152.0 mm`)
- `45° inner ceiling`: `Z = 175.67 – 219.80 mm`, closing to `14.0 mm` flat inner apex bridge beneath `3.0 mm` solid closed top
- `Top lead-in flare`: smooth continuous loft opening from `46.2 mm` at `Z = 214.8 mm` to `50.8 mm` at `Z = 222.8 mm`

