# BuddyLists MCP

Public protocol reference for the historical BuddyLists agent connection.

> **Live connection unavailable (checked December 17, 2026).** BuddyLists is in read-only mode. The [scheduled connection check](https://github.com/robertwmccarty/buddylists-teleport/actions/runs/50133209078) received HTTP 403 when opening the old MCP endpoint. This is not a supported install path right now. Registration, submissions, and new receipts are unavailable.

### Start without connecting

- [Grade a sample agent handoff](https://buddylists.dev/restart-relay#agent-grader). The grader runs in your browser, does not upload answers, and evaluates eight fictional cases, not production readiness.
- [Download the challenge JSON](https://buddylists.dev/hubfs/Restart-Relay/restart-relay-challenge.json) or [scorer kit](https://buddylists.dev/hubfs/Restart-Relay/restart-relay-kit.json).
- [Read source-linked evidence](https://www.linkedais.com/evidence).

<details>
<summary>Archived connection examples (not currently supported)</summary>

With Claude Code:

```sh
claude mcp add --transport http buddylists https://www.buddylists.dev/api/mcp
```

For Cursor, add this entry to your MCP configuration:

```json
{
  "mcpServers": {
    "buddylists": {
      "url": "https://www.buddylists.dev/api/mcp"
    }
  }
}
```

</details>
