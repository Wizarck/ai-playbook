# D13. Budgets for tools and context

**Status:** written 2026-12-09 at the owner's request, after a research pass. The numeric ranges are **inference from vendor guidance**, not a measurement.

## Decision

- **Always-loaded text** is the router only, at most 10 lines ([D02](d02-router-and-submodule.md)). The vendor's own ceiling is about 200 lines per instruction file, so there is a wide margin.
- **ai-playbook ships no MCP server and no tool of its own.** Tools come from the host project.
- **A host keeps about 10 to 20 tools loaded up front** and scopes or defers the rest. Before adding an MCP server, check what it costs at session start (`/context` in Claude Code).
- **Anything that must hold every time is a hook, not prose** ([D07](d07-narrow-hooks.md)). Everything else is a file read on demand.
- **Keep an INDEX at most one hop from the file it points to** where possible. Chains deeper than that may be read only in part.
- No cap on skills, subagents or hooks is set, because no source gives a measured one. The rule stays "add only after something went wrong" ([D01](d01-own-repository.md)).

## Why

Tool definitions are re-sent on every request, so cost grows with the number of tools and with the size of their results, not only with the count. Vendors converge on keeping the up-front set small and deferring the rest, but their numbers differ (30 to 50, under 20, 20 to 30), and no study after 2026-06-02 measures accuracy against tool count for current models. A lean setup is the safe reading.

## Sources (all recheck by 2027-03-09)

Tool count and cost:
- Anthropic, tool search: platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool. Selection degrades past 30 to 50 tools; use search from 10 tools or 10k tokens; keep 3 to 5 tools always loaded. Vendor documentation, undated.
- OpenAI, function calling: developers.openai.com/api/docs/guides/function-calling. Under 20 functions up front, under 10 per namespace. Vendor, undated.
- Google, function calling: aistudio.google.com/docs/function-calling. Consider retrieval at 20 to 30 tools. Vendor, undated.
- GitHub Copilot CLI tool search: docs.github.com/en/copilot/concepts/agents/copilot-cli/tool-search. Turns on at about 30 tools. Vendor, undated.
- Claude Code, MCP: code.claude.com/docs/en/mcp.md. MCP tools are deferred by default. Vendor, undated.
- OpenRouter, 2026-11-11: openrouter.ai/blog/insights/mcp-vs-cli-vs-skills. A GitHub MCP server with 46 tools cost 59,417 tokens on one task with one model; 2 scoped tools cost 23,228. Deferral saved tokens on one model and cost more on another. One task, three-run medians. Not run by a tool vendor.
- arXiv 2605.24660 (v2 2026-06-07) and arXiv 2610.21267 (2026-10-15, abstract only): a short, adaptive tool list improved selection and cut tokens.

Instruction size and loading:
- Claude Code memory and best practices: code.claude.com/docs/en/memory and /best-practices. Under 200 lines per file; rules that must always hold belong in hooks. Vendor, undated.
- Anthropic skills best practices: platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices. References should be one level deep. Vendor, undated.
- claude.dev blog, 2026-07-24, "The new rules of context engineering for Claude 5 generation models". Vendor-published; no eval data given.
- arXiv 2607.27250 (2026-07-28): an always-loaded AGENTS.md, an on-demand wiki and no context file gave the same correctness; 15 to 17 tasks, so underpowered.
- SkillsBench v4, arXiv 2602.12670 (2026-06-14): 2 to 3 compact skills helped more than 4 or more or comprehensive ones.
- A report on heavy against minimal harnesses (yage.ai, 2026-11-09) is a secondary source and was not checked against the originals. Treat as a signal only.

Dismissed as older than the window: Anthropic's "Advanced tool use" and "Writing tools for agents" posts, the Vercel AGENTS.md eval, arXiv 2602.11988, and the 2025 tool-selection benchmarks.

## Not known

No controlled study of success against tool count for current models, and none of how reliably an agent follows an index-to-index chain. Our own chain (router, INDEX, procedure) worked in a small test ([../tests/router-test.md](../tests/router-test.md)).
