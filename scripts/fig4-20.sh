#!/usr/bin/env bash
set -euo pipefail

dst_dir="figs/4-20"
mkdir -p "$dst_dir"

uv run plot.py --idx 011
cp "results/011/abs_ekf_xy_series.png" "$dst_dir/011_abs_ekf_xy_series.png"
