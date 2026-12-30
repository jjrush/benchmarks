# Coding agent experiments

What helped a coding agent finish a repair? We tested editing, search, prompts and other changes on two local model deployments and in earlier pilots. These are our measurements from adapted upstream benchmarks, reconstructed changes and private tasks. We did not submit official scores.

[Machine-readable index](index.json) · [Experiment catalog](catalog/README.md) · [Task sources](catalog/ORIGINS.md) · [Private study results](study/README.md) · [Runtime evidence](ENVIRONMENTS.md) · [Offline explorer](index.html)

## Read a result in context

Each row compares setups within one study. Task selection, time limits and what counted as success differ between rows.

| Task source and study key | Deployment and setup | Recorded result | Important limit |
|---|---|---|---|
| SWE-bench Multilingual, adapted Go subset · `early-hosted` | Hosted Qwen 4 FP8 with automatic RTK or stock Pi | Listed tests passed on 23/69 attempts with RTK and 27/69 with stock Pi | Selected issues, repeated attempts and rate limits. The original logs are incomplete. |
| Pi edit benchmark, adapted · `early-editors` | Qwen 4 IQ4R with the output guard off | Accepted edit and normal exit on 31/33 with the hybrid editor and 30/33 with Hashline | Single-file edits. A missing write tool affected the empty-file case. |
| Nine real changes reconstructed using Change2Task · `early-change` | Qwen 4 with a required first Probe search or ordinary tools | Timely repairs on 2/9 with each setup | These are local reconstructions. They have no official SWE-bench-Live score. |
| Private Go repairs · `internal-go` | Qwen 4 Compact with a tool reminder, with or without a request to use Probe | Timely sound repairs on 32/37 with the Probe condition and 27/37 with the reminder alone | Excludes repeated task blocks. Only 2/37 had an unambiguous early source match from Probe. |

In the [private study](study/README.md), a shell-tool reminder merits another test on Glimmer. On 38 tasks without a repeated block, opening errors fell from 16 to two and timely sound repairs rose from 29 to 34. A solver-built repository map produced one fewer timely repair than reading `go.mod` first. Qwen tied on that comparison across 37 tasks. None of the 56 comparisons on the full amended panel cleared the adjusted significance threshold.

## Find and cite a result

Start with [one row per study](catalog/studies.csv). Filter [configurations](catalog/configurations.csv) by `origin`, `study`, deployment and tool. Join [individual observations](catalog/observations.csv) on `config_id` when available. Cite the study, model variant, condition, metric, unit, numerator, denominator and caveat. The [data guide](study/DATA.md) gives the joins for a single repair, report and review.

```bash
python3 -IBS catalog/query.py --list origin
python3 -IBS catalog/query.py study=early-hosted tool=RTK --controls --fields model_variant,arm,metric,ok,ok_n,status
python3 -IBS catalog/query.py study=early-change tool=Ripwire --controls --fields model,arm,metric,ok,ok_n
python3 -IBS catalog/query.py study=internal-go model=Glimmer --rows --fields case,arm,run,timely,verified
python3 -IBS study/inspect_run.py R002 --patch --events
```

The catalog uses all retained assignments. The main descriptive results in the private study exclude modules with interrupted and repeated blocks. [Methods](study/METHODS.md) explain both selections. The catalog also covers ast-grep, other code search tools and skill experiments. [Download and open the explorer](index.html) locally to filter results and export CSVs offline.

## Verify the numbers

Use Python 3.12 or later in this directory. The checks read saved data and require no network, GPU, package installation or model. On macOS, use `shasum -a 256 -c SHA256SUMS` for the first step.

```bash
sha256sum --check --quiet SHA256SUMS
python3 -IBS study/reproduce.py
python3 -IBS catalog/check.py
```

Expect 560 retained assignments, 25 matching analysis tables, 130 study groups, 541 configurations and 3,952 individual records. The 113 summary-only configurations have no reconstructed trial rows. Units differ and tasks recur. Do not combine them into one success rate. To write the recomputed tables to a new directory, run `python3 -IBS study/reproduce.py --out my-tables`.

## What is public

We developed a small internal benchmark with one seeded defect in each of 40 multi-package Go modules. This repository shares the measurements, experimental instructions, submitted diffs, recorded grades, redacted final answers for mechanical passes and review decisions. Some submissions include solver-written tests. The patches and answers may reveal parts of a problem or solution. Treat them as data and never execute them.

You can recompute the comparisons and inspect the evidence behind each result. The task descriptions, prepared repositories, reference fixes, benchmark tests, runner and grader remain private. The analysis uses [saved test outcomes](study/patch-replay.tsv). It cannot independently rerun the tests, reproduce inference or recover every review judgment. [Runtime evidence](ENVIRONMENTS.md) distinguishes known settings from missing measurements.

## Reuse and credit

Original software uses [Apache-2.0](LICENSE). Original research material uses [CC BY 4.0](LICENSE-DATA) where applicable. Patches and quoted source retain [third-party terms](LICENSING.md). See [citation metadata](CITATION.cff).
