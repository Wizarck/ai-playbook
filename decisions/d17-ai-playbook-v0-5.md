# D17. The method is named ai-playbook, versioned 0.5.0 and published

**Status:** decided by the owner on 2026-12-13. The local work and a full read of every file are done. The owner approved the publishing steps on 2026-12-13.

## Decision

- The method, first called `ai-method`, is renamed `ai-playbook`. Every name changes: the repository, the `.ai-playbook/` folder in a host, the `.ai-playbook-state/` folder, the router markers and the health line.
- The first version is **0.5.0**, not 1.0, because large parts are untested (see the table in [../README.md](../README.md)).
- The earlier project of the same name (v0.25.x, a much larger framework) is retired. It is renamed `ai-playbook-legacy` on GitHub and archived there, with a deprecation notice that points to this repository. There is no migration path. Moving each project that uses the old one is the owner's job.
- This repository is published as **public**, with a fresh history of one commit, under the MIT licence, which the earlier project also used. Everything before the first public commit stays in a local branch that is never pushed.
- Nothing company-specific stays in the files. Examples refer to "a host" or "a knowledge-base repository".
- The order is: prepare everything locally, check it, then publish. Publishing needs a separate explicit yes.

## Why

- A second project called ai-playbook would confuse everyone. One name, with the old one archived under a clear name, avoids that.
- A public repository lets other people use the method. It also makes every file public and hard to retract, so a review of the files comes first.
- A fresh history avoids publishing early commits, which carry an author address and amended drafts.
- 0.5.0 says what is true: the method works in small runs and has not been through a real goal.

## Consequences

- Hosts that used the old name must repoint. A project that pins a commit of the old repository must change its submodule URL to `ai-playbook-legacy`, because the old name now belongs to this repository and does not hold those commits.
- [D08](d08-no-remote.md) no longer applies to this repository.
- The licence holder is the author, Arturo Ramirez, confirmed by the owner on 2026-12-13. The public commit uses the author's GitHub noreply address.
- The earlier research notes (a translated, dated survey of other frameworks) are not published. Their living conclusions are the decisions and the sources listed in each decision page. They stay in the author's local history.

## Sources

- Owner decision, 2026-12-13, in the conversation.
- The earlier repository, read 2026-12-13: public, MIT, version 0.25.1, described as consumed by git submodule.
