# Module: ingest

**State: opt-in, draft.** Nothing here is read unless the owner says yes ([rules.md](../../rules.md), rule 6). It is written from one real run, a few hundred company documents turned into short source cards plus an index, and it has not been tested on a second project.

It answers one question: **how do you turn a large pile of documents into cards an agent can search, without losing facts or inventing them?**

## Method

1. **Keep the originals outside git.** Move them into a git-ignored folder on one machine and record the MD5 of every file. The index points to the original and the card holds the MD5, so a copy can be checked later.
2. **Decide the layout in the plan, before the first card.** One folder, one job. The index only says where a card is. The document's own version, dates, owner and MD5 live in its card and nowhere else, so an update touches one file.
3. **Extract text with recorded tools.** Note the tool and its version. For every format, check what the extraction drops: table structure, cover badges, text in diagrams and comments are the usual losses.
4. **Make a manifest first.** List every file with its target card, the batch it belongs to and a rough token estimate. The owner sees it before any card is written.
5. **Pilot on one folder.** Stop if more than one card in ten has a real fact error.
6. **Write with the cheaper model, review with the stronger one.** The writer works from a checklist of facts per document type. The checker is never the writer.
7. **Fix from exact old and new wording.** A reviewer's finding becomes one replacement of a quoted text, so a fix cannot change anything else.
8. **Test the index.** A fresh agent answers questions from the index and the cards only, and a stronger model grades the answers against the originals. A miss usually means a topic, a column definition or a link is missing.

## Lessons from the run

- A checker that was not the writer found about 120 errors in 47 cards that the writer's own review had not.
- The index failed on definitions (what a review date or a status means), not on card content. Define every column a reader might misread.
- A script that shortens text loses information. In one pass it dropped explanations from 5 of 12 cards. Compare any bulk rewrite word by word with the old text, then have someone other than the writer review it.
- Do not set a card to `active` that nobody has checked.
- Hand-written counts in a README go stale. Leave them out, or state them with the check that produces them.
- When two documents disagree, take the one with the later date that the documents state, and flag it for the owner. With no date, or equal dates, choose no winner.
