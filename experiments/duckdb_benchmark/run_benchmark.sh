#!/usr/bin/env bash
set -euo pipefail
# Reproduce the R80 three-route timing gate.
# Required:
#   DUCKDB_INCLUDE : directory containing duckdb.h
#   DUCKDB_LIBDIR  : directory containing libduckdb.so
# Optional:
#   DUCKDB_PRELOAD : shared library to preload before execution.
#                    The recorded R80 run used the official CPython-3.14 PyPI
#                    wheel's _duckdb.so exposed as libduckdb.so; on this host
#                    that binary needed libpython preloaded. A standard
#                    libduckdb.so build normally leaves DUCKDB_PRELOAD unset.
OUT="${1:-three_route_output}"
: "${DUCKDB_INCLUDE:?set DUCKDB_INCLUDE to the directory containing duckdb.h}"
: "${DUCKDB_LIBDIR:?set DUCKDB_LIBDIR to the directory containing libduckdb.so}"
mkdir -p "$OUT"
g++ -std=c++17 -O3 -DNDEBUG -I"$DUCKDB_INCLUDE" three_route_benchmark.cpp \
  -L"$DUCKDB_LIBDIR" -Wl,-rpath,"$DUCKDB_LIBDIR" -lduckdb -o "$OUT/three_route_benchmark"
env_args=("LD_LIBRARY_PATH=$DUCKDB_LIBDIR${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}")
if [[ -n "${DUCKDB_PRELOAD:-}" ]]; then
  env_args+=("LD_PRELOAD=$DUCKDB_PRELOAD")
fi
for t in 1 2 3 4 5; do
  mkdir -p "$OUT/trial$t"
  env "${env_args[@]}" "$OUT/three_route_benchmark" \
    "$OUT/trial$t/runs.csv" "$OUT/trial$t/summary.csv" "$OUT/trial$t/summary.json" \
    "$OUT/trial$t/generic_explain.txt" "$OUT/trial$t/native_explain.txt" \
    > "$OUT/trial$t/stdout.log"
done
