# 🧾 Original Source Inventory

The repository preserves all 12 original source files relevant to this packaging (nine Python, one C++, one SQL, and one native benchmark shell script).
Source filenames have been normalized where they carried paper-letter/version prefixes. Where a file embeds an old path, **only the literal filename/path reference was updated**; the experimental methods and calculations are unchanged.

| Original location inside `paper_C/` | New location | Content handling |
| --- | --- | --- |
| `evidence/historical_r80/artifact/r71_experiment_expansion/C/run_semantic_stress.py` | `experiments/semantic_randomized/run_semantic_stress.py` | Path/name references updated |
| `evidence/historical_r80/artifact/r72_experiment_expansion/C/make_edge_figure.py` | `experiments/semantic_edge_cases/make_edge_figure.py` | Path/name references updated |
| `evidence/historical_r80/artifact/r72_experiment_expansion/C/make_edge_figure_r77.py` | `experiments/semantic_edge_cases/make_edge_figure_r77.py` | Path/name references updated |
| `evidence/historical_r80/artifact/r72_experiment_expansion/C/run_edge_stress.py` | `experiments/semantic_edge_cases/run_edge_stress.py` | Path/name references updated |
| `evidence/historical_r80/artifact/r80_three_route/C_three_route_r80.cpp` | `experiments/duckdb_benchmark/three_route_benchmark.cpp` | Byte-identical |
| `evidence/historical_r80/artifact/r80_three_route/run_r80_three_route.sh` | `experiments/duckdb_benchmark/run_benchmark.sh` | Path/name references updated |
| `evidence/historical_r80/support/C_GENERIC_SEGMENT_SQL_BASELINE_SPEC.sql` | `experiments/baseline_validation/generic_segment_baseline.sql` | Byte-identical |
| `evidence/historical_r80/support/C_generic_segment_formula_gate.py` | `experiments/baseline_validation/check_segment_formula.py` | Byte-identical |
| `scripts/archived_paper_figures/outline_figure_fonts.py` | `legacy/manuscript_scripts/outline_figure_fonts.py` | Byte-identical |
| `scripts/archived_paper_figures/r74p38_fig_audit.py` | `legacy/manuscript_scripts/r74p38_fig_audit.py` | Byte-identical |
| `scripts/archived_paper_figures/redraw_targets.py` | `legacy/manuscript_scripts/redraw_targets.py` | Byte-identical |
| `scripts/archived_paper_figures/verify_build.py` | `legacy/manuscript_scripts/verify_build.py` | Byte-identical |

## SHA-256 checksums (original and packaged sources)

| Packaged path | Original SHA-256 | Packaged SHA-256 |
| --- | --- | --- |
| `experiments/semantic_randomized/run_semantic_stress.py` | `f2af44b9c121cd5a251d09b5f507ae9e4240e34a13419eeef2a06e4ea23acf12` | `3e8dde42cd8aee5fe12504015991d80818f760e15b08fcfe6c6a51b84550d14d` |
| `experiments/semantic_edge_cases/make_edge_figure.py` | `a4f13310d431835f780656367c5d3e79b696a829165000642dbc411d038a9360` | `3d27eeb68ca19b80526a621f8f640ce7a671046c405bd9f4a7b07d1cba64b357` |
| `experiments/semantic_edge_cases/make_edge_figure_r77.py` | `50f7a0bd030a78fa95f2706be7658a9a9307bd100a2f89115e6f570b7202ad7b` | `a6563968f35fbbd9357abb430bfa1989d154215f0f0d34d0a3ff3a8d68ccdd25` |
| `experiments/semantic_edge_cases/run_edge_stress.py` | `7c13e2b40f960ea69e8bf5f6fdf9c45c614665b075648275f66948fc3d2e2bf7` | `edccfd6a6cc1f4fee7c936a2fc09907c94f2d532aa2226b55d6fc9dd522c5b03` |
| `experiments/duckdb_benchmark/three_route_benchmark.cpp` | `0eab4c9399480d9027307eefb4e98d32cfac69940f191d3a527b6d5178506e44` | `0eab4c9399480d9027307eefb4e98d32cfac69940f191d3a527b6d5178506e44` |
| `experiments/duckdb_benchmark/run_benchmark.sh` | `dcfadc6387c902c19f8c498a1b60540d7e52cfd6e5bdbd1c4c56d1821ecdcf1b` | `71ef553d09ca32e7de696b1b216df0a3b506a4272964d50cd8caa7c3d73ac842` |
| `experiments/baseline_validation/generic_segment_baseline.sql` | `c718924ff9cab4c67838c65c7435e1c637723ffc31319bb4d613649e90e07df7` | `c718924ff9cab4c67838c65c7435e1c637723ffc31319bb4d613649e90e07df7` |
| `experiments/baseline_validation/check_segment_formula.py` | `cabcc14ebc68f049e731c13e57bd813a82b6bf30aac053676a361a8088133dd6` | `cabcc14ebc68f049e731c13e57bd813a82b6bf30aac053676a361a8088133dd6` |
| `legacy/manuscript_scripts/outline_figure_fonts.py` | `baf8908992094b055de8b150169112e72b0f6470bd583883dd53ea3f3767f35a` | `baf8908992094b055de8b150169112e72b0f6470bd583883dd53ea3f3767f35a` |
| `legacy/manuscript_scripts/r74p38_fig_audit.py` | `3fbf32884630153f2a1bc4298827e7dcff2699a2df23d5ac3b79dbf151a8ffc9` | `3fbf32884630153f2a1bc4298827e7dcff2699a2df23d5ac3b79dbf151a8ffc9` |
| `legacy/manuscript_scripts/redraw_targets.py` | `975dca8066a08e1217f3b511a4224669975ec66aaadc6609d9c76c6c37c9a41b` | `975dca8066a08e1217f3b511a4224669975ec66aaadc6609d9c76c6c37c9a41b` |
| `legacy/manuscript_scripts/verify_build.py` | `299d8746f28697edea816a635d6b1f8dd7ac3eb561241170c4f53716e76ada94` | `299d8746f28697edea816a635d6b1f8dd7ac3eb561241170c4f53716e76ada94` |

## Data and experimental evidence

All original semantic result tables (`semantic_stress.csv`, `edge_stress.csv`, `edge_stress_summary.csv`), formula-gate JSON, native benchmark timing CSV/JSON, EXPLAIN plans, and runtime manifest are retained unchanged. The datasets renamed above have identical file contents and checksums to the source archive.

## Intentional exclusions

- Duplicate, historical or benchmark-specific README/notes: all guidance is consolidated into the root README.
- `build_paper.sh`, TeX/bibliography/typesetting support, figure PDFs and the native compiled executable (rebuild from source).
- Obsolete checksum manifests tied to the original multi-artifact directory structure.

**Original source files accounted for: 12 / 12.**

The `legacy/manuscript_scripts/` Python utilities are retained to avoid deleting original source, but they depend on manuscript/figure assets not included in the public code package.
