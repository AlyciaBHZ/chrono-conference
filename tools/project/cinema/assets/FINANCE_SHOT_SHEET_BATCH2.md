# Finance Cinema Asset Library — Batch 2 (v2.0 Voiced + Bilingual Subtitles)

> **Purpose**: Three additional widescreen Finance clips (`1920×818 @ 30fps`) with `chrono-conference`-matched English voiceover (`shared ONNX narration pipeline (af_heart)`, `1.00x` native speed), official Keynote `score.mp3` sidechain-ducked bed (`-14.2 LUFS` target, `48 kHz` stereo AAC `192k`), and high-contrast bottom bilingual subtitles (`zh` + `en`), covering December 2026 Finance milestones (`26 / 28` coverage).
> **Privacy & Honesty Guarantee**: 100% synthetic demo entities (`Harbor Bakery`, `Harbor Mill & Grain`, `Example Cloud`). Zero real company invoices, names, emails, sheet IDs, tokens, or third-party model names.

---

## Technical Master Spec (All 3 Clips Verified)

| Parameter | Verified Value |
|---|---|
| Resolution | `1920 × 818` (`SAR 1:1`, `DAR 960:409`) |
| Frame Rate / Timescale | `30/1 fps`, timescale `48000` |
| Codec / Pixel Format | `H.264 (High)`, `yuv420p`, `+faststart` |
| Color Space | `BT.709` (`bt709/bt709/bt709/tv`, container + H.264 bitstream VUI) |
| Audio | `AAC 192 kbps`, `48 kHz` stereo (`shared ONNX narration pipeline (af_heart)` + `score.mp3` sidechain ducking, `-14.38` to `-14.47 LUFS`, true peak `<= -1.84 dBTP`) |
| Subtitles | Burned-in bottom high-contrast cinema band (`y = 696–818`, `zh` `38px` at `y = 730` + `en` `27px` at `y = 784`) |

---

## Shot Manifest (Batch 2 · Voiced)

| # | Filename | Duration | Size | Loudness / Peak | SHA-256 | Editorial Role & Verified Fact Basis (`nyxbot-finance@39eed08`) |
|---|---|---:|---:|---|---|---|
| 6 | `fin06_one_message_onboarding.mp4` | `13.00s` | `1,744,672 B` (`1.66 MB`) | `-14.39 LUFS` / `-1.91 dBTP` | `9c5abe81b60356f4db09b329730242c475980b895bdcdf7cb582ef1dc550fa95` | **One-Message Onboarding**: Single prompt (*Set up finance for Harbor Bakery.*) → `09:12 On duty` → `11:17 First entry live`. *(Caveat: 2026-12-03 clean-account test ran onboarding `0.22` in full-access mode; default confirmation mode timing not yet measured.)* |
| 7 | `fin07_vendor_invoice_approval.mp4` | `13.50s` | `2,044,054 B` (`1.95 MB`) | `-14.47 LUFS` / `-1.87 dBTP` | `6f7786a4434dab8830b9523756fe0e176cb2a9963e0dc3ea29e3d88d94bc5ab1` | **Vendor Invoice to Payment Approval (#26/28, 2026-12-09)**: Optical scan of `INV-8841`, ignoring prompt-injected footnote → payment approval `#AP-2026-0419` with verified read-back (`~3 min · 3 messages`). *(Verified on demo specialist with synthetic invoice & demo approval definition; company real vendor invoices remain on legacy flow.)* |
| 8 | `fin08_cloud_bill_variance.mp4` | `13.50s` | `2,940,798 B` (`2.80 MB`) | `-14.38 LUFS` / `-1.84 dBTP` | `dd053d1d0bb61ebe7b05fa5a0e7b8da5e27af229dc1a26afdbb24ef8ec21bb18` | **Month-End Cloud Bill Variance Audit (#25/28, 2026-12-03)**: Spike counter (`+$3,560.40 / +19.3%`) → reconciled 3-row decomposition (`Tax & FX`, `Billing cycle shift`, `Real usage growth`) + pinpoint pill (`GPU Inference Cluster · Started Nov 19`). *(100% synthetic `Example Cloud` demo figures.)* |
