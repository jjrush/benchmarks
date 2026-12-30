# Reusing the software, data and submissions

The benchmark maintainers offer the original software under [Apache-2.0](LICENSE) and the original research material under [CC BY 4.0](LICENSE-DATA), to the extent they hold rights in each part. The license depends on the material. Third-party rights continue to apply in source snippets, diffs and answers.

| Material | Terms and scope |
|---|---|
| Analysis scripts, catalog tools and viewer code | Apache-2.0. Keep the license and applicable notices. Mark changes to redistributed modified files. |
| Original documentation, prompts, annotations, judgments, tables, charts and selection and arrangement of the data | CC BY 4.0 where rights apply. Credit the source, link the license and identify changes. Facts and measurements may have no copyright protection. |
| Submitted patches | Apache-2.0 for original code contributions where the maintainers have rights. Retain the upstream terms for source context and derived material. Each patch describes proposed changes to a modified development copy. |
| Redacted final answers | CC BY 4.0 for the collection and original editorial material where applicable. Quoted material and embedded source keep their own terms. |
| Historical benchmark measurements | [Task origins](catalog/ORIGINS.md) describe how we used [Pi edit](catalog/pi-edit-LICENSE.txt), [SWE-bench](catalog/swe-bench-LICENSE.txt) and [Change2Task](catalog/change2task-LICENSE.txt). Their task repositories, restoration patches and grading tools are outside this distribution. |

## How to trace a patch or answer

1. Find the assignment in [trials.tsv](study/trials.tsv). Its `patch` identifies a member of [submissions.zip](study/submissions.zip). Its `id` also identifies the record in [reports.zip](study/reports.zip) if it passed the original mechanical checks.
2. Match `case` to `id` in [sources.csv](study/sources.csv). It gives the module, version, upstream link, affected paths and the notice key. Several assignments can share the same diff. Keep the case identifier with any extracted material.
3. Look up that key in [the source notices](study/NOTICES.txt). Preserve the file credits and applicable terms for any code or quotation you share. The source inventory distinguishes upstream files from paths added by solvers. Original module links identify provenance. Applying a diff to an unmodified upstream checkout may give a different result.

For example, d51 contains modifications to Anthony Starks’s [SVGo](https://pkg.go.dev/github.com/ajstarks/svgo@v0.0.0-20211024235047-1546f124cd8b), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We seeded a defect and agents proposed changes to `svg.go` and `float/svg.go`. For d91 the diffs concern `internal/natsort/natsort.go`, which carries its own MIT terms within a 0BSD module.

## Credit and provenance

Suggested attribution for the research data follows. Include the study key, repository revision and changes you made.

> Benchmark maintainers, [Coding agent experiments](https://github.com/jjrush/benchmarks), December 2026. Original research material under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

[Citation metadata](CITATION.cff) identifies the collection. The maintainer set the research direction and made release decisions. AI agents implemented and tested the experiments, prepared the data and reviewed the results. The saved changes and answers came from the deployments described in [the environment record](ENVIRONMENTS.md). Read the [redaction and grading notes](study/DATA.md) before interpreting a result. The private benchmark, model weights and inference services are outside this release.
