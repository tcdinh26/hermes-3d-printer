#!/usr/bin/env python3
"""Generate a 3D mesh from text or a reference image via the Tripo3D API.

Requires `pip install tripo3d` and a TRIPO_API_KEY (get one at
https://platform.tripo3d.ai — starts with "tsk_"). Each call spends API
credits; check your balance/pricing at https://www.tripo3d.ai/pricing before
running batches. This wraps the officially documented text_to_model /
image_to_model task types only — see
https://platform.tripo3d.ai/docs/generation for the full parameter set
(texture quality, face limit, rigging, retopology, etc.) which this script
does not expose.
"""
import argparse
import asyncio
import json
import os
import sys


async def run(prompt: str, image: str | None, out_dir: str, negative_prompt: str | None,
              auto_size: bool, quad: bool):
    try:
        from tripo3d import TripoClient, TaskStatus
    except ImportError:
        print(json.dumps({"error": "missing_dependency", "message": "pip install tripo3d"}))
        sys.exit(1)

    api_key = os.environ.get("TRIPO_API_KEY")
    if not api_key:
        print(json.dumps({"error": "missing_api_key", "message": "export TRIPO_API_KEY=tsk_..."}))
        sys.exit(1)

    os.makedirs(out_dir, exist_ok=True)

    async with TripoClient(api_key=api_key) as client:
        if image:
            task_id = await client.image_to_model(image=image, auto_size=auto_size, quad=quad)
        else:
            kwargs = {"prompt": prompt, "auto_size": auto_size, "quad": quad}
            if negative_prompt:
                kwargs["negative_prompt"] = negative_prompt
            task_id = await client.text_to_model(**kwargs)

        task = await client.wait_for_task(task_id, verbose=True)

        if task.status != TaskStatus.SUCCESS:
            print(json.dumps({"error": "generation_failed", "task_id": task_id, "status": str(task.status)}))
            sys.exit(1)

        files = await client.download_task_models(task, out_dir)

    print(json.dumps({
        "status": "success",
        "task_id": task_id,
        "output_dir": out_dir,
        "files": files,
        "next_step": "Run check_printability.py on the downloaded mesh before quoting or slicing.",
    }, indent=2, default=str))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--prompt", help="Text description for text_to_model")
    src.add_argument("--image", help="Local path to a reference image for image_to_model")
    ap.add_argument("--negative-prompt", default=None, help="What to avoid (text_to_model only)")
    ap.add_argument("--output-dir", default="./outputs")
    ap.add_argument("--auto-size", action="store_true", help="Ask Tripo to auto-scale output to real-world size (helps print-scale sanity)")
    ap.add_argument("--quad", action="store_true", help="Request quad topology instead of triangles (cleaner for manual mesh repair)")
    args = ap.parse_args()

    asyncio.run(run(args.prompt, args.image, args.output_dir, args.negative_prompt, args.auto_size, args.quad))


if __name__ == "__main__":
    main()
