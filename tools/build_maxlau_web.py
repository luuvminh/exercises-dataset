#!/usr/bin/env python3
"""Build the slim data files behind maxlau.social/bai-tap (the Exercise Library PWA).

The page ships its own copy of the data inside the maxlau-social THEME (so the
site never depends on this repo at runtime for anything but media), while the
thumbnails/GIFs stay here and are hotlinked from a CDN of this public repo.

Inputs (this repo):
  data/exercises.json        the full 1,324-exercise dataset (upstream schema)
  data/instructions.vi.json  Vietnamese instruction steps overlay, {"steps": {id: [..]}}
                             (Vietnamese is not one of upstream's 10 languages;
                             it lives here as an overlay so upstream merges stay clean)

Outputs (--out DIR, normally .../maxlau-social/standalone/bai-tap/data):
  exercises.json   [{i,n,c,e,t,m,s,d}] — id, name, category, equipment, target,
                   muscle_group, secondary[], media_id. Media resolves as
                   images/{i}-{d}.jpg and videos/{i}-{d}.gif on the CDN.
  steps.en.json    {id: [step, ...]}   from upstream instruction_steps.en
  steps.vi.json    {id: [step, ...]}   from data/instructions.vi.json
  steps.zh.json    {id: [step, ...]}   from upstream instruction_steps.zh

Usage:
  python3 tools/build_maxlau_web.py --out <theme>/standalone/bai-tap/data
"""

import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="output directory (created if missing)")
    args = ap.parse_args()

    with open(os.path.join(ROOT, "data", "exercises.json"), encoding="utf-8") as f:
        exercises = json.load(f)

    vi_path = os.path.join(ROOT, "data", "instructions.vi.json")
    vi_steps = {}
    if os.path.exists(vi_path):
        with open(vi_path, encoding="utf-8") as f:
            vi_steps = json.load(f).get("steps", {})
    else:
        print("warning: data/instructions.vi.json missing — steps.vi.json will be empty", file=sys.stderr)

    exercises.sort(key=lambda e: e["id"])

    slim = []
    steps = {"en": {}, "vi": {}, "zh": {}}
    missing_vi = []
    for e in exercises:
        slim.append(
            {
                "i": e["id"],
                "n": e["name"],
                "c": e["category"],
                "e": e["equipment"],
                "t": e["target"],
                "m": e["muscle_group"],
                "s": e.get("secondary_muscles", []),
                "d": e["media_id"],
            }
        )
        steps["en"][e["id"]] = e["instruction_steps"]["en"]
        steps["zh"][e["id"]] = e["instruction_steps"]["zh"]
        if e["id"] in vi_steps:
            steps["vi"][e["id"]] = vi_steps[e["id"]]
        else:
            missing_vi.append(e["id"])

    if missing_vi:
        print(f"warning: {len(missing_vi)} exercises have no Vietnamese steps "
              f"(first: {missing_vi[:5]})", file=sys.stderr)

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "exercises.json"), "w", encoding="utf-8") as f:
        json.dump(slim, f, ensure_ascii=False, separators=(",", ":"))
    for lang in ("en", "vi", "zh"):
        with open(os.path.join(args.out, f"steps.{lang}.json"), "w", encoding="utf-8") as f:
            json.dump(steps[lang], f, ensure_ascii=False, separators=(",", ":"))

    for name in ("exercises.json", "steps.en.json", "steps.vi.json", "steps.zh.json"):
        size = os.path.getsize(os.path.join(args.out, name))
        print(f"{name}: {size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
