# Session Archive — Total Recall for Agents

Search and read full conversation transcripts from any agent's sessions. Use when Tony says "go look at what we talked about," "get caught up on what Kai discussed," "check the history," "read the session archive," "what did we talk about on [date]," or any request to recall past conversations across agents and channels.

## Location

All archives live in: `history/sessions/`

## Folder Structure

```
history/sessions/
  kai/
    telegram-YYYY-MM-DD.md    ← Kai's Telegram conversations with Tony
    eyes-YYYY-MM-DD.md        ← Kai's Eyes of Kai voice sessions
    discord-YYYY-MM-DD.md     ← Kai's Discord messages
  cruz/
    eyes-YYYY-MM-DD.md        ← Cruz's Eyes of Kai sessions
    discord-YYYY-MM-DD.md     ← Cruz's Discord messages
  donnie/
    eyes-YYYY-MM-DD.md        ← Donnie's Eyes of Kai sessions
    discord-YYYY-MM-DD.md     ← Donnie's Discord messages
  maya/discord-YYYY-MM-DD.md
  jada/discord-YYYY-MM-DD.md
  dex/discord-YYYY-MM-DD.md
  omar/discord-YYYY-MM-DD.md
  sage/discord-YYYY-MM-DD.md
```

## How to Search

### Find a specific topic
```bash
grep -ri "deepgram" history/sessions/kai/
grep -ri "SolePlay discount" history/sessions/sage/
```

### Read a specific session
```bash
cat history/sessions/kai/telegram-2026-03-21.md
cat history/sessions/cruz/eyes-2026-03-21.md
```

### Find what was discussed at a specific time
```bash
grep "14:3" history/sessions/kai/telegram-2026-03-21.md
```

### Search across ALL agents
```bash
grep -ri "pistol brace" history/sessions/
```

## File Format

Each file is plain Markdown with timestamped entries:

```
# Kai — telegram — 2026-03-21

[04:06:39] **Tony**: yes

[04:06:42] **Kai**: What's the "yes" to? I don't have context...

[14:30:12] **Tony**: can you check the Deepgram usage?

[14:30:45] **Kai**: Sure. Total spend is $31.93 over 4 days...
```

## When to Use This

1. **Tony says "we talked about X"** → Search the archive for X
2. **Tony says "get caught up on what [Agent] discussed"** → Read that agent's recent files
3. **Tony says "what happened between [time] and [time]"** → Read the archive file for that date, filter by timestamp
4. **You need context from another agent's conversation** → Read their folder
5. **Session was compacted and you lost context** → Read today's archive to recover

## Rules

- Archives are **read-only references**. Never modify them.
- Archives are **NOT loaded into context** automatically. Only read when needed.
- Every agent can read **any** agent's folder. Cross-agent access is expected.
- Archives are updated every heartbeat by `tools/session-archiver.py`.
- Metadata blocks (sender info, JSON headers) are stripped for readability.

## Archiver Script

`tools/session-archiver.py` — runs every heartbeat, reads JSONL session files directly, appends new messages. State tracked in `history/sessions/.archiver-state.json`.
