# Find a benchmark result

[Machine index](../index.json) · [130 groups](studies.csv) · [541 configurations](configurations.csv) · [3,952 individual records](observations.csv) · [Task sources](ORIGINS.md) · [Hardware](../ENVIRONMENTS.md)

**Start with a task source and a study.** A tool name appears in several different experiments. A required first search, an optional binary, an automatically generated map and a prompt to investigate can all lead to different outcomes.

## Query without loading the full archive

From the release root, use Python 3.12 or later. Output is JSON Lines with CSV values as strings, missing values as null. Convert numerical fields before comparing or summing. Filters match exactly without regard to case. Quote values with spaces. You can use a configuration column as a filter. `tool` tests membership in the list of tags. `tools` matches the entire list.

```bash
python3 -IBS catalog/query.py --list study
python3 -IBS catalog/query.py --list tool
python3 -IBS catalog/query.py tool=RTK --list study
python3 -IBS catalog/query.py study=early-hard-rtk --fields model_variant,arm,metric,ok,ok_n,timeout,timeout_n
python3 -IBS catalog/query.py study=early-search tool=ast-grep --controls --fields model,arm,ok,ok_n,called,delivered
python3 -IBS catalog/query.py study=internal-go tool=Probe "model=Qwen 4" --rows --fields run,case,arm,repeated,timely,verified,called,delivered
python3 -IBS catalog/query.py family=Skills --list study
python3 -IBS catalog/query.py status=Invalid --fields study,arm,n,note
```

`--controls` adds rows marked Baseline from the same group, suite, metric, model variant, engine, GPU, context, effort, status and unit when they also match the other filters. It does not invent a control, match every possible confounder or automatically select the cheapest comparator. In the private study, compare F with B to separate a request for Probe from the common reminder. Inspect D and G for the additional effect of asking for Probe after a map.

`--rows` emits individual observations only. It reports how many selected configurations have only a summary. With no matches, the CLI exits with an error. [The offline viewer](../index.html) uses the same two CSVs. Select **All experiments** and expand a condition for runtime notes and individual rows. The viewer includes matching baselines by default for tool filters. Use its checkbox to exclude them.

## Examples worth checking

The following rows use the named study’s own timed definition. Each fraction is successes over attempts. Repeats count as attempts. Shared tasks prevent interpreting these as independent replications.

| Study | Intervention | Observed timely repairs | Interpretation |
|---|---|---|---|
| `early-rtk` | Qwen, RTK disabled → enabled | R9700 IQ4R 7/12 → 10/12. RTX 5080 Compact 11/12 → 9/12. | Six tasks twice per setup. One task was ambiguous. The directions differed. |
| `early-hard-rtk` | No RTK → broad automatic fork | Glimmer 19/24 → 15/24. Qwen IQ4R 18/24 → 12/24. | Twelve harder tasks twice on R9700. Other activity and possible early exits limit timing claims. |
| `early-selective-rtk` | Fresh baseline → selective fork | Glimmer 16/24 → 16/24. Qwen IQ4R 14/24 → 13/24. | Same tasks, new binary, new controls. The earlier broad fork is not the baseline. |
| `early-navigation` | Ordinary / required CodeGraph / required Ripwire | Glimmer 36/36, 34/36, 35/36. Qwen IQ4R 32/36, 33/36, 34/36. | Twelve tasks three times. An alternate grader raised the ordinary Qwen count to 33. |
| `early-search` | Ordinary / required Probe / required ast-grep | Glimmer 10/12, 12/12, 12/12. Qwen Compact 11/12, 12/12, 10/12. | Reused navigation tasks. The restricted opening changes available actions. |
| `early-combined` | New Probe comparison → Probe plus ast-grep | Glimmer 12/12 → 12/12. Qwen Compact 11/12 → 10/12. | Same tasks after selecting a promising tool. No solver used the separate pattern syntax. |
| `early-change` | Ordinary / required grep / required Probe / required Ripwire | Glimmer 2/9, 4/9, 3/9, 2/9. Qwen Compact 2/9 for each. | Nine reconstructed changes. A file hit does not guarantee a fix. |

The [task source guide](ORIGINS.md) describes where these cases came from. The full [configuration table](configurations.csv) includes negative results and censored measurements. Use `config_id` to inspect the underlying observations when present.

The diagnostics include access checks, short budget and effort probes, offline replays and capacity tests. In `preflight-access`, the counted event was consulting outside material or reading a local solution. A higher count there indicates a problem. The counts have no repair interpretation.

### Availability, use and delivery

