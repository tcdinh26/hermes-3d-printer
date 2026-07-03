# Art Direction — Designing Like an Experienced 3D Product Sculptor

An experienced 3D print designer isn't judged on how clever the AI prompt was —
they're judged on whether the object reads well in a 2-inch thumbnail, sits
flat on a bed without supports, and doesn't snap in a customer's hand. Apply
these as a checklist during ideation and after every generation, not as
inspirational prose.

## 1. Silhouette first, detail second

A design lives or dies in silhouette — the shape people recognize before they
see any surface detail. Before refining textures/materials:

- Sketch (mentally or via `comfyui`) 3-4 silhouette variants at thumbnail
  scale. Pick the one that reads instantly with no context.
- Reject designs that only "make sense" from one specific camera angle —
  MakerWorld browsers see a fixed thumbnail, not an interactive viewer, on
  the first impression.

## 2. Design for the process, not just the image

A stunning render is not a stunning print. Every decision below trades
artistic freedom for manufacturability — that trade is the craft:

- **Overhangs > 45° need support or a redesign.** Chamfer, fillet, or
  reorient rather than accepting ugly support scars on a visible surface.
- **Thin fins and sharp spikes lose detail at consumer nozzle sizes**
  (0.4mm). A design that looks intricate at 4K render resolution may print
  as a fused blob. Simplify ornamental detail below ~0.8mm feature size.
- **Flat presentation face.** Give every model at least one face that can
  sit on the bed without supports — this is often the difference between a
  design people can print with default settings and one they abandon after
  a failed first layer.
- **Split large or overhanging forms into logical parts** (a stand + a
  figure, a lid + a body) rather than fighting a single print orientation.
  Parts also print faster and let you offer size variants.

## 3. Functional honesty

If the object has a function (phone stand, cable clip, hinge, box) the
function must survive first-layer tolerances and real PLA strength — a
snap-fit that only works in a CAD simulation is a failed design. Prefer:

- Wall thickness ≥ 3 loops of the target nozzle (1.2mm at 0.4mm nozzle) on
  anything load-bearing — see `check_printability.py --min-wall-mm`.
- Generous fillets at stress points (anywhere two thin walls meet at a sharp
  angle is where FDM parts crack).
- Tolerances: ~0.2-0.3mm clearance for parts that should slide/rotate against
  each other on a consumer printer; tighter tolerances assume a well-tuned
  machine you don't control once it's on someone else's bed.

## 4. Taste is a filter, not a generator

AI mesh generation (Tripo3D, Meshy, Hunyuan3D) proposes geometry; it does not
have taste. The experienced-artist judgment happens in what you *reject* and
*iterate*, not in the first generation:

- Generate 3-5 variants (different seeds/prompts) before committing — the
  first result is rarely the best-composed one.
- Evaluate each against: silhouette clarity, proportion (does anything look
  structurally implausible even for a stylized object?), and whether surface
  detail survives at print scale.
- If every variant shares the same flaw (e.g. a proportion that reads oddly
  at all seeds), the *prompt* is the bug — revise the brief, don't keep
  re-rolling.

## 5. Series thinking, not one-offs

Professionals build a coherent line, not scattered singles — this also
directly serves the MakerWorld economics (see `makerworld-economics.md`):
a recognizable style/character/product line builds a returning audience,
which is what actually drives the download/print volume that any reward
program is gated behind. Before starting a new unrelated design, ask whether
it extends an existing line (same character, same product family, same
aesthetic system) rather than starting a disconnected one-off.

## 6. Presentation is part of the craft

A print-ready mesh with a bad thumbnail underperforms a slightly rougher
mesh with a great one:

- Render/photograph at a 3/4 hero angle with clean lighting — not the raw
  generator preview.
- Show scale (a coin, a hand, or a ruler in at least one shot).
- If selling physical units, photograph the actual printed object, not just
  the render — buyers distrust renders-only listings.
