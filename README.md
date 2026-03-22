# Total Recall

**Full conversation archiver for OpenClaw agents.**

Every word. Every agent. Every channel. Timestamped and searchable forever.

## What It Does

Total Recall automatically archives every conversation from every OpenClaw agent into clean, organized markdown files. Not summaries. Not "important" notes. Everything — word for word.

```
history/sessions/
  kai/
    telegram-2026-03-21.md
    discord-2026-03-21.md
  cruz/
    discord-2026-03-18.md
  donnie/
    discord-2026-03-21.md
  ...
```

## Why

OpenClaw stores conversations in JSONL session files. When sessions compact or reset, context is lost. Your agent forgets what you talked about last week. You end up copy-pasting chat history to get it caught up.

Total Recall fixes that. It reads the raw session files and converts them into searchable, timestamped markdown — organized by agent and channel. One file per agent per day. Runs automatically on every heartbeat.

**Your agent never forgets again.**

## Quick Start

### 1. Install the skill
```bash
cp -r session-archive/ ~/.openclaw/skills/session-archive/
cp session-archiver.py ~/.openclaw/workspace/tools/
```

### 2. Add to your heartbeat
Add this to your `HEARTBEAT.md`:
```yaml
# MODULE: TOTAL RECALL
trigger: "Every heartbeat"
actions:
  - "Run: python3 tools/session-archiver.py"
```

### 3. Backlog existing conversations
```bash
python3 tools/session-archiver.py --backlog
```

That's it. Every heartbeat captures new messages. The backlog grabs everything already on disk.

## Search Your History

Find any topic across all agents:
```bash
grep -ri "keyword" history/sessions/
```

Read a specific day:
```bash
cat history/sessions/kai/telegram-2026-03-21.md
```

Find what was said at a specific time:
```bash
grep "14:30" history/sessions/kai/telegram-2026-03-21.md
```

## How It Works

- **Auto-discovers** all agents in `~/.openclaw/agents/`
- **Reads JSONL session files** directly (no API calls, no cloud services)
- **Idempotent** — only archives new messages, skips duplicates
- **Organized** — one folder per agent, one file per channel per day
- **Strips metadata** — removes JSON headers and untrusted metadata blocks
- **Cross-platform** — pure Python, works on macOS, Linux, and Windows

## Storage

Pure text files. A full day of heavy conversation is ~1-2MB. A full year is ~400-500MB. Your machine won't even notice.

## Archive Format

```markdown
# Kai — telegram — 2026-03-21

[04:06:39] **User**: yes

[04:06:42] **Kai**: What's the "yes" to? I don't have context...

[14:30:12] **User**: can you check the Deepgram usage?

[14:30:45] **Kai**: Sure. Total spend is $31.93 over 4 days...
```

## Memory vs Archive

| | Memory (MEMORY.md) | Total Recall |
|---|---|---|
| **What's stored** | Curated notes | Raw transcripts |
| **Who decides** | AI picks "important" | Everything captured |
| **Loaded on startup** | Yes (costs tokens) | No (searched on demand) |
| **Searchable** | By topic | By topic, time, agent, channel |
| **Exact words** | Summarized | Word for word |

You need both. Memory is the brain. Total Recall is the security cameras.

## Built By

Built by [Tony DeAngelo](https://youtube.com/@Tonyd2wild) and his AI agent Kai as part of the [2Wild Agency](https://twitter.com/2WildTech).

## License

MIT
