# D01. The method has its own repository

**Status:** decided 2026-12-02; names accepted by the owner 2026-12-09.

## Decision

The method lives in a new, lean repository named `ai-playbook` (first called `ai-method`, renamed under [D17](d17-ai-playbook-v0-5.md)) and is mounted in each host project at `.ai-playbook/`. It is not part of any host and it does not reuse ai-playbook-legacy.

## Why

- One method for many projects needs one home that holds nothing company-specific: no real project names, people, tickets or figures.
- ai-playbook-legacy (an earlier, larger repository by the same author, v0.25.0) is not adopted. About 70% of it is code-only, it needs Python 3.11 or later, and its hook layer could fail silently or lock a session out. Machinery nobody used, rules marked "enforced" that checked nothing, and changes that needed consumers to act first all hurt it.
- So the rule here is lean: build a check only after something has broken in a way someone felt.
- Ideas recovered from ai-playbook-legacy and rewritten in our own words: independent roles and "an empty layer is not a clean layer", goal to criteria to steps traceability, open questions first, re-planning as a new revision, approval as recorded state, verification with fresh evidence, stop after two reworks, a subagent brief with a Deviations section.

## Sources

- The ai-playbook-legacy repository, reviewed 2026-11-26 and 2026-12-02.
- A lesson of 2026-11-29 in a knowledge-base repository: tooling built before there was content was removed on request.
