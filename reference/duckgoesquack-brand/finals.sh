#!/bin/bash
# Qwen-Image 2512 finals: strongest lockup per winning route, 4 seeds each.
set -x
python3 queue_variations.py --stage final --routes E --variations v2 --inversions yellow-on-ink \
    --seeds 4 --seed 900001 --out out/_finals
python3 queue_variations.py --stage final --routes B --variations v1 --inversions yellow-on-cream \
    --seeds 4 --seed 910001 --out out/_finals
python3 queue_variations.py --stage final --routes C --variations v1 --inversions ink-on-yellow \
    --seeds 4 --seed 920001 --out out/_finals
