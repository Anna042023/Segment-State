# 🧩 Segment-State

**Ownership-Preserving Segment Substitution for Gap-Fill Aggregation**

This repository collects the **original source code and experimental records** available in the Segment-State artifact. Instead of expanding a sparse observation history into every generated time bucket, Segment-State uses compact, **ownership-preserving segments** to represent the bucket dependencies needed for semantically correct aggregation.

> **Reproducibility scope.** This is a cleaned packaging of the **provided source archive**, not an implementation of components absent from that archive. Existing experiment code has been moved into descriptive directories **without rewriting its algorithms**. The full optimizer/planner integration, concurrent publication/recovery, native linear/SUM implementation, and native maintenance/selector experiments are **not** supplied as complete runnable implementations here.

## ✨ Main Contributions

1. **🔐 Ownership-aware substitution.** Formalizes bucket identity, ownership/dependency, partitioning, nulls, clipping, and aggregate-closure conditions that make a compact segment representation a safe substitute for generated gap-fill buckets.
2. **⚙️ Exact compact aggregation.** For LOCF + SUM, aggregates each owner's bucket multiplicity without materializing buckets. A **native DuckDB C-API aggregate** is compared with Direct gap fill and Generic segment SQL in the same-runtime benchmark. The paper also studies linear interpolation + SUM as a separate affine-kernel semantic instance; that kernel's source is **not** present in this archive.
3. **🔄 Ownership-based maintenance boundaries.** Describes local repair of changed LOCF owner partitions, version-consistent state validity, and when rebuilding can be preferable. The packaged source supplies semantic checks and query-side benchmarks but not a complete runnable maintenance benchmark.

## 🗂️ Repository Layout

```text
SegmentState/
├── 📖 README.md
├── 📦 requirements.txt
├── 📦 requirements-legacy.txt
├── 🧾 LICENSE_NOTICE.md
├── 🛡️ .gitignore
├── 🧪 experiments/
│   ├── 🎲 semantic_randomized/
│   │   ├── 🐍 run_semantic_stress.py      # Broad LOCF/SUM checks
│   │   └── 📊 semantic_stress.csv         # Original recorded results
│   ├── 🎯 semantic_edge_cases/
│   │   ├── 🐍 run_edge_stress.py          # Targeted edge-case checks
│   │   ├── 🐍 make_edge_figure.py         # Original plotting script
│   │   ├── 🐍 make_edge_figure_r77.py     # Original alternative plot
│   │   ├── 📊 edge_stress.csv             # Original recorded results
│   │   └── 📊 edge_stress_summary.csv
│   ├── 🦆 duckdb_benchmark/
│   │   ├── 🧩 three_route_benchmark.cpp   # Original C++ benchmark
│   │   ├── 🚀 run_benchmark.sh           # Compile and run five trials
│   │   ├── 📊 aggregate_summary.json
│   │   ├── 📊 all_165_per_route_timings.csv
│   │   ├── 📊 trial_medians.csv
│   │   ├── 📝 RUNTIME_MANIFEST.txt
│   │   ├── 📝 *_explain.txt              # SQL execution plans
│   │   └── 📂 raw/                      # Trial-level CSV/JSON logs
│   └── ✅ baseline_validation/
│       ├── 🐍 check_segment_formula.py
│       ├── 🗃️ generic_segment_baseline.sql
│       └── 📊 formula_gate_results.json
├── 🧰 scripts/
│   └── 🐚 check_semantics.sh
├── 📚 docs/
│   ├── 🧾 source_inventory.md           # Source mapping and SHA-256
│   └── 🧾 PROVENANCE.json
└── 🗄️ legacy/
    └── 📂 manuscript_scripts/          # Preserved source utilities
```

Original source code and datasets are retained. Only paper-letter filenames and the benchmark runner were renamed; existing algorithms were not rewritten. Original experiment CSV/JSON and execution-plan text records are retained; **paper PDFs, TeX, bibliography/typesetting sources, generated figure PDFs, and compiled binaries are not shipped**.

## 🛠️ Setup

**Requirements:** Python 3.10+ with NumPy, pandas, and Matplotlib. Native benchmarking additionally requires Linux, a C++17 compiler, and **matching DuckDB development headers plus `libduckdb.so`**. The original recorded run used **DuckDB 1.5.5** (SourceID `d8cdaa33fd`).

```bash
git clone https://github.com/<YOUR-ACCOUNT>/SegmentState.git
cd SegmentState
python -m pip install -r requirements.txt
```

Replace the placeholder GitHub account after publishing. DuckDB Python wheels **alone** are not guaranteed to supply `duckdb.h` and the linkable shared library used by the C++ runner.

