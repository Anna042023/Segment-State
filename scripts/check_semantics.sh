#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/outputs/smoke"
python "$ROOT/experiments/semantic_randomized/run_semantic_stress.py" \
  --cases 100 --seed 20260928 \
  --csv "$ROOT/outputs/smoke/semantic_stress.csv" \
  --figure "$ROOT/outputs/smoke/semantic_coverage.pdf"
python "$ROOT/experiments/semantic_edge_cases/run_edge_stress.py" \
  --per-family 20 --seed 20260928 \
  --csv "$ROOT/outputs/smoke/edge_stress.csv"
python "$ROOT/experiments/baseline_validation/check_segment_formula.py"
