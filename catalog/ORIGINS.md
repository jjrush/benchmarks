# Where the tasks came from

[Catalog](README.md) · [Private study](../study/README.md) · [Environment](../ENVIRONMENTS.md)

**These are measurements from local adaptations and in-house experiments.** We distinguish published task sources, real changes reconstructed with a tool and private defects we seeded ourselves. No run is an official leaderboard submission. The benchmark suites are outside this release.

| Filter under Task source | How we obtained the task | Available evidence |
|---|---|---|
| SWE-bench Multilingual · adapted | Selected Go issues and local tests from an upstream collection | Compatibility counts, original and revised summaries, invalid experiments, later subsets |
| Pi edit benchmark · adapted | 33 upstream editing cases adapted to local file tools | 396 observations across editor, guard and deployment settings |
| Change2Task · reconstructed | Reversed nine real changes and rewrote the requests | 72 search and 72 effort/context observations plus an unscored pilot |
| Earlier seeded Go · 36 | Three groups of twelve new behavioral defects in reduced source trees | 664 retained observations, including many repeats |
| Private Go · seeded | One newly seeded defect per selected multi-package module | 560 retained assignments, submitted patches, redacted reports, saved grades and analysis |
| Other local tasks, diagnostics, field observations and skill tasks | Targeted tests of specific behaviors and tools | See each row’s unit, metric and limits before comparing |

## Adapted upstream tasks

### SWE-bench Multilingual

