#!/usr/bin/env bash
set -euo pipefail

uv run src/trial/section3.py -s 100

src_dir="results/section3/100"
dst_dir="figs/4"
mkdir -p "$dst_dir"

cp "$src_dir/ego_theta.png" "$dst_dir/"
cp "$src_dir/ego_vel.png" "$dst_dir/"
cp "$src_dir/sum_xy_2d_2.png" "$dst_dir/"

echo "Copied 3 PNG files to $dst_dir"