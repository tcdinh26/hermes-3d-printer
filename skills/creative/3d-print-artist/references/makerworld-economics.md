# MakerWorld Economics — What Actually Pays, Verified

Verified via web research 2026-07-03. MakerWorld's reward rules change over
time — re-verify the current FAQ/points pages before quoting numbers to the
user if this file is more than a few months old.

## The core myth to correct

**Standard MakerWorld points have no cash value.** Downloads and prints on a
regular (non-exclusive) model earn "Points" that are cosmetic/leaderboard
only — they cannot be redeemed for money. Never tell the user "more
downloads = more money" without the two qualifiers below.

## The only two real cash paths

### 1. Exclusive Model Program

Only pays if the model is submitted as **exclusive to MakerWorld** (not
posted anywhere else) AND has a priced BOM (Bill of Materials — hardware
parts like magnets, bearings, screws attached to the listing).

- 1 Exclusive Point = **$0.066 USD**.
- Payout is **milestone-based**, not per-download:
  - Stage 1: `100 x BOM price (USD)` points once `Downloads + 2xPrints`
    reaches **1000**.
  - Stage 2: `300 x BOM price (USD)` points once it reaches **2000**.
- Worked example: BOM priced at $20 → Stage 1 = 2000 pts = **$132** at the
  1000 threshold; Stage 2 = 6000 pts = **$396** more at the 2000 threshold.
  A model with $0 BOM earns $0 regardless of downloads.
- **Reaching 1000 downloads+2x prints is itself the hard part** — most
  models never get there. Treat this as a lottery-shaped upside, not a
  revenue plan to size a business around.

### 2. Maker's Supply commission

Cash commission (3-15%) when a viewer buys a hardware part through the BOM
link on your model page, paid directly, not points-based. Reported top
earners exceed $1,000/month, but that reflects creators with substantial
existing audiences — not a starting point.

## What this means for planning

- Do not promise the user recurring income from raw download counts.
- If they want the Exclusive Program payout, the design needs a genuine BOM
  (a reason to attach priced hardware — magnets, bearings, LED strips) and
  the popularity to clear 1000+ combined downloads/prints — which loops back
  to `art-direction.md` §5 (series thinking / audience building), since a
  single one-off design rarely reaches that bar.
- The reliable, controllable revenue path is **direct print-and-sell**:
  margin = sale price − (filament + machine time + labor + shipping/platform
  fee). See `estimate_print_cost.py` for the cost side of that math.
- MakerWorld listing is still worth doing in parallel as a free distribution
  / portfolio channel even at $0 direct payout — it's marketing, not the
  business model.

## Practical checklist before publishing a model as Exclusive

- [ ] Confirm with the user this design will NOT be posted to Printables/
      Thingiverse/Cults3D — exclusivity is a real commitment, not a checkbox.
- [ ] Attach a real BOM only if the design genuinely needs the hardware —
      don't bolt on unnecessary parts just to inflate the point multiplier;
      MakerWorld's policy and the community will flag padding.
- [ ] Set expectations with the user in dollar terms using the Stage 1/2
      formula above, not vague "you'll earn per download" language.
