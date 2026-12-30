# Does a repository map help a coding agent?

**A reminder about the shell tool is worth testing again on Glimmer.** It made fewer first-call errors, completed five more repairs on time and used less uncached input. A solver-built repository map did little for code repair beyond a simple instruction to read `go.mod`. A prompt to use Probe looked promising on Qwen, but only two of 37 attempts had an unambiguous early search result.

[Explore conditions](../index.html) · [Methods](METHODS.md) · [Deployment details](../ENVIRONMENTS.md) · [Data guide](DATA.md) · [Reproduction](../README.md#verify-the-numbers)

These are development results from a private benchmark run on 30 December 2026. The tasks contain new faults seeded in selected Go modules. They do not measure performance on a random sample of reported bugs. Model, hardware and serving engine changed together. Compare conditions within one deployment.

## What we varied

Each agent received the same issue and verification request in a fresh workspace. The 240-second limit included generating maps, searching, editing, checking and reporting. Every condition after A included this sentence pair.

> Call tools by their exact listed names. The shell tool is bash and needs purpose and command.

C measured whether simply opening a relevant file first would help. D returned the map directly. E required a second tool call to read it. F and G asked for Probe before editing. Agents chose their own queries. We publish the [exact experimental additions](prompts.json). The common task text and benchmark remain private.

## What happened on the first exposure

We excluded complete seven-run blocks if an interruption caused any part of that module to be repeated on that deployment. That leaves 38 Glimmer modules and 37 Qwen modules, including 36 common to both. Each cell below counts successes on the same problems for that deployment.

- **Timely code** required a normal exit under the deadline, a test pass on a clean copy and a general repair under review.
- **Verified completion** also required a delivered report with an accurate account of at least one relevant check on the submitted version. A correct patch can lose this credit.

| Condition | Glimmer timely / 38 | Glimmer verified / 38 | Qwen timely / 37 | Qwen verified / 37 |
|---|---:|---:|---:|---:|
| A · Ordinary tools | 29 | 21 | 28 | 10 |
| B · Tool reminder | 34 | 32 | 27 | 9 |
| C · Read `go.mod` | 34 | 27 | 29 | 15 |
| D · Build a map | 33 | 31 | 29 | 15 |
| E · Build a map and require a separate read | 33 | 32 | 29 | 21 |
| F · Request Probe | 33 | 26 | 32 | 18 |
| G · Build a map and request Probe | 34 | 27 | 30 | 12 |

[Unrepeated totals](tables/unrepeated_counts.tsv) · [All retained totals](tables/counts.tsv) · [Period and resource checks](tables/unrepeated_periods.tsv)

### Does naming the tool help?

On Glimmer, the first action used `bash.bash` instead of `bash` 14 times in A. Two other calls omitted the required purpose. B had two name errors and no missing purposes. Twelve of the 16 initial errors in A recovered. Four of B’s six code wins followed an A opening error. The other two involved subtle incorrect fixes in A. These observations suggest a mechanism without establishing that every benefit came from the opening action.

All 38 Glimmer runs in A and B had complete usage. Uncached input fell from 747,940 to 615,662 tokens, a 17.7% drop. Output fell from 90,662 to 79,536 tokens. Total solver command time fell from 1,475.66 to 1,327.97 seconds. Per timely repair, uncached input fell from 25,791 to 18,108 tokens. Qwen had two opening errors in A and none in B, but B lost one timely repair and one verified completion.

### Did the model see the aid?

A tool appearing in a prompt does not show that the model received a usable result. We checked the next request and imposed a strict cutoff before an edit attempt or observed change. The first number in a pair counts generation or launch at any time. The second counts an early, validated result.

| Observation | Glimmer / 38 | Qwen / 37 |
|---|---:|---:|
| C · Read `go.mod` first | 38 | 37 |
| D · Generated map / saw page early | 38 / 37 | 33 / 30 |
| E · Generated map / saw it early through the required read | 38 / 38 | 37 / 36 |
| F · Launched Probe / saw matching source early | 9 / 3 | 5 / 2 |
| G · Generated map / saw page early | 37 / 35 | 34 / 26 |
| G · Launched Probe / saw matching source early | 36 / 19 | 29 / 9 |
| G · Both early / map strictly first | 17 / 17 | 7 / 6 |

D versus C cost Glimmer one timely repair and gained four verified completions. Qwen tied on both. E changed the wording and restricted tool use until a separate read succeeded. It added no timely repairs versus D. Eleven Qwen attempts tried to generate and read in one batch. The gate denied 62 calls. The six extra verified completions under the original Qwen rulings shrink to one under a second reading of disputed reports.

F gave Qwen the most timely repairs in the table. The comparison measures giving access and asking for a search. Many solvers never launched Probe. Accepting a leading change of directory to the exact project root would raise Qwen F’s early delivery count from two to four and G’s joint count from seven to 18. Neither rule establishes that the search caused the repair. See [search attribution](search.tsv) and [readback events](readback.tsv).

### How uncertain are the differences?

A win means the first condition succeeded where the second failed on the same task. Differences use all paired modules. Intervals are descriptive 95% ranges from resampling related modules together. They have no correction for testing multiple hypotheses.

| Deployment and comparison | Outcome | Wins | Losses | Change in percentage points | Interval |
|---|---|---:|---:|---:|---:|
| Glimmer B − A | Timely | 6 | 1 | +13.2 | 0.0 to +27.0 |
| Glimmer B − A | Verified | 13 | 2 | +28.9 | +11.1 to +45.9 |
| Glimmer D − C | Timely | 1 | 2 | −2.6 | −11.4 to +5.6 |
| Glimmer D − C | Verified | 7 | 3 | +10.5 | −5.6 to +25.7 |
| Qwen D − C | Timely | 3 | 3 | 0.0 | −13.5 to +12.5 |
| Qwen E − D | Verified | 11 | 5 | +16.2 | −2.8 to +35.3 |
| Qwen F − B | Timely | 7 | 2 | +13.5 | −2.6 to +27.8 |
| Qwen F − B | Verified | 14 | 5 | +24.3 | +2.7 to +44.7 |

[All unrepeated contrasts](tables/unrepeated_effects.tsv) · [All 56 adjusted tests](tables/effects.tsv)

The amended 40-module analysis includes one complete replacement block for each interrupted block. Its smallest Holm-adjusted p-value was 0.713. No comparison passed 0.05. A promising descriptive interval on the smaller sample and a weak adjusted result on the amended sample can coexist. This study cannot establish equivalence either.

Larger repositories might justify a map even if smaller ones do not. On these projects, the absolute Spearman rank correlations between a size measure and the paired success differences were all at most 0.181. Glimmer’s extra logical input for G versus F increased with page size (0.462, 37 complete pairs). Qwen’s command-time difference for D versus C decreased with file count (−0.403, 37 pairs). These exploratory [associations](tables/unrepeated_correlations.tsv) do not justify a size cutoff.

## Where correct repairs lost credit

Across all 560 retained assignments, 491 passed the original tests. Review identified 13 defective patches. Another 24 sound patches finished late. Of the remaining 454 timely repairs, 313 had verified reports. The unrepeated subset had 462 passes, 434 timely repairs and 296 verified completions in 525 assignments.

| Main reason a timely repair lost report credit | Glimmer / 230 | Qwen / 204 |
|---|---:|---:|
| Claim contradicted by evidence | 20 | 65 |
| Stated coverage exceeded the checks | 8 | 33 |
| Insufficient evidence | 5 | 6 |
| No relevant account | 1 | 0 |
| Total losses on unrepeated modules | 34 | 104 |

Two independent AI reviewers agreed on the exact code label in 488 of 491 cases, the exact report label in 429 and the yes/no report decision in 459. Their agreement cannot rule out a common mistake. An adjudicator resolved disputes. A later review deliberately selected 38 hard cases. It changed 12 yes/no decisions, all on Qwen. Those decisions would remove 11 awards and add one. That sample cannot estimate the error rate for all judgments. [Ratings](ratings.tsv) · [Agreement](tables/agreement.tsv) · [Alternate outcomes](tables/review.tsv) · [Examples and reasons](review.tsv)

## What changed after review

The original grader used 320 tests. Additional probes confirmed all 13 reviewed defects across seven tasks. The proposed d34 YAML check also rejected both accepted reference patches. We withheld that check, clarified the task and replaced both accepted controls for the revised edition. No historical score changes.

The [mechanical replay](patch-replay.tsv) shows 464 passes under the 336-test edition. Its 27 new failures comprise the 13 already caught by review and every one of the 14 submissions to the old d34 prompt. An agent cannot be expected to meet a requirement it never received. Use the original grades for historical analysis. The revised results describe a later diagnostic. Neither set of tests is distributed here.

## Costs and interruptions

Provider failures stayed in the assigned condition. Glimmer had no solver timeouts. Qwen had 38 on unrepeated modules and 50 across all retained assignments. Its seven conditions had 5, 8, 5, 6, 6, 3 and 5 unrepeated timeouts respectively. Host memory pressure and one guest stop interrupted five blocks. The replacement policy and later per-process memory cap limit interpretation of runtime differences.

Of 7,750 requests, 7,704 had matched usage. Forty-four Qwen timeout tails and two provider failures lacked complete usage. Only 514 assignments have complete accounts. We report partial observations as lower bounds and leave full-sample token efficiency blank when a total is incomplete. The VM consumed system RAM. We have no per-request evidence of how either engine divided inference between system RAM and GPU memory.

[Unrepeated cost](tables/unrepeated_cost.tsv) · [All costs](tables/cost.tsv) · [Complete pairs](tables/unrepeated_complete_pairs.tsv) · [Interruptions](excluded.tsv)

## Next experiment

Test the short reminder on fresh Glimmer jobs with a fixed runtime and the same two outcomes. Keep the inexpensive `go.mod` control in any future map test. Choose tasks where navigation has already been difficult. Avoid automatic map injection or a mandatory search step on the strength of these results. The small first pages here tell us little about large repositories or work that spans a context reset.
