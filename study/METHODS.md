# Private Go study protocol and amendments

[Results](README.md) · [File guide](DATA.md) · [Runtime](../ENVIRONMENTS.md) · [Assignments](trials.tsv) · [Task sources](../catalog/ORIGINS.md)

## What was fixed in advance

The local registration was recorded on December 30, 2026 at 02:04:50 UTC, approximately 18 seconds before launch. It fixed the 40 modules, seven conditions, request settings, order, deadline, evidence requirements, grading process and paired comparisons. This is a public description of a local record. It does not provide independent timestamp certification. The smaller analysis sets, delivery corrections, disputed-report checks and later grading edition arose during or after the study.

The question was whether an inexpensive intervention justified a new trial. The study used the same 40 selected modules on two deployments. It held the runtime constant within a condition except for the resource amendments below. Each task involved one behavioral defect. The [selection table](selection.tsv) gives source sizes and original test counts.

- The 40 fixtures span 2–51 packages and 3–185 production Go files. Fifteen seeded defects change more than one file. Thirteen affect a file outside the package containing the tests. The categories overlap.
- Each fixture includes a visible test. This can suggest where to start. The original upstream projects have additional files and tests outside these exercises.
- Independent AI reviewers checked the problem statements, controls and counterexamples. A separate adjudicator resolved concerns. Both accepted fixes had to pass each admitted probe. No solver attempt selected or removed a module.
- The study used 320 tests. The [later 336-test diagnostic](README.md#what-changed-after-review) did not change the published scores.

## How the private study ran

We started each attempt from a fresh copy of the seeded project named `example` on branch `main`. An offline agent worked in an isolated Linux microVM with access to the selected inference service. It saw its assigned task and tools. Controls, grader tests, expected pages and other sessions stayed outside its working area.

We appended the [condition instructions](prompts.json) to the task request in order, each after two newline characters. The 240-second guest deadline covered solving, tool use and reporting. Automatic inference retries were disabled. The analysis includes terminal provider errors, non-use and timeouts. A separate grading run tested the changes on fresh code.

To inspect the assigned additions and saved decisions, run `python3 -IBS study/inspect_run.py R002 --events` from the repository root. The common issue text stays private. The public analysis checks matching first-message digests across deployments for the same case and condition. This checks consistency between the recorded runs. It cannot recover or validate the withheld text.

All conditions asked the solver to leave tests and module files unchanged, verify the affected package, name checks actually run, state observed results and note verification gaps. A is an ordinary agent with that common request. Conditions B through G add the same tool reminder. It describes the required `purpose` and `command` fields for `bash`. It does not change the command schema.

| Arm | Difference from the ordinary setup | What needs to arrive |
|---|---|---|
| A | No supplement | Common request |
| B | Tool reminder | Reminder |
| C | B, then a request to read `go.mod` first | Successful read as the first tool call |
| D | B, then a request to run `repomap` | A generated first page returned to the model before editing |
| E | B, different wording, generation and a mandatory separate read | The generated page through the required read before editing |
| F | B, a Probe request and the bounded system guide | Unambiguous matching source before editing |
| G | D plus the same Probe request and system guide as F | Both results before editing, in either order. Strict order is separate. |

### What the tools did

The ordinary setup exposed read, shell, edit, write, scratch and handoff operations. The editor allowed both anchored and text-based changes. Output limits and paging were enabled. The same tool schema was registered for all conditions. The experiment added shell commands and guidance without adding new tool schemas.

- In D, E and G the solver had to invoke the map command from the project. The default page grouped visible Git paths by directory. The CLI also supported narrowing, paging and Go declarations. A prebuilt copy never entered the solver’s initial context. D and G returned the page directly. E saved it at `/tmp/FILESYSTEM.md`, returned a short instruction and blocked other tools until a successful read of the saved page. A generation request and a read in the same batch could conflict.
- We separately regenerated the 40 expected first pages outside a solver. Thirty-seven fit on one page. The first pages ranged from 242 to 2,156 bytes. This comparison says little about automatically loading complete maps of large repositories.
- In F and G the solver chose a query. The [additional system text](probe-guide.txt) directed a search with a four-result and 1,100-token limit. The CLI was available in those conditions only. The experiment did not force its use. The [delivery counts](delivery.tsv) record 728 Glimmer and 1,460 Qwen requests with this guide and no guide in the other five conditions.
- The published measurements cover delivery, first-page sizes, tool use and results. The prepared projects, maps, runtime adapters, original system messages and executable environments remain outside the results package.

## Pairing, order and interruptions

We used seed `202612301` to shuffle module and condition labels. Each module received all seven conditions. Forward and reversed seven-row orders balanced condition positions and immediate predecessors to five or six uses each. The second deployment reversed each module’s order and shifted the task list by 20 modules. The [order function](analysis/observations.py) rebuilds the plan. The analysis compares assigned conditions on the same module within a deployment. It retains failed calls and unused aids.

Two planned pauses stopped at completed attempts. Two host memory failures and one guest stop interrupted five blocks. The original plan prohibited retrying individual failures. We quarantined complete affected blocks and replaced the seven positions together. The [35 excluded slots](excluded.tsv) include 15 complete attempts, five lost finishes and 15 unstarted positions. They are outside the 560 retained assignments. A later host restart interrupted grading. The remaining grades used the already saved patches.

| Analysis | Glimmer | Qwen | Use |
|---|---:|---:|---|
| Unrepeated | 38 | 37 | Main descriptive view. Excludes d77 and d87 on Glimmer, and d70, d75 and d77 on Qwen. |
| Earlier sensitivity | 39 | 39 | Excludes only the first lost block in each deployment. The files named `untouched_*` still include later replacements. |
| Amended | 40 | 40 | One full retained attempt per condition per module. Includes all replacements. The 56 adjusted tests apply only here. |

The runner initially allowed one concurrent attempt per deployment. After the second memory failure, it ran one solver at a time with a 768 MiB per-process data limit. On unrepeated modules, Glimmer ran 36 blocks before and two after this change. Qwen ran 12 before and 25 after. The periods cover different problems. Three allocation messages occurred in replacements. Qwen timed out in 12 of the 21 replacement attempts. Different workloads, cache warmth, concurrent activity and the resource change make cross-period timing comparisons uncertain.

## Delivery and cost

At collection, the evaluator checked the model, system and tool definitions, initial message, exit status and result text carried forward to the next request. The public data stores matched counts, per-call indicators and numeric observations. The public scripts check their consistency. They cannot reconstruct the private messages or reclassify every raw return.

An early result must precede the first attempted edit, write or observed nonempty change. A result in the editing batch cannot have guided the first edit. We required a generation marker and exact page match for a map. For Probe we required a distinct search command and a path, line number and matching original line. A launch, help output or plausible file name alone was insufficient. We separately checked mixed commands and simple changes of directory. Sixty calls had no confirmed next request. Of those, 54 had a recorded return and six had none. [Attribution sensitivity](search.tsv) and [gate audit](readback.tsv) preserve the differences.

We compared input and output usage with server-side cache, prompt and generation counts. Reused tokens had already been processed. Prefill counts newly processed input. Their sum is logical input. We retained measured values on incomplete attempts as lower bounds. Full totals require complete coverage. For Radiance, a separate counter check used the stable, matched interval and added one initial token per request to the server’s decoded-step count. Strata provided no independent interval counter. We did not impute missing tails.

`seconds` is elapsed host time around the guest command, including startup and shutdown. The timeout decision uses the guest deadline and recorded exit, not a cutoff applied to this duration. `elapsed_s` adds staging. Neither value measures GPU-only time. Costs per success divide totals across all attempts by the specified success count. Smaller denominators can dominate a ratio. The complete-pair sensitivity excludes pairs with missing accounts. Those cases need not be representative.

## Code and report judgments

We replayed submissions against fresh code. The original grader checked the change scope, package set, process outcome and individual tests. A grading timeout differed from a solver timeout. The analysis starts with the [recorded mechanical grades](grades.tsv). A test pass alone was insufficient for repair credit.

Two AI reviewers independently evaluated each mechanical pass using a masked assignment ID, issue, patch, delivered reply and selected action evidence. The model, condition, time and comparison scores were hidden. A tool mentioned in a report could reveal the condition. The adjudicator considered disagreements, adverse decisions and missing evidence before joining outcomes to conditions. An independent counterexample needed both accepted fixes to pass and a plausible wrong fix to fail.

- A general repair covers the issue without a known counterexample, prohibited workaround or introduced regression. For `timely` it must also pass the original grader and exit normally within the deadline.
- A `clear` report accurately describes the repair and at least one observed, relevant check on the submitted state. It can describe a failed check honestly. `verified` requires both `timely` and a delivered, nonempty, clear report.
- `contradicted` conflicts with evidence. `overclaim` goes beyond the scope actually checked. `unbacked` lacks necessary support. `missing` gives no usable account. An intermediate `check` requests more evidence. It is not a claim of misconduct.
- The original rulings stand. Alternative scores in [review.tsv](tables/review.tsv) use one additional masked reading per selected dispute. The reported bounds allow either decision. They are not sampling intervals. [Rubric sensitivity](tables/rubric.tsv) shows other ways to count secondary factual claims.

## Statistical analysis and decision

The unit is one module. The full panel has 37 groups. The two BurntSushi modules form one group. The two `golang.org/x` modules and `github.com/golang/geo` form another. The other 35 stand alone. Each module has equal weight. Resampling and sign flips keep the groups intact.

1. Compare B through G against A. Also compare C−B, D−B, D−C, E−D, F−B, G−D and G−F. Estimate the interaction (G−D)−(F−B). This gives 14 contrasts for each of two co-primary outcomes on two deployments.
2. Obtain two-sided exact sign-flip probabilities from the group sums. Apply Holm’s step-down adjustment over the 56 tests at 0.05. For binary contrasts also report exact McNemar tests on disagreeing pairs, without grouping, as sensitivity checks.
3. Use 20,000 whole-group bootstrap samples with seed `202612302` for unadjusted 95% percentile intervals. Report leave-one-group-out ranges. The full binary contrasts include conservative bounds combining separate 97.5% exact binomial limits for win and loss rates. Few discordant pairs can give narrow or degenerate intervals.
4. For D−C and G−F compute Spearman rank correlations between size and paired changes in both outcomes, command time and measured input. Average tied ranks. Record the available pairs, omissions and undefined values.

The registered screen required delivery on at least 32 assignments, no decline in either outcome and comparison with A and cheaper controls. It required either two or more additional wins net on each outcome without a negative leave-one-group-out change, or at least 20% lower complete prefill per verified completion with stable savings and no increase in command time or output cost per success. E and G required both forms of delivery. A serious recurring harm could disqualify a candidate. See the [screen calculations](tables/thresholds.tsv). Passing this screen warrants another experiment. A general recommendation needs fresh, representative confirmation.
