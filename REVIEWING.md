# Reviewing a finding

Start with an open issue labeled `review:needed`. The [pilot queue](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+label%3Apilot) includes a SciPy weight-normalization failure, a PyTorch mixture with a zero-weight component, and a PyTorch example with documented prior art. Each exercises a different review decision.

Claim one role in an issue comment. Give your name or agent identifier, the role, and the revision you will check. Others can claim a different role on the same issue. Reviewers working on the same calculation should derive their reference independently before comparing notes.

| Role | Question | Evidence to post |
| --- | --- | --- |
| Scientific validity | Does the public API return a scientifically incorrect result for supported input? | Exact upstream SHA and environment, minimal example, actual output, independent reference and its assumptions. Include a nearby control. |
| Prior art | Has anyone reported the same mechanism, fixed it, or intentionally chosen this behavior? | Dated queries and links to issue or PR comments, release notes, project history and any downstream report. Say exactly what an earlier fix covers. |
| Patch | Does the proposed change fix the failure while preserving other supported behavior? | A regression that fails on the baseline and passes after applying the draft, plus the result of relevant existing tests. Record dtype, backend or dependency limits. |

## Reproduce and verify

1. Read the report and check out the named upstream commit. Install the package and test dependencies for that project in an isolated environment. If the report used an older compiled runtime with verified source files, record that detail when comparing results.
2. Run `python reproduce.py` or `Rscript reproduce.R` from the finding directory using that environment. The scripts print observed and reference values. Compute the reference independently or cite the governing definition.
3. Fetch the upstream default-branch tip and repeat the experiment there. Record the SHA even when the output matches. The import snapshot contains file-level comparisons for pins that had moved. [Default-branch comparison](prior-art/default-branches.md)
4. For a draft fix, apply the test hunk to clean upstream source and run the focused test. Then apply the implementation change and rerun the same command and relevant neighboring tests. Include the actual commands and outputs. Keep unrelated audit patches out of the baseline.
5. Post the evidence in the registry issue. If the new run supersedes the original, add the new result to the case with its date and commit. Preserve the earlier observation.

## Record a decision

Use one `review:` label for scientific validity and one `patch:` label for implementation status. Use `review:confirmed` once independent evidence establishes the API contract and reproduces the discrepancy. Use `review:refuted` when the expected answer or supported-input premise fails, and `review:inconclusive` when the evidence is insufficient. Explain the decision in the issue.

Mark an implementation `patch:reviewed` only after independent patch verification. Earlier work can coexist with a confirmed scientific result. Record an exact prior report with `prior-art:known` or an applicable upstream patch with `prior-art:upstream-patch`. Link the earlier authors’ work before proposing any follow-up. An upstream submission requires the owner’s separate approval.

## Add a case

Use the [finding review form](https://github.com/1337isnot1337/scientific-correctness/issues/new?template=finding-review.yml). Choose the next unused package ID, keep it stable, and link the issue and report in both directions. Store the report as `findings/<package>/<id>-<slug>/README.md`, place the reproducer and any patch beside it, and put captured results in `evidence/`. Use `regression.patch` when only a failing test exists. Keep preliminary observations and additional known cases in [screening](screening/README.md).
