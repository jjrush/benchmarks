# Deployment and memory evidence

[Study](study/README.md) · [Conditions](study/METHODS.md) · [Configuration rows](catalog/configurations.csv) · [Measured requests](study/observations.zip)

**System RAM was in use for the VM and its programs. Inference offload is unknown.** Both deployments used the same Linux host for the sandboxed agent processes. Qwen inference ran on a separate computer with its own GPU and system memory. Its server memory did not enlarge the agent host’s memory pool.

These are the recorded December 2026 setups. The GPU and memory figures are reported capacities. They are neither free memory at launch nor measured consumption. We omit machine names, account and device identifiers, endpoints, keys and host paths.

## Private Go study

| Property | Glimmer | Qwen |
|---|---|---|
| Model as configured | Muse Glimmer 1.5 30B IQ4R | Qwen 4 35B A3B Compact |
| Weight format evidence | IQ4R in the deployment record | Compact build label. Exact quantization unverified. |
| GPU assigned to inference | AMD Radeon AI PRO R9700 | NVIDIA RTX 5080 |
| GPU memory capacity | 32 GB | 16 GB |
| Inference host system RAM | 32 GB | 64 GB |
| Agent host system RAM | 32 GB, shared with local inference | 32 GB, on the other machine |
| Inference engine | Radiance | Strata |
| Engine version | 2.11.0 reported by server across 280 retained intervals | Exact build unknown |
| Agent runtime | Pi 1.10.0, Linux Docker sandbox microVM, Bubblewrap | Same |
| Go under test | Go 1.27.5 | Same |
| Requested effort | Low | Low |
| Configured context | 262,144 tokens | 262,144 tokens |
| Per-request output ceiling | 32,768 tokens | 32,768 tokens |
| Solver budget | 240 guest seconds | 240 guest seconds |
| Model or cache offload to system RAM | Unknown | Unknown |

The suite ran 280 retained attempts per deployment. The same **agent host** scheduled both solvers concurrently at first. Later the runner serialized them and applied a 768 MiB data limit per process. This was a limit on process data. It was neither a 768 MiB VM limit nor a cap on GPU inference. See the [resource periods](study/tables/unrepeated_periods.tsv) before comparing time.

## How strong is each statement?

- **Measured.** The [request export](study/observations.zip) contains 2,662 Glimmer and 5,088 Qwen requests. Every request used the context, output and effort settings above. A returned model name was present on 2,661 and 5,085 requests respectively. Every available name matched the planned deployment. A name alone cannot attest to the loaded weights.
- **Measured.** Both engines returned draft-token counts on requests with full usage. Cache reuse was possible across tasks and conditions. Neither the drafting strategy nor cache state was randomized as a treatment. No cold-cache guarantee applies.
- **Configured.** The solver started a fresh project and agent home with hybrid editing, context output limits, a shell requiring a purpose and a command, file operations and a scratch tool. Automatic RTK filtering was disabled. Probe v0.6.0-rc356 was available only in F and G. The [map and readback conditions](study/METHODS.md#what-the-tools-did) required generation in D, E and G. Only E required a separate read.
- **Reported.** The operator supplied physical memory capacities. Hardware assignments and model variants follow the study records. A separate preflight verified a local Glimmer file against its catalog. It did not verify the live GPU image. The Qwen weights were not independently checked.
- **Unknown.** Per-request placement of model layers, caches, draft weights and working buffers, exact load-time settings, full server and guest image digests, physical memory peaks, temperature and sampling seed are unavailable. The requested reasoning level does not prove how much computation occurred. We do not infer these values from model size or a current installation.

In a separate capacity diagnostic, the AMD GPU reported 24,709 MiB in use after each of two synthetic requests near the context limit. This included any other GPU use and gave no layer or cache placement. The diagnostic does not establish whether the private study used CPU inference or full GPU residency.

## Earlier experiments

Use the row’s `model_variant`, `gpu`, `engine` and `runtime` together. The label Qwen 4 alone cannot identify an experiment. A setup described in notes is historical evidence of the intended deployment. A later version check does not establish the version used in an earlier run.

| Catalog group or filter | Historical setup and limitations |
|---|---|
| `early-small` | Qwen Compact with drafting on RTX 5080 at 64K or a second GPU at 32K. Its 2080 series label is inferred from the host label only. A separate 64K run used Ollama Q4 GGUF without drafting and a different source snapshot. |
| `early-go-baseline` | Local Pi 1.10.0 and Qwen Compact on RTX 5080 at 64K with an 8,192-token output ceiling. Offline shell. Go 1.27. |
| `early-hosted` | Qwen 4 35B A3B FP8 on Modal via OpenRouter. 256K context, high effort and a soft 4,096-token reasoning target. Underlying GPU, engine build and RAM unknown. |
| `early-editors` and `early-extra-edits` | Pi 1.10.0 in Bubblewrap. Qwen IQ4R on R9700 and Compact on RTX 5080. Only read and edit were available. |
| `early-vm-*` and early guidance, map and RTK tests | Pi in a Linux sandbox VM. The Qwen IQ4R and Compact builds used different GPUs. Per-row notes identify the controls, time budget and limitations. |
| `early-cache`, `early-hard-rtk`, `early-selective-rtk`, `early-countdown`, `early-navigation` | Glimmer and Qwen IQ4R both used the R9700 with Radiance in separate runs. These did not use RTX 5080 Qwen as the comparison. |
| `early-search`, `early-combined`, `early-change`, `early-effort-context` | Glimmer on R9700 with Radiance. Qwen Compact on RTX 5080 with Strata. 65,536 context for the search studies. The context experiment also used 262,144. |
| `nav-` and `skill-` groups | Check the configuration row for model, runtime, budget and offer. Some are offline transformations with no model. Some are field observations with unknown serving hardware. |
| `preflight-` and `direct-effort` | Early diagnostic probes. The catalog leaves hardware and variant unknown when only the model family or engine is known. The 200-token probe limited reasoning only. |
| `first-response` | Replayed one request per condition on existing prompts. 262,144 context, 32,768 output limit and low effort. No execution of proposed tools. |

The local skill runs used a configured 32,768-token output cap. The runner checked that setting at startup. It describes the plan even for an interrupted attempt. Pi 1.10.0 is explicit in the initial blast-radius record and retry plan. We leave the version blank on other skills that do not explicitly identify it. The scripted Pi 1.10.0 checks have no model or GPU requirement.

The tools varied too. The [configuration table](catalog/configurations.csv) records available versions, including ast-grep 0.51.4, gopls v0.25.0, tree-sitter 0.27.0 with Go grammar 0.25.0 and specific Probe, Ripwire and RTK builds where supported. A version in one row does not apply automatically to another. The installed broad RTK fork lacked a verified source revision. The later selective version had a separate build and fresh controls. The upstream RTK comparison was offline only.

## Reading the memory fields

`host_ram_gb` describes the inference host when known. `vram_gb` is the GPU’s nominal capacity. `inference_in_system_ram` describes whether inference used system RAM for model or cache offload. It remains `Unknown` when the required placement evidence is absent. `Not applicable` marks execution without inference. A blank in an older version or limit field means the original records did not support that value or the field does not apply. The [study data guide](study/DATA.md) explains which counters measure actual use.
