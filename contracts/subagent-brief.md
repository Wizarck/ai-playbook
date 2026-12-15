# Subagent and cold-reader brief

A subagent knows only what the brief says. The same shape serves a step executor and a cold reader.

## Brief shape

1. **Target:** the file or step to work on, by path and version. For a cold reader, only the draft.
2. **Purpose:** what the result will be used for and who reads it.
3. **Settled decisions:** what is already decided and must not be reopened. For a cold reader, leave out earlier findings so the reader stays cold.
4. **Method:** how to work, in a few lines. Include the rules from [rules.md](../rules.md) in words; do not assume the subagent has them.
5. **Return shape:** the format of the answer, ending with the two mandatory sections below.
6. **Model:** the cheapest model that can do the work, for bulk or mechanical steps such as extraction, drafting, searching and listing; a stronger model for review, never a weaker one than the writer. The plan names the role, and the run names the model, because model names age quickly. Widen the review sample when the checked error rate is high.

## Mandatory sections in every return

- **Not read or not verified:** every file, source or check the subagent did not cover. An empty section means nobody looked, so the orchestrator asks again rather than treating it as clean.
- **Deviations:** every place the work differs from the brief, and why. "None" is allowed only if the subagent says it checked.

## Handling the return

- The return is a proposal. Only the owner changes the goal or the plan.
- The orchestrator passes on the "not read or not verified" list to the owner.
- Output inherits the sensitivity label of the project it was produced for.
