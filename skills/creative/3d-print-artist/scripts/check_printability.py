#!/usr/bin/env python3
"""Heuristic FDM-printability gate for a mesh file (STL/OBJ/GLB/PLY/3MF).

Not a slicer replacement. These are cheap heuristics that catch the most
common reasons an AI-generated mesh fails to print: non-manifold geometry,
disconnected floating shells, and walls thinner than the nozzle can extrude.
Always confirm in the real slicer (Bambu Studio / PrusaSlicer) before selling
or printing a batch.
"""
import argparse
import json
import sys

try:
    import numpy as np
    import trimesh
except ImportError:
    print(json.dumps({
        "error": "missing_dependency",
        "message": "pip install trimesh numpy",
    }))
    sys.exit(1)


def sample_wall_thickness(mesh: "trimesh.Trimesh", n_samples: int, max_probe_mm: float) -> dict:
    """Cast rays inward from sampled surface points to estimate local wall thickness.

    Approximate by design: a single ray per sample can miss the true nearest
    opposite wall on curved geometry. Treat results as a screening signal, not
    a certified minimum thickness.
    """
    if len(mesh.faces) == 0:
        return {"sampled": 0, "min_mm": None, "thin_sample_count": 0}

    intersector = trimesh.ray.ray_triangle.RayMeshIntersector(mesh)
    face_idx = np.random.default_rng(0).choice(
        len(mesh.faces), size=min(n_samples, len(mesh.faces)), replace=False
    )
    origins = mesh.triangles_center[face_idx] - mesh.face_normals[face_idx] * 1e-3
    directions = -mesh.face_normals[face_idx]

    locations, ray_idx, _ = intersector.intersects_location(
        origins, directions, multiple_hits=False
    )
    if len(locations) == 0:
        return {"sampled": len(face_idx), "min_mm": None, "thin_sample_count": 0}

    dists = np.linalg.norm(locations - origins[ray_idx], axis=1)
    dists = dists[dists <= max_probe_mm]
    if len(dists) == 0:
        return {"sampled": len(face_idx), "min_mm": None, "thin_sample_count": 0}

    return {
        "sampled": len(face_idx),
        "min_mm": round(float(dists.min()), 3),
        "median_mm": round(float(np.median(dists)), 3),
        "thin_sample_count": int((dists < 0.8).sum()),
    }


def check(path: str, min_wall_mm: float, bed_mm: tuple, n_samples: int) -> dict:
    mesh = trimesh.load(path, force="mesh")
    if isinstance(mesh, trimesh.Scene):
        mesh = trimesh.util.concatenate(mesh.dump())

    bodies = mesh.split(only_watertight=False)
    extents = mesh.extents  # [x, y, z] in the file's native units, assumed mm

    fits_bed = all(e <= b for e, b in zip(sorted(extents), sorted(bed_mm)))

    thickness = sample_wall_thickness(mesh, n_samples, max_probe_mm=min_wall_mm * 4)
    thin_wall_risk = (
        thickness["min_mm"] is not None and thickness["min_mm"] < min_wall_mm
    )

    checks = {
        "watertight": bool(mesh.is_watertight),
        "winding_consistent": bool(mesh.is_winding_consistent),
        "body_count": len(bodies),
        "multiple_bodies": len(bodies) > 1,
        "extents_mm": [round(float(e), 2) for e in extents],
        "fits_bed": fits_bed,
        "volume_mm3": round(float(mesh.volume), 1) if mesh.is_watertight else None,
        "wall_thickness": thickness,
        "thin_wall_risk": thin_wall_risk,
    }

    blocking = []
    warnings = []
    if not checks["watertight"]:
        blocking.append("Mesh is not watertight (holes/non-manifold) — repair before slicing (Blender 'Fill Holes' / PrusaSlicer fix).")
    if not checks["winding_consistent"]:
        warnings.append("Inconsistent face winding — normals may be flipped in places; recalculate normals.")
    if checks["multiple_bodies"]:
        warnings.append(f"{len(bodies)} disconnected shells found — confirm this is intentional (multi-part model) and not floating debris.")
    if not fits_bed:
        blocking.append(f"Model extents {checks['extents_mm']} mm exceed bed {list(bed_mm)} mm at this scale — will need scaling or splitting.")
    if thin_wall_risk:
        warnings.append(f"Thinnest sampled wall ~{thickness['min_mm']}mm < {min_wall_mm}mm minimum — may not extrude cleanly at typical 0.4mm nozzle settings.")

    verdict = "fail" if blocking else ("warn" if warnings else "pass")

    return {
        "file": path,
        "verdict": verdict,
        "blocking_issues": blocking,
        "warnings": warnings,
        "checks": checks,
        "note": "Heuristic screening only — verify final print-readiness in your slicer.",
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mesh", help="Path to mesh file (stl/obj/glb/ply/3mf)")
    ap.add_argument("--min-wall-mm", type=float, default=1.2, help="Minimum acceptable wall thickness (default 1.2mm = 3 loops of 0.4mm nozzle)")
    ap.add_argument("--bed-mm", default="256,256,256", help="Printer bed X,Y,Z in mm (default 256,256,256 — Bambu X1/P1 class)")
    ap.add_argument("--samples", type=int, default=400, help="Number of surface points to probe for wall thickness")
    args = ap.parse_args()

    bed = tuple(float(x) for x in args.bed_mm.split(","))
    result = check(args.mesh, args.min_wall_mm, bed, args.samples)
    print(json.dumps(result, indent=2))
    sys.exit(1 if result["verdict"] == "fail" else 0)


if __name__ == "__main__":
    main()