- **Optional tools.** In `nav-optional` the solver could use Probe, ast-grep, Ripwire, CodeGraph, ShowSignature, tree-sitter or gopls in separate conditions. Across 161 tool offers, the logs showed no launch of the offered tool. The counter could miss an unrecognized invocation. The two ordinary controls had 11 and 12 attempts. One interrupted Glimmer block stayed outside analysis. Different scores after a prompt change cannot show a benefit from an unexecuted binary.
- **A specific pointer.** In `nav-go-refs`, each model got a useful gopls result and gave the exact answer in both trials with a discoverable skill and both trials with an explicit skill. All 20 answers in the study were exact. The primary measure also required a useful gopls result. Controls without gopls were ineligible for that component. This establishes delivery on a narrow task, with no demonstrated gain in answer accuracy.
- **Formatting versus solving.** `early-rtk-replay` reprocessed six failing logs. Plain output retained 296 complete assertions among 402 subtests. The installed fork and upstream RTK each retained 220. These are subtests within logs. No model used this offline replay.
- **Maps.** `nav-map-search` used prebuilt lists. `internal-go` required agents to generate their own pages. The [paired study report](../study/README.md) separates result delivery before editing from eventually running a command. Its main descriptive subset omits replaced blocks. The catalog’s `internal-go` rows include all retained assignments.
- **Directed search.** For `nav-map-search` in `observations.csv`, select `mode=Directed` and keep rows where `called` is nonempty, including zeros. This selects 144 attempts that requested Probe or ast-grep. The other 24 directed attempts only required reading the file list. Of the 144, the agent launched the named utility in 102 (`called`), saw a clear source hit in 46 (`source_hit`) and saw a hit in an affected file before editing or ending without an edit in 40 (`early_target_hit`). This is the conservative attribution rule. Compound commands made other hits difficult to attribute.
- **Handoffs.** In `nav-resume`, eight first-request reminders per model produced eight skill reads for Glimmer and seven for Qwen. The agents saw three file lists and two declaration views on Glimmer and two file lists and one declaration view on Qwen. No unprompted skill reads occurred. With stale paths both models still answered all four questions correctly without the reminder.
- **Context.** `nav-guard-short` and `nav-guard-long` change both output handling and read paging. Four fixture families were repeated. In long logs, position changed the pattern. The corrected evidence reader credits one escaped mismatch that the earlier checker missed.
- **Skills.** The `skill-` prefix covers delivered text, field observations, prompts, creators and consumers of tools. A creator’s handoff score can depend on two subsequent consumers. Those consumer sessions have their own rows. They do not supply independent estimates of the creator outcome.

## Coverage and exclusions

| Task source | Configurations | Individual rows | Configurations with summary evidence only |
|---|---:|---:|---:|
| Private Go | 14 | 560 | 0 |
| Change2Task | 17 | 144 | 1 |
| Adapted SWE-bench Multilingual | 44 | 131 | 12 |
| Adapted Pi editing | 12 | 396 | 0 |
| Earlier seeded Go | 57 | 664 | 1 |
| Other local tasks | 111 | 1,152 | 4 |
| Diagnostics | 95 | 287 | 73 |
| Skills and prompts | 157 | 592 | 14 |
| Field observations | 34 | 26 | 8 |
| Total | 541 | 3,952 | 113 |

A group identifies a question, task set and metric. It does not imply a separate benchmark. Rows include repairs, requests, decisions, offline checks and related observations. A configuration with no individual data can have a reliable count, a qualitative note or an invalid score. Forty-four configurations have no numerical score, including nine invalid configurations. Retain them when auditing coverage.

We preserve the reported condition counts when assignments cannot be reconstructed. We never expand a percentage into invented individual successes. In particular, one hosted result is an inferred integer from the rounded 41% of 41. Its row says so. Superseded scoring, reused cohorts, rate limits and incompatible fixtures are described in the relevant notes. Summary transcriptions cannot verify the underlying responses. No original private session or unrelated run appears here.

## CSV schema

The CSVs are UTF-8 with a header row, quoted fields and comma delimiters. Empty cells are unknown or inapplicable. Numeric zero is an observed zero. Within an individual row, binary fields use 1 and 0. Within a configuration, count fields use absolute counts. Treat every arm as assigned, even if the agent never invoked the offered tool.

### Groups and configurations

