# Total Recall — Installation

## What This Does
Automatically archives every conversation from every agent into searchable markdown files. 
Every word, every agent, timestamped. Searchable forever.

## Quick Setup (3 steps)

### Step 1: Copy the skill
Copy the `session-archive` folder (with SKILL.md) to:
```
~/.openclaw/skills/session-archive/
```

### Step 2: Copy the script
Copy `session-archiver.py` to your workspace:
```
~/.openclaw/workspace/tools/session-archiver.py
```

### Step 3: Add to heartbeat
Add this to your `HEARTBEAT.md`:
```
# MODULE: TOTAL RECALL (Session Archiver)
# Status: Active
# Purpose: Archive full conversation transcripts from all agents
trigger: "Every heartbeat"
actions:
  - "Run: python3 tools/session-archiver.py"
```

## Backlog (Get All History)

To archive ALL existing conversations (not just new ones):
```
python3 ~/.openclaw/workspace/tools/session-archiver.py --backlog
```

This processes every session file on disk. Run once after install.

## How It Works

- Auto-discovers all your agents (no configuration needed)
- Archives appear in: `history/sessions/<agent>/<channel>-<date>.md`
- Runs every heartbeat, only captures new messages (idempotent)
- State tracked in: `history/sessions/.archiver-state.json`

## Search Your Archives

Find a topic across all agents:
```
grep -ri "keyword" history/sessions/
```

Read a specific day:
```
cat history/sessions/kai/telegram-2026-03-21.md
```

Find what was said at a specific time:
```
grep "14:30" history/sessions/kai/telegram-2026-03-21.md
```

## Storage

Pure text files. A full day of heavy conversation is ~1-2MB.
A full year is ~400-500MB. Your machine won't even notice.
