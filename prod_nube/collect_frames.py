#!/usr/bin/env python3
"""Collect unique numbered PNG frames from downloaded chunk dirs into sequential seq_XXXX.png."""
import pathlib
import re
import shutil
import sys

src = pathlib.Path(sys.argv[1])
dst = pathlib.Path(sys.argv[2])
dst.mkdir(parents=True, exist_ok=True)


def frame_num(p: pathlib.Path):
    nums = re.findall(r"\d+", p.name)
    return int(nums[-1]) if nums else 0


files = sorted((p for p in src.rglob("*.png") if p.is_file()), key=lambda p: (frame_num(p), p.name))
seen = set()
uniq = []
for f in files:
    k = frame_num(f)
    if k in seen:
        continue
    seen.add(k)
    uniq.append(f)

for i, f in enumerate(uniq):
    shutil.copy2(f, dst / f"seq_{i:04d}.png")
print(f"Stitched unique frames: {len(uniq)}")