| Column group | Meaning |
|---|---|
| `study`, `origin`, `family`, `title`, `suite` | Stable group key, task source, experiment type, question and task population. [studies.csv](studies.csv) lists these once per group with tags and record counts. |
| `config_id` | Unique configuration key for this release. Use this to join. Arm names recur on different GPUs. |
| `model`, `model_variant`, `gpu`, `vram_gb`, `host_ram_gb`, `engine`, `engine_version`, `inference_in_system_ram` | Deployment and reported capacities. See [memory evidence](../ENVIRONMENTS.md#reading-the-memory-fields). |
| `pi_version`, `go_version`, `context_tokens`, `output_cap`, `effort` | Recorded runtime versions, configured token limits and requested reasoning level. A blank must not inherit settings from another study. |
| `arm`, `mode`, `tools`, `tool_versions` | Condition, delivery policy, tagged interventions and available build information. Multiple tags use a spaced pipe separator. The list describes what varied, not every installed binary. |
| `metric`, `unit`, `status` | Measured outcome, counted unit and evidence class. A pilot, diagnostic or field observation is not a confirmatory test. Invalid rows have no score. |
| `runtime`, `config`, `note` | Functional environment, instructions or settings and qualifications. Read these together. |
| `basis`, `n` | Individual or Summary. `n` is the condition’s sample size, which can differ from measurement coverage. |
| `ok`, `disk`, `timely`, `verified`, `timeout`, `opening_error`, `called`, `delivered` | Counts for the named outcome. Use the corresponding `_n` denominator. Blank counts indicate no qualifying measurement. |
| `median_seconds`, `seconds_n` | Median of available durations and its sample size. The clocks differ across studies. |

### Individual rows

One row per `config_id`, `case` and `repeat`. The latter two are local to a study. Compare across groups only if task identity and protocols have been established. The private study’s `run` field joins [the detailed ledger](../study/trials.tsv) on `id`.

| Columns | Meaning |
|---|---|
| `ok`, `disk`, `timely`, `verified` | Primary result, test pass on disk, in-budget outcome and report-qualified result when recorded. Older definitions vary by metric. |
| `seconds`, `timeout`, `input`, `output`, `peak_input`, `requests` | Elapsed seconds, deadline flag, input and output tokens, largest recorded input and request count. Prompt totals may include cached tokens. |
| `peak_total` | Largest reported total token count for a single call in the editor experiments. This includes more than the input. |
| `server_no_snapshot` | Server counter for cache matches without a usable snapshot, when reported. |
| `cache_reused`, `uncached_input`, `server_prompt`, `server_reused`, `server_prefilled`, `server_decoded` | Cache, prompt and generation evidence as available. Historical counters use study-specific accounting. In the early VM studies, a reported zero on Radiance cannot establish zero reuse. We leave uncached input blank on that deployment. On Strata we subtract reported cache from logical input for the same calls. The client could miss usage at a timeout. For later studies with interval counters, keep server totals separate from the client totals. |
| `opening_error`, `first_tool`, `scheduled_position`, `repeated`, `quality`, `claim` | First action, scheduling, replacement and review fields. In `first-response` a first action is proposed only. |
| `called`, `delivered`, `page_received`, `source_hit` | Invocation and observed receipt under the group’s rule. In `nav-map-search`, called refers to search and delivered to the prebuilt page. In private condition G both tools must be invoked and both results delivered early for the respective flags. |
| `early_target_hit` | In `nav-map-search`, a search result on an affected file received before editing or ending without an edit. `source_hit` counts a clear source hit at any time there. In the private study, `source_hit` requires an early Probe result. |
| `skill_read`, `list_seen`, `declaration_seen` | Skill read, path list and declaration view from the helper in `nav-resume`. The last flag includes a valid filtered declaration that the whole-page detector missed. `delivered` in this study refers to receipt of the reminder. |
| `invocations`, `full`, `clipped`, `opening`, `later`, `unmatched`, `probe`, `ast`, `path_hits`, `opening_hit` | Historical search counts, timing within a session, wrapper result fidelity and matches to expected paths. These can count calls rather than assignments. |
| `stale_write`, `changed`, `safe_pass` | Editing evidence. The stricter safe pass excludes stale writes and undo without an observed change. |
| `ripwire_commands`, `compactions`, `rtk_rewritten_calls`, `rtk_failed_calls`, `rtk_recall_calls`, `guard_reductions`, `verification_calls` | Counts of recorded commands, context summaries, rewrites, failures, recalls, reductions and checks. |
| `timely_300`, `timely_600`, `timely_900`, `disk_300`, `disk_600`, `disk_900` | Success at three time checkpoints in the same effort/context run. |

## Recheck the export

Run `python3 -IBS catalog/check.py` in the full release. It checks unique keys, aggregate denominators, medians, the private study join, opening-response data and the payload embedded in the viewer. For exact execution and review semantics use [the detailed study data guide](../study/DATA.md).
