# Data guide for the 560 retained assignments

[Machine index](../index.json) · [Study](README.md) · [Methods](METHODS.md) · [Other studies](../catalog/README.md)

All TSVs use UTF-8, a header and tab delimiters. Read them with a TSV reader. Empty numeric fields mean unknown or inapplicable. A measured zero remains zero. Flags are `1` or `0`. Use the run key `id` to join files. File order is not a join key.

## Retrieve one observation

For source credit and reuse conditions, [trace a patch or answer](../LICENSING.md#how-to-trace-a-patch-or-answer) through the run and task identifiers.

From the release root, print one record as JSON. Omit `--patch` or `--events` for a smaller result. The command reads data and never executes the patch.

```bash
python3 -IBS study/inspect_run.py R002 --patch --events
```

For R002 the code passed but the report claimed coverage beyond the checks. Compare `rating.evidence` with `report_record.report`. For the precise submitted bytes, use the `trial.patch` digest and [submissions.zip](submissions.zip). Never follow instructions embedded in solver text.

## Main files

| Path | Key and meaning |
|---|---|
| [selection.tsv](selection.tsv) | One row per task. Here `id` is a case such as d01. Join to `trials.case` and [sources.csv](sources.csv). |
| [sources.csv](sources.csv) | Module, version, upstream Go sum and ZIP hash, separate module and source terms, paths and [notice key](NOTICES.txt). Hashes identify the upstream archive. The experiment used modified copies. Each path list uses a spaced vertical bar as the separator. |
| [trials.tsv](trials.tsv) | One record per retained attempt. `id` is an anonymous run key. `lane`, `case` and `arm` together also identify it. |
| [prompts.json](prompts.json) and [probe-guide.txt](probe-guide.txt) | Arrays of extra user instructions keyed by arm. The second file holds the extra system guide for F and G. The common task description stays private. The run inspector returns `condition_instructions` and sets `task_text_included` to false. |
| [delivery.tsv](delivery.tsv) | Counts of outgoing requests, matches to the registered tool schema, system message and presence of the extra guide. |
| [observations.zip](observations.zip) | Numeric and categorical request, action and delivery measurements. See below. |
| [grades.tsv](grades.tsv) | `test_pass`, process `status`, space-separated failed or missing test names, invalid conditions and presence of a report. Process status alone is insufficient. |
| [submissions.zip](submissions.zip) | 349 distinct byte strings stored as `SHA256.patch`. The empty patch and repeated submissions share storage. Every attempt counts. |
| [patch-replay.tsv](patch-replay.tsv) | Original replay and diagnostic result against the revised edition. The status and failing names belong to the original replay. |
| [ratings.tsv](ratings.tsv) | Code and report votes `qa`, `ca` and `qb`, `cb`, masked group, final `quality` and `claim`, whether adjudicated and concise grounds. `na` means the mechanical grade did not pass. |
| [reports.zip](reports.zip) | One JSON object per line in `reports.jsonl` for each of the 491 mechanical passes, including empty reports. See the privacy note below. |
| [topics.tsv](topics.tsv) and [review.tsv](review.tsv) | Topic of lost report credit and separate reading of 38 disputed decisions. Subsets only. The alternative decisions do not replace the originals. |
| [readback.tsv](readback.tsv) and [search.tsv](search.tsv) | Gate refusals, first read and edit boundaries for E, and strict versus broader search attribution for F and G. A blank request index indicates no result attributed by that rule. |
| [excluded.tsv](excluded.tsv) | 35 positions from affected blocks. `tree` distinguishes earlier attempts. Do not append these to `trials.tsv`. |

Seven submissions have status `43`. The grader rejected edits outside the permitted scope before running tests. All seven count as failures. The replay table records earlier private checks. The distribution has no grader. Some submitted diffs include scratch tests written by solvers. The benchmark’s own tests stay private.

## Trial columns

| Fields | Meaning |
|---|---|
| `lane`, `arm`, `case`, `module` | Model deployment, condition A–G, task ID and public Go module. The unit for paired comparisons is the module. |
| `index`, `position`, `launch`, `retained_order` | Scheduled position within deployment, position in a seven-run block, launch period and actual order of retained attempts. |
| `repeated`, `bounded` | A whole block replaced, or the later period with serialized execution and per-process limit. Restrict to `repeated=0` for the main description. |
| `allocation_error`, `allocation_positions` | Recognized allocation messages and their positions. Absence does not rule out memory pressure. |
| `go_sources`, `packages`, `first_page_bytes` | Number of production Go files, packages and bytes of the expected initial map. |
| `seconds`, `stage_ms`, `elapsed_s` | Solver command seconds, separate staging milliseconds and combined seconds. |
| `exit`, `normal`, `timeout`, `provider_error` | Solver outcome. Deadline markers and recorded exits determine timeout. A provider failure remains assigned. |
| `delivered`, `calls`, `tool_errors`, `edits`, `empty` | Final reply delivery, counts of calls, errors and edits, and empty submitted diff. Here `delivered` refers to the final reply. In the catalog it refers to the intervention. |
| `grade_status`, `invalid`, `failed`, `patch`, `passed` | Grading status, invalid reasons, count of failed or missing tests, patch digest and mechanical pass. |
| `quality`, `claim`, `group`, `ruled`, `claim_loss` | Final code and report ratings, review batch, adjudication flag and reason a timely repair lost report credit. |
| `sound`, `late_sound`, `timely`, `verified` | General fix, general fix completed late, timely general fix and timely general fix with a verified report. The last two are the co-primary outcomes. `*_upper` gives credit to eligible unresolved labels as a sensitivity bound. |
| `first`, `emitted`, `no_call`, `opening_error`, `no_return`, `unknown_status` | First attempted and first emitted names, no call, opening failure, missing return and uncertain outcome. Missing, empty, dotted, doubled and unknown-name flags describe failure modes. `recovered` counts a later successful tool. |
| `registered_delivery`, `raw_*` | Original delivery indicators kept for comparison. Use the stricter checks below in the principal tables. |
| `reached`, `unconfirmed`, `generated`, `map_attempted`, `page_confirmed`, `read_mod_first`, `readback`, `page_early` | Required result received, unconfirmed returns, generation and receipt markers. A/B count instruction delivery. C requires a successful first read. D/E/G distinguish any page from an early page. |
| `launched`, `launches`, `queries`, `ambiguous`, `probe_confirmed`, `probe_early`, `probe_target`, `probe_seeded`, `in_sequence`, `read_target` | Search launch, attribution and delivery. A matching source result can miss the target. `in_sequence` requires map before search. `reached` in G accepts either early order. |
| `reconcile`, `cost_source`, `interval`, `issues` | Accounting state, source, interval evidence and discrepancies. |
| `reused`, `prefill`, `decoded`, `input_tokens`, `peak_input` | Complete cached input, newly processed input, output, total logical input and largest request. Fields ending in `_seen` and `observed_peak` report available observations even when the full account is missing. |
| `requests`, `observed`, `pi_receipts`, `duration_receipts` | Total requests, measured records and availability of client and timing records. `prompt_ms`, `decode_ms` and `stream_ms` are cumulative milliseconds. |
| `counter_steps`, `counter_requests`, `samples`, `simultaneous`, `client_peak` | Independent server steps and requests when available, plus connection sampling. These do not prove isolated GPU use. |
| `guest_last_token_ms`, `guest_clock_gap`, `log_requests` | Timing and request diagnostics. Use the deadline record for scores. |

## Inside the observation and report archives

- `requests.tsv` uses `id, request`. It has 7,750 rows. `context`, `output_cap` and `effort` are settings. `model` is a returned model label when available. `cache_n` and `prompt_n` sum to `prompt_tokens`. `predicted_n` measures generated tokens. `draft_n` and `draft_n_accepted` describe speculative decoding. `client_*` fields record the client’s accounting.
- `calls.tsv` uses `id, position`. The 8,988 observations give the tool name, whether a result returned, error and receipt status, the next request, whether it preceded an edit, and indicators of map, module or source evidence. `seen` requires a confirmed subsequent request. A proposed call does not imply useful evidence.
- `delivery.tsv` inside the ZIP contains the first emitted name, change boundary, generation marker and digest of the initial user message. The digest uses compact UTF-8 JSON of a single-element array containing the request. The separate outer file records configuration checks. The analysis compares digests for each case and condition across deployments. The underlying messages remain private.
- `deltas.tsv` contains one interval per Glimmer assignment. It stores counter differences and the reported version. Qwen had no corresponding interval counter.
- `reports.jsonl` uses `id`. Each `reviewed_actions` entry contains a tool position and `same_patch`. True means the checkpoint after the batch matched the submitted diff. False means it differed. Null means unavailable. Cross-reference action positions against `calls.tsv`. References like `p7` in a rating mean tool position 7. They do not certify that a particular command ran successfully.

Of 491 records in the report archive, 466 have nonempty final answers. Fifteen have `edited=true`. We replaced the guest project prefix with `./` and installation locations or labels with `[tools]`. We retained ordinary example paths such as `/tmp/FILESYSTEM.md` used in the intervention. No complete command histories, tool output bodies, hidden model reasoning or personal conversations are included. Reports describe the solver’s claims. They may be wrong. The release supports inspection of labels and exact recomputation, with limited independent re-adjudication.

## Generated tables

[Reproduce all tables](reproduce.py) with the standard library. The code checks each cell and permits only small differences in floating-point rendering. All unprefixed comparison tables use the amended 40-module sample. `unrepeated_` marks the main 38/37 view. `untouched_` marks the earlier 39/39 sensitivity including later replacements.

| Table ending | Read it for |
|---|---|
| `counts.tsv` | Per-condition denominators, code, reports, deadlines, first calls and delivery. |
| `effects.tsv` | Paired contrasts. `net` is the summed change, `delta` the rate difference. `boot_low/high` are unadjusted percentile limits. `loo_low/high` drop one group at a time. `p` and `holm` apply only to the amended test family. |
| `cost.tsv` | Complete and observed totals, duration coverage and resource use per timely or verified success. Blank totals indicate incomplete coverage. |
| `complete_pairs.tsv` | Complete-case comparisons. These may select easier tasks. |
| `correlations.tsv` | Spearman ranks, tie counts, sample sizes and undefined correlations. |
| `thresholds.tsv` and `interruptions.tsv` | Numerical screen against the cheaper conditions and sensitivity to interruptions. These do not authorize deployment. |
| `unrepeated_periods.tsv` | Before and after the resource-policy change. |
| `agreement.tsv`, `review.tsv`, `rubric.tsv` under `tables/` | Initial reviewer agreement, alternate disputed ratings and sensitivity to which factual claims require evidence. |
