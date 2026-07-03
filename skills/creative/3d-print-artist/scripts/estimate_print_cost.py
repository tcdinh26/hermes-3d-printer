#!/usr/bin/env python3
"""Rough FDM cost/time/price estimate from a mesh, before slicing.

Material volume is approximated as (shell) + (infill fraction x interior) --
a shortcut real slicers don't need because they actually generate toolpaths.
Treat the time estimate especially as a rough order of magnitude: always
replace it with the real slicer estimate (Bambu Studio / PrusaSlicer) before
quoting a customer or setting a MakerWorld BOM price.
"""
import argparse
import json
import sys

try:
    import trimesh
except ImportError:
    print(json.dumps({"error": "missing_dependency", "message": "pip install trimesh numpy"}))
    sys.exit(1)

# g/cm^3, common FDM materials
DENSITY_G_CM3 = {
    "pla": 1.24,
    "petg": 1.27,
    "abs": 1.04,
    "asa": 1.05,
    "tpu": 1.21,
}


def estimate(path, price_per_kg, density_key, infill_frac, wall_loops, nozzle_mm,
             machine_rate_per_hour, print_rate_g_per_hour, margin_multiplier):
    mesh = trimesh.load(path, force="mesh")
    if isinstance(mesh, trimesh.Scene):
        mesh = trimesh.util.concatenate(mesh.dump())

    if not mesh.is_watertight:
        return {
            "error": "not_watertight",
            "message": "Mesh must be watertight for a volume-based estimate. Run check_printability.py first and repair.",
        }

    density = DENSITY_G_CM3[density_key]
    wall_thickness_mm = wall_loops * nozzle_mm

    surface_area_mm2 = float(mesh.area)
    solid_volume_mm3 = float(mesh.volume)

    shell_volume_mm3 = min(surface_area_mm2 * wall_thickness_mm, solid_volume_mm3)
    interior_volume_mm3 = max(solid_volume_mm3 - shell_volume_mm3, 0.0)
    material_volume_mm3 = shell_volume_mm3 + interior_volume_mm3 * infill_frac

    material_volume_cm3 = material_volume_mm3 / 1000.0
    weight_g = material_volume_cm3 * density

    filament_cost = (weight_g / 1000.0) * price_per_kg
    est_hours = weight_g / print_rate_g_per_hour
    machine_cost = est_hours * machine_rate_per_hour

    total_cost = filament_cost + machine_cost
    suggested_price = total_cost * margin_multiplier

    return {
        "file": path,
        "inputs": {
            "material": density_key,
            "infill_fraction": infill_frac,
            "wall_loops": wall_loops,
            "nozzle_mm": nozzle_mm,
            "price_per_kg": price_per_kg,
            "machine_rate_per_hour": machine_rate_per_hour,
        },
        "estimate": {
            "weight_g": round(weight_g, 1),
            "estimated_print_hours": round(est_hours, 2),
            "filament_cost": round(filament_cost, 3),
            "machine_cost": round(machine_cost, 3),
            "total_cost": round(total_cost, 3),
            "suggested_sale_price": round(suggested_price, 2),
        },
        "warning": (
            "This is a pre-slice approximation, not a slicer result. Time estimate "
            "especially can be off 2x+ for highly detailed or overhang-heavy models. "
            "Re-run in your slicer before final pricing."
        ),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mesh")
    ap.add_argument("--price-per-kg", type=float, required=True, help="Filament price in your currency per kg")
    ap.add_argument("--material", choices=DENSITY_G_CM3.keys(), default="pla")
    ap.add_argument("--infill", type=float, default=0.15, help="Infill fraction 0-1 (default 0.15)")
    ap.add_argument("--wall-loops", type=int, default=3, help="Number of perimeter wall loops (default 3)")
    ap.add_argument("--nozzle-mm", type=float, default=0.4)
    ap.add_argument("--machine-rate", type=float, default=0.0, help="Cost per hour of machine time, same currency as --price-per-kg")
    ap.add_argument("--print-rate-g-per-hour", type=float, default=20.0, help="Rough throughput assumption for time estimate (default 20g/hr, typical 0.2mm-layer FDM)")
    ap.add_argument("--margin", type=float, default=3.0, help="Multiplier on cost to get a suggested sale price (default 3x)")
    args = ap.parse_args()

    result = estimate(
        args.mesh, args.price_per_kg, args.material, args.infill,
        args.wall_loops, args.nozzle_mm, args.machine_rate,
        args.print_rate_g_per_hour, args.margin,
    )
    print(json.dumps(result, indent=2))
    sys.exit(1 if "error" in result else 0)


if __name__ == "__main__":
    main()
