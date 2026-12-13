# D15. Outside systems are recorded per project, and the method has the only process rules

**Status:** decided by the owner on 2026-12-12. Written, not yet tested in a session.

## Decision

- The method assumes no outside system. Each project lists the ones it uses in the "Outside systems" table of its `PROJECT.md`, with a decision of `use`, `none` or `undecided`.
- The answer is asked at install, with a "Skip for now" option, and again at the first step that needs the system if there is no row or the row is `undecided`. It can be changed on request. It never expires.
- The agent trusts the row. If the way it names is not available when the agent tries it, the agent says so and asks.
- When a system is recorded as `none`, the project works without it: plans leave out the steps that need it.
- The optional gate hook exists only for systems whose row gives write access.
- There is one rulebook for process. The host keeps its content rules (language, citations, file names, sensitivity labels). A host copy of a process rule is deleted and points to [../rules.md](../rules.md). The sentence "the host's rules win where stricter" was removed. A "no secrets" rule was added as rule 7.

## Why

- Not every project has Jira or any other system. A method that assumes one fails on the first project without it, and a method that guesses how to reach a system can reach the wrong one.
- A recorded decision turns a question asked every time into a fact checked every time. The owner asked for it to be recorded in the project and checked before moving on.
- Two rulebooks drift apart. In the first host the Jira "yes for each action" rule existed twice with different strength. One owner of each kind of rule removes that.
- The guided questions ask for connection details, so the method must say never to record a credential, only where it is kept.

## Sources

- Owner decision, 2026-12-12, in the conversation: asked at install with skip, then checked at need; trust the record; no expiry; the gate hook only when the system exists; one rulebook; a "no secrets" rule.
- Files of the first host that held a second copy of process rules: its agent instructions and its conventions (read 2026-12-12). They are changed only with the owner's yes when the method is adopted there.
- Text: [../contracts/outside-systems.md](../contracts/outside-systems.md), [../rules.md](../rules.md) rules 5 and 7, router line 4 ([../router/ROUTER.md](../router/ROUTER.md)), [../INSTALL.md](../INSTALL.md) step 6.
