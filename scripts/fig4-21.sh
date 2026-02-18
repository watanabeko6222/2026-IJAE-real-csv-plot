#!/usr/bin/env bash
set -euo pipefail

dst_15="figs/4-21"
mkdir -p "$dst_15"

# other numeric idx values are stored in figs/4-21
for idx_path in csv/*; do
  idx="$(basename "$idx_path")"

  if [[ "$idx" == "011" ]]; then
    continue
  fi
  if [[ ! "$idx" =~ ^[0-9]+$ ]]; then
    continue
  fi

  uv run plot.py --idx "$idx"
  cp "results/$idx/abs_ekf_xy_series.png" "$dst_15/${idx}_abs_ekf_xy_series.png"
done

echo "Copied all numeric idx PNGs except 011 to $dst_15"
