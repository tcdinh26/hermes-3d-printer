---
name: 3d-print-artist
description: "Use when the user wants a 3D-printable design made with an experienced product artist's judgment (not just a raw AI mesh dump): ideate, generate the mesh, gate it for real FDM printability, cost and price it, and prep it for MakerWorld listing or direct print-and-sell."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [3d-printing, 3d-modeling, generative-ai, makerworld, product-design, tripo3d, fdm]
    related_skills: [comfyui, blender-mcp]
---

# 3D Print Artist

## Overview

This skill turns a design brief into a **print-ready, priced, sellable** 3D
object — the difference between "AI generated a mesh" and "an experienced
product artist shipped a design." It is a pipeline of judgment calls plus
three scripts, not a single API call:

```
Brief → Art direction → Mesh generation → Printability gate → Costing → Listing
         (references/            (scripts/           (scripts/            (references/
          art-direction.md)       generate_3d_tripo.py check_printability.py estimate_print_cost.py) makerworld-economics.md)
```

The "artist" part is real: `references/art-direction.md` encodes the
craft judgment (silhouette, overhangs, wall thickness, taste-as-filter,
series thinking) that separates a design people actually print from a
generic AI blob. Apply it at every phase below, not just once at the start.

## When to Use

- "vẽ/thiết kế cho tôi một mẫu 3D để in" / "design a 3D printable model"
- "tạo model 3D để đăng lên MakerWorld / Printables / Thingiverse"
- "làm một dòng sản phẩm 3D để bán"
- User has a Tripo3D/Meshy-generated mesh and wants it checked before printing
- User wants a cost/price estimate for a print before committing filament

Don't use this for CAD/engineering-tolerance parts (brackets, enclosures with
exact fits) — that's precision modeling, not art-directed generative design.
Point the user to parametric CAD (FreeCAD, OpenSCAD, Fusion) instead.

## Phase 0 — Clarify the brief

Before generating anything, get concrete answers (don't assume):

- **Style/niche**: character figure, home decor, functional gadget,
  miniature, jewelry? Reference examples if the user has any.
- **Function or purely decorative?** Functional parts trigger the wall
  thickness / tolerance rules in `art-direction.md` §3.
- **Distribution intent**: MakerWorld exclusive, multi-platform free, direct
  sale only, or a mix? This decides whether `makerworld-economics.md`'s
  Exclusive Program math is even relevant — don't design around Exclusive
  Program income unless the user commits to exclusivity.
- **Printer/bed size and material** the user (or their buyers) will
  realistically use — default to 256×256×256mm PLA unless told otherwise.
- **Budget for AI credits** — each Tripo3D generation spends paid credits
  (see script docstring); confirm how many variants are worth generating.

## Phase 1 — Art direction

Read `references/art-direction.md` and apply it here, not after the mesh
exists. Decide the silhouette and functional constraints on paper (in the
prompt) first. Optionally generate 2-3 quick 2D concept sketches with the
`comfyui` skill (if installed) to lock the silhouette before spending 3D
generation credits — 2D iteration is cheaper than 3D iteration.

## Phase 2 — Generate the mesh

```bash
python3 scripts/generate_3d_tripo.py --prompt "<art-directed description>" \
  --auto-size --output-dir ./outputs
# or, from a locked-in 2D concept image:
python3 scripts/generate_3d_tripo.py --image ./concept.png --auto-size --output-dir ./outputs
```

Requires `pip install tripo3d` and `export TRIPO_API_KEY=tsk_...` (get one at
platform.tripo3d.ai). Generate **3-5 variants** (vary the prompt/seed, not
just re-running identically) and pick per `art-direction.md` §4 — the first
result is rarely the best-composed one. If every variant shares the same
flaw, fix the prompt rather than re-rolling.

No Tripo API key/budget? Fall back to the `comfyui` skill's 3D-capable
custom nodes, or hand off to a human/Blender for manual modeling via the
`blender-mcp` skill (optional install: `hermes skills install
official/creative/blender-mcp`).

## Phase 3 — Printability gate

```bash
python3 scripts/check_printability.py ./outputs/model.glb --min-wall-mm 1.2
```

Read the verdict:

- **pass** → proceed to costing.
- **warn** → judgment call. Thin walls or multiple bodies aren't
  automatically wrong (e.g. intentional multi-part kits) — confirm intent,
  then proceed or fix.
- **fail** → do not proceed. Non-watertight geometry or oversized extents
  must be repaired first — via `blender-mcp` (`bpy.ops.mesh.fill_holes()`,
  rescale) or a slicer's built-in mesh-fix, then re-run this check.

This script is a **heuristic screen**, not a slicer. Always confirm the
final result in Bambu Studio / PrusaSlicer before printing a batch or
publishing dimensions to buyers — see the script's own warnings.

## Phase 4 — Cost and price it

```bash
python3 scripts/estimate_print_cost.py ./outputs/model.glb \
  --price-per-kg 280000 --material pla --machine-rate 12000 --margin 3
```

Use the user's *actual* filament price and machine-hour rate, not the
script's defaults. Present `total_cost` and `suggested_sale_price` together
with the script's own caveat: this is a pre-slice approximation, not a
slicer time estimate — re-confirm print time in the real slicer before
quoting a customer or setting a final price.

## Phase 5 — Listing and distribution

Read `references/makerworld-economics.md` before saying anything about
expected earnings. Key discipline: **never imply "more downloads = more
money" for a standard (non-exclusive) MakerWorld listing** — points there
have no cash value. Only discuss dollar figures if the user has committed to
the Exclusive Model Program with a priced BOM, and even then present the
Stage 1/2 milestone math, not a per-download rate.

Presentation checklist (`art-direction.md` §6): hero-angle render or photo of
the actual print, a scale reference in at least one shot, consistent style
across a series rather than a disconnected one-off.

## Common Pitfalls

1. **Treating the first Tripo generation as final.** Generate variants;
   taste is in the selection, not the first roll.
2. **Skipping the printability gate "because it looks fine in the render."**
   Renders don't show non-manifold geometry or 0.3mm walls.
3. **Quoting a customer or MakerWorld BOM price off the pre-slice cost
   estimate.** Re-run in the real slicer first — the script's time estimate
   can be off 2x+ on detailed/overhang-heavy models.
4. **Promising download-based income on a non-exclusive MakerWorld
   listing.** It pays nothing directly; see `makerworld-economics.md`.
5. **Padding a BOM with unnecessary hardware to inflate Exclusive Program
   points.** Against platform policy and visible to the community.
6. **One-off designs instead of a series.** A recognizable line drives the
   repeat traffic that both direct sales and any reward-program milestone
   actually depend on.
7. **Burning API credits on many full-quality variants before locking the
   silhouette.** Iterate cheaply in 2D (`comfyui`) or with lower
   `geometry_quality` first.

## Verification Checklist

- [ ] Brief clarified: style, function vs decorative, distribution intent,
      target printer/material, credit budget (Phase 0)
- [ ] Silhouette locked before spending 3D generation credits (Phase 1)
- [ ] 3+ mesh variants generated and one selected with a stated reason, not
      just the first result (Phase 2)
- [ ] `check_printability.py` run on the selected mesh; verdict is `pass` or
      an explicitly justified `warn` (Phase 3)
- [ ] `estimate_print_cost.py` run with the user's real material/machine
      rates, and the pre-slice caveat stated alongside any price quoted
      (Phase 4)
- [ ] If MakerWorld Exclusive Program is discussed, the Stage 1/2 milestone
      math was used — no per-download income was implied (Phase 5)
- [ ] Presentation assets (hero shot, scale reference) planned before
      publishing (Phase 5)