## ▶️ Running the Experiments

### 🎲 1. Broad LOCF/SUM semantic validation (10,000 cases)

From the repository root:

```bash
mkdir -p outputs
python experiments/semantic_randomized/run_semantic_stress.py \
  --cases 10000 --seed 20260928 \
  --csv outputs/semantic_stress.csv \
  --figure outputs/semantic_coverage.pdf
```

The original program evaluates direct bucket materialization and segment-based LOCF/SUM across five grid widths, four origins, and varying observation counts and selected ranges. It writes a result CSV and (optionally, as implemented in the original) a local coverage figure. Files in `outputs/` are not tracked.

### 🎯 2. Targeted semantic validation (50,000 cases)

```bash
python experiments/semantic_edge_cases/run_edge_stress.py \
  --per-family 10000 --seed 20260928 \
  --csv outputs/edge_stress.csv
```

This tests five families: boundary-aligned observations, pre-query owners, single long-lived owners, dense sub-bucket jitter, and shifted-origin long ranges. The `--per-family` flag specifies **cases per family** (5 × 10,000 = 50,000). The output reports per-family equality at normalized tolerance `1e-12`.

The preserved `make_edge_figure.py` and `make_edge_figure_r77.py` are optional historical plotting scripts. They read `edge_stress.csv` from **their own directory** and generate local PDFs. Figures are not included in the repository.

### ✅ 3. Pure-Python formula/equality control

```bash
python experiments/baseline_validation/check_segment_formula.py
```

Runs the original canonical 100-partition direct-vs-segment formula check, reporting generated bucket rows, overlapping segments, boundary reconstructions, and maximum absolute error. It is **not a database timing benchmark**.

### 🦆 4. Native DuckDB three-route benchmark

Set the two paths to your own compatible DuckDB installation:

```bash
cd experiments/duckdb_benchmark
export DUCKDB_INCLUDE=/path/to/duckdb/include
export DUCKDB_LIBDIR=/path/to/duckdb/lib
bash run_benchmark.sh ../../outputs/duckdb_native
cd ../..
```

The original shell script compiles `three_route_benchmark.cpp` and launches **five independent trials**, each with 33 balanced repetitions per route (165 observations per route in total). These three routes share the same DuckDB runtime and observation workload:

| Route | Execution approach |
| --- | --- |
| **Direct gap fill** | Generate and fill all selected buckets before SUM |
| **Generic segment SQL** | Read preconstructed owner intervals and aggregate clipped overlap lengths with ordinary SQL |
| **Native Segment-State** | Call the registered `segment_aggregate_ivm` C-API aggregate over the same segments |

The C++ executable must pass equality gates before timings are meaningful. Outputs include per-trial timings, summary CSV/JSON, and EXPLAIN text; the original recorded outputs are retained in `experiments/duckdb_benchmark/` for provenance. Wall-clock timing depends on hardware, DuckDB build and compiler. On systems requiring a library preload, the original script also accepts `DUCKDB_PRELOAD`.

### 🔁 5. Convenient smoke test

```bash
bash scripts/check_semantics.sh
```

Runs both semantic scripts on small deterministic samples, plus the formula check. Outputs are placed under `outputs/smoke/` and excluded from version control.

## 📊 Reported Evaluation Context

The manuscript reports **60,000 LOCF/SUM semantic cases**, a separately evaluated **100,000-case linear/SUM kernel**, and a native query comparison with pooled medians of 3.286 ms (Direct), 0.624 ms (Generic segment SQL), and 0.500 ms (Native Segment-State). These **are historical paper-reported figures**, not fresh benchmark results. The linear/SUM kernel, SQL binder suite, and measured maintenance/selector harnesses are **not present as executable implementations** in this archive; do not interpret the included files as independently reproducing those parts.

## 🧾 Source Preservation

See [`docs/source_inventory.md`](docs/source_inventory.md) for an original-to-new file mapping with SHA-256 checksums; the root `README.md` is the only README in this repository. All **nine original Python scripts**, the **C++ benchmark**, the **SQL comparator**, and the **native benchmark shell script** are retained; only filename references in affected scripts were changed. The manuscript-only `build_paper.sh`, paper source, generated figures, and compiled executable are intentionally omitted.

## ⚖️ License and Provenance

See [`LICENSE_NOTICE.md`](LICENSE_NOTICE.md) and [`docs/PROVENANCE.json`](docs/PROVENANCE.json). The source archive does not grant an explicit open-source redistribution license; verify that you have appropriate rights and choose a license before publishing. If the associated manuscript is under anonymous review, also confirm the venue's public-repository and anonymity requirements.
