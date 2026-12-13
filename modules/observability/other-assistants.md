# Heartbeat for other assistants: design only

**State: not built, not tested.** Only Claude Code is used today ([D12](../../decisions/d12-heartbeat-asked-at-install.md)). Build an adapter only when someone actually uses that assistant, and test it the way [../../tests/heartbeat-test.md](../../tests/heartbeat-test.md) tested Claude Code.

The method itself (router, indexes, procedures) needs no adapter: it is plain files read by the model. Only the heartbeat hook and any gate hook depend on the assistant.

## Gemini CLI and Antigravity CLI

Antigravity CLI (`agy`) is Google's successor to Gemini CLI, not a rename ([announcement](https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/), 2026-05-19). On 2026-06-18 Gemini CLI stopped serving free individual use and Google AI Pro and Ultra. It stays for Code Assist Standard and Enterprise licences and for paid API keys. Both products shipped releases on 2026-12-08 and 2026-12-09, so a host may meet either one depending on how its users are licensed.

| Item | Gemini CLI | Antigravity CLI |
|---|---|---|
| Reads AGENTS.md | Only after `{"context":{"fileName":["AGENTS.md","GEMINI.md"]}}` in `.gemini/settings.json` | Yes, natively (GEMINI.md also read) |
| Size limits | None stated | 24,000 bytes per file; always-on rules share a 20,000-token budget, and large files are demoted to a pointer line |
| Hook file | `.gemini/settings.json` | `.agents/hooks.json` |
| Session-start event | `SessionStart`; stdin has `session_id` and `source` | `SessionStart`; stdin has `conversationId`, not `session_id` |
| Text into context | JSON only: `{"hookSpecificOutput":{"additionalContext":"..."}}` and no other plain text on stdout | JSON: `{"injectSteps":[{"systemMessage":{"systemMessage":"..."}}]}` (shape taken from a forum bug report) |
| Failing hook | Exit 0 parsed; other codes are a warning; never blocks startup | Not documented |
| Trust | A changed or new project hook is fingerprinted and warned about | Not documented |
| Pre-tool block | `BeforeTool`, regex matcher, MCP tools named `mcp_<server>_<tool>`, `{"decision":"deny","reason":"..."}` or exit 2 | `PreToolUse`, matcher such as `call_mcp_tool\|mcp_.*`, decision `deny` (no example on the page) |

## What the adapter would be

Both products pass JSON on stdin, and `heartbeat.sh` ignores stdin when it cannot parse it. So the adapter is a one-line wrapper that turns the script's text line into each product's JSON. Untested sketches:

- Gemini CLI: `sh -c 'printf "{\"hookSpecificOutput\":{\"additionalContext\":\"%s\"}}\n" "$(sh .ai-playbook/modules/observability/heartbeat.sh session-start)"'`
- Antigravity CLI: `sh -c 'printf "{\"injectSteps\":[{\"systemMessage\":{\"systemMessage\":\"%s\"}}]}\n" "$(sh .ai-playbook/modules/observability/heartbeat.sh session-start)"'`

Things to change or check first:

1. The script reads `session_id` and `source` from stdin. Antigravity calls the first `conversationId` and has no `source`, so the script needs a second pattern.
2. The script prints two lines when the method is missing. In JSON output the text must stay on one line and must not contain `"` or `\`, or be escaped.
3. Neither page says whether `command` runs through a shell, so the wrapper starts with `sh -c`.
4. The router line that tells the agent to report a missing health line still works, because it relies only on the line being absent.
5. Test all three cases again: working, empty submodule, wrong hook path. Antigravity's behavior on a failing or missing hook is undocumented, so that case must be run, not assumed.
6. For a gate hook, deny formats differ by product. A Copilot hook that crashes blocks the write; the others do not say.

## Sources

Listed in [D12](../../decisions/d12-heartbeat-asked-at-install.md). The Gemini hooks pages date from April 2026 and may be outdated. The Antigravity hook schema was reconstructed from the page, and the output shape comes from a forum post, so check both against the live page before building.