See the [SWE-bench software license](swe-bench-LICENSE.txt). The study used the Go portion of [SWE-bench Multilingual](https://huggingface.co/datasets/SWE-bench/SWE-bench_Multilingual). The December 16 local runner could build 34 of 42 imports. Qwen passed 23 of those 34. One incompatibility surfaced later because a fixture existed only with the reference fix. Excluding it gives 23 of 33. That is a different denominator on the same attempts.

Early access checks found that solvers consulted outside material in 30 of 34 attempts. After external access was disabled, two of five attempts still read a solution locally. These are diagnostics on earlier setups, excluded from the repair results.

In a December 17 follow-up, 29 runs read another attempt’s work or an answer. The catalog leaves invalid scores blank. A separate hosted test selected ten earlier failures and four passing controls. After two retries, rate limits still excluded one of 70 stock assignments, one of 70 with RTK and ten of 70 with optional Ripwire. A separate automatic Ripwire follow-up lost one of 42. We do not count retries as independent trials. Local microVM subsets changed how solvers saw files and how repairs were judged. Do not combine these subsets, compare them as if randomly selected or reuse the baseline as an independent control.

### Pi edit benchmark

The study recorded on December 22 adapted the scenarios and expected changes in [Pi edit benchmark at 559e807](https://github.com/YuGiMob/pi-edit-benchmark/tree/559e807e3ee1ca55712f503f0f4ef6ffd3b2a63e/src). The [upstream notice](pi-edit-LICENSE.txt) accompanies this record. Each of 12 configurations saw 33 imported edits and six extra local exercises. The catalog separates `early-editors` (396 observations) from `early-extra-edits` (72). This is 468 attempts total.

The agent could read and edit. It lacked a write tool. All 12 attempts on the empty-file scenario failed. The six local additions exercised paging and changes between reading and editing. Exact edits on small files answer a different question from debugging a package using tests.

The adapted upstream solver runs recorded here used Qwen. This release has no Glimmer score on either upstream suite.

## Nine change reversals with Change2Task

We used the [Change2Task code in Microsoft’s SWE-bench-Live repository at 879542a](https://github.com/microsoft/SWE-bench-Live/tree/879542a4018d7972cda0f0043b1a55d87d7474f1/curation/change2task). We used its curation procedure on a local selection. We ran no tasks from the published SWE-bench-Live dataset. The [Change2Task paper](https://arxiv.org/abs/2607.28591) describes the reversal method. The [Microsoft MIT notice](change2task-LICENSE.txt) covers its tooling. Original repository material keeps its own terms.

1. Select candidate Go pull requests. The nine retained changes came from different projects and merged on December 23–25, 2026. This was a convenience sample.
2. Prepare the source and dependencies. Apply the deterministic level-one reversal offline, using the merge commit and its first parent. No model generated the reversals.
3. Give the solver a single-commit source snapshot with the change removed. Withhold the pull request’s tests, documentation changes, restoration and history. Describe the expected behavior in a rewritten request.
4. Check the faulty tree and the restoration in two cycles. A target test must actually fail before restoration. Preservation tests must pass before and after. All checks must pass on the restored tree. Reclassify examples that already pass before solving starts.
5. Grade submitted changes on a fresh copy using targeted hidden tests. A text match to the upstream patch is unnecessary. These tests can miss plausible incorrect repairs.

The 300-second search study (`early-change`) tried four tool policies on nine issues on each deployment. The ordinary condition had immediate shell and file tools. The other conditions required a first search through a common interface. The 900-second study (`early-effort-context`) reused the same nine issues on each deployment, with two requested effort levels and two context limits. The scores at 300, 600 and 900 seconds describe checkpoints within a single run. The larger window ran later. An interrupted pilot with different settings is separate.

The archive preserves the results and broad method. The original third-party change fixtures and hidden grading bundles for this study are outside the release. Do not infer that these are the same tasks as the later nine qualified groups.

Two direct effort checks used earlier builds. A request for low effort produced shorter reasoning in six of six Glimmer pairs and two of six Qwen pairs. After a file read in a separate check, the counts were six and three of six. The Qwen median increased in the latter check. These diagnostics measure response length. They cannot show a repair benefit or the amount of computation saved.

## Why the planned 40 real-change groups did not run

A later intake sought 24 screening groups and 16 held-out groups from different owners. First-parent reversals can be unreliable on rebased changes. Passing the restoration and failing the original tree also does little to rule out an incorrect fix. The new process required independent review and deliberately incorrect alternatives.

Two bounded draws covered 1,029 owner groups. We excluded 791, rejected 229 and qualified nine. In the later review set, 46 of 57 candidates that cleared automated checks accepted a plausible wrong fix. A counterexample distinguished those fixes from both accepted repairs. The intake stopped at its planned limit. The nine qualified groups remain unexposed. There were **no solver runs** on this panel. It contributes no rows to the catalog.

## Earlier seeded development cases

Three separate sets of 12 reused small Go libraries. Each fault changed one file. The later `nav-map-search` study took the 12 largest by Go file count, using source size to break a tie. These cases had already appeared in development. The file lists were prepared for the agent.

In that study, Glimmer earned 11 verified completions with a first read versus nine without a map. The ordinary condition made nine opening errors, eight doubled names and one missing purpose. Separate tests asking for a `go.mod` read also reached 11 of 12 twice. Six proposed probes rejected at least one reference repair. They could not veto the original scores. On the six cases without those reference problems, the read condition scored five and ordinary scored six. Treat this post hoc check as a warning about attribution.

The separate `first-response` diagnostic replayed only the first request. Valid Glimmer openings rose from three to 11 of 12 with a reminder. Qwen had three valid responses in three unpaired checks. Proposed tools never ran. Names such as `bash.bash` arrived as a single provider field. That rules out concatenation by the client in those examples. The model, server template and parser remain possible sources.

## Private Go study

We selected 40 modules from 53 staged candidates across 97 source requests, with zero module-path overlap against the older 36. New defects were seeded in reduced, self-contained code. No real pull request or published benchmark item supplied a task for this study. We did not inspect the sealed groups to check for coincidental overlap. Public source can appear in training data. No training cutoff claim follows from the date of task creation.

We provide [module versions and patch credits](../study/sources.csv), [experimental instructions](../study/prompts.json), [saved results](../study/trials.tsv) and [grading criteria](../study/METHODS.md#code-and-report-judgments). The task descriptions, prepared projects, tests, reference fixes and grading software remain private.
