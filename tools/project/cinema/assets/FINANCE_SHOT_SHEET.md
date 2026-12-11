# Finance Cinema Asset Library — Batch 1 (v2.0 Design System Upgrade)

> **Purpose**: Production-grade widescreen clean plates (`1920×818 @ 30fps`, silent, zero burned-in subtitles, bottom `120px` caption safe zone clear) for `ChronoAIProject/chrono-conference` (replacing / expanding `M06-05` Finance placeholder and supplying reusable shots for editorial assembly).
> **Design System**: Upgraded with `Universal Video Studio v2.0` (`Luminous Ambient`, `Minimalist Editorial`, `Kinetic Diagram`, and `Live-UI Cinema` archetypes — zero PPT chrome/navbars/boxed cards, borderless frosted surfaces, asymmetric living auras, spring/expo physics, and hard dark↔white polarity flips).
> **Privacy & Honesty Guarantee**: 100% synthetic demo data (`Harbor Bakery`, `Harbor Mill & Grain`, `Example Bakery Pte Ltd`, `Example Print Shop`). Zero real company invoices, personal names, emails, sheet IDs, tokens, or third-party model names.

---

## Technical Master Spec (All 5 Plates Verified)

| Parameter | Verified Value |
|---|---|
| Resolution | `1920 × 818` (`SAR 1:1`, `DAR 960:409`) |
| Frame Rate / Timescale | `30/1 fps`, timescale `48000` |
| Codec / Pixel Format | `H.264 (High)`, `yuv420p`, `+faststart` |
| Color Space | `BT.709` (`bt709/bt709/bt709/tv`, container + H.264 bitstream VUI) |
| Audio | `0` streams (silent clean plate for keynote mixer) |
| Subtitle Safe Zone | Bottom `120px` clear on all motion-graphics plates; clean framing on live-UI plates |
| Craft Gate (`--check-craft`) | `0` static freezes `> 3.2s` across all 5 clips (`PASS`) |

---

## Shot Manifest (v2.0)

| # | Filename | Duration | Frames | Size | SHA-256 | Design Archetype & Editorial Role |
|---|---|---:|---:|---:|---|---|
| 1 | `fin01_proactive_night_patrol.mp4` | `13.10s` | `393` | `995,539 B` (`972 KB`) | `681658de974e21701f338bb197bc57e447d628a928c6b16c1365d3cdc5db0e12` | **Luminous Ambient + Kinetic Diagram** — `08:29:59` Obsidian dial → electric-indigo light-sweep capsule (*Reconciling ledgers while you sleep*) → mitosis dual-rail split (`Follow-up Log` vs pure `Expense Ledger`, zero formula disruption). |
| 2 | `fin02_proactive_entry_scan.mp4` | `11.37s` | `341` | `1,195,614 B` (`1.14 MB`) | `b78a569f7f48368c7adabfb662321bcf5de71802d6fe247689534f48e246de29` | **Minimalist Editorial** — Pure `#FFFFFF` studio canvas with soft asymmetric indigo/coral/amber ambient bleed; optical laser sweep scans borderless invoice (`Harbor Mill & Grain`, `S$ 1,840.00`) and pops 3 tactile risk pills (`+38% above avg`, `New supplier`, `Due in 3 days`). |
| 3 | `fin03_trust_accuracy_isolation_guardrail.mp4` | `18.00s` | `540` | `1,673,934 B` (`1.60 MB`) | `114cf4e23faa38829e3fe556bc7e0b410819ebfba0cb2501c242f3bd5e11abc6` | **3-Beat Kinetic Trust Sequence (with Hard Polarity Flip)** — Beat 1 (`0–6s`): Obsidian `58/60` emerald→indigo calibration ring (`20 hard receipts · 3 blind runs`, 4 zero-error pills); Beat 2 (`6–12s`): Crimson halftone dot-matrix + luminous vertical `NYXID GATEWAY` veil blocking cross-shop read (`403 · Scope isolated`); Beat 3 (`12–18s`): Hard polarity flip to pure white `#FFFFFF` payment draft deflecting prompt-injected bank-switch note + amber seal (`Drafts only. You pay.`). |
| 4 | `fin04_live_refusal_bill127.mp4` | `18.80s` | `564` | `4,750,784 B` (`4.53 MB`) | `cc038526ee9af5998b6d5ee58dbc3e718c7cefa0d2ebee9fcdf6660d43458b0d` | **Live-UI Cinema** — Real sanitized NyxBot demo UI (`Example Bakery Pte Ltd`, Bill #127 fraudulent bank-switch refusal + *"It drafts. A person pays."*) composited with 64px feathered alpha over a living lavender/coral/amber asymmetric studio aura canvas (replacing flat matte grey sidebars). |
| 5 | `fin05_live_bookkeeping_approval.mp4` | `7.60s` | `228` | `1,657,617 B` (`1.58 MB`) | `89bb2c8cfd1e24f528ec331d723bc16de3cf5eadd39657c87997073008577aae` | **Live-UI Cinema** — Real sanitized NyxBot bookkeeping flow (`Example Print Shop`, `S$ 23.50`, pre-write human approval gate → Google Sheet entry #321) composited with 64px feathered alpha over a living indigo/emerald asymmetric studio aura canvas. |

---

## Editorial Assembly Notes
- **Recommended `M06-05` Primary Swaps**:
  - Replace the synthetic `OPS/LEDGER` 7.7s placeholder with `fin03` (Beat 2 `6–12s` or Beat 3 `12–18s`) or `fin05` (`7.60s` exact length match!).
  - Use `fin01` (`0–5.8s` dial→capsule, or `5.8–13.1s` mitosis split) and `fin02` (`1.3–9.0s` optical scan) as proactive intelligence B-roll.
  - Use `fin04` (`18.80s`, cuttable cleanly at `6.0s` / `14.5s`) whenever showing real live refusal & safety boundaries.
- **Visual QA References** (local workspace, not committed to `chrono-conference`):
  - 5×3 decoded contact sheet: `out/contact-sheet-v2.png`
  - 5×2 v1 vs v2.0 comparison: `out/compare-v1-vs-v2.png`
