#!/usr/bin/env python3
"""
Total Recall — Session Archiver for OpenClaw
Auto-discovers all agents and archives every conversation to searchable markdown files.
Run with --backlog to process all historical sessions, or without flags for incremental updates.

Output: <workspace>/history/sessions/<agent>/<channel>-<date>.md
State:  <workspace>/history/sessions/.archiver-state.json
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path


def find_openclaw_dirs():
    """Auto-detect OpenClaw agents directory and workspace."""
    home = Path.home()
    
    # Standard OpenClaw paths
    agents_dir = home / ".openclaw" / "agents"
    workspace = home / ".openclaw" / "workspace"
    
    if not agents_dir.exists():
        # Try to find it
        for candidate in [
            home / ".openclaw" / "agents",
            home / ".config" / "openclaw" / "agents",
        ]:
            if candidate.exists():
                agents_dir = candidate
                break
    
    if not workspace.exists():
        workspace = home / ".openclaw" / "workspace"
        workspace.mkdir(parents=True, exist_ok=True)
    
    return str(agents_dir), str(workspace)


def discover_agents(agents_dir):
    """Auto-discover all agents with session files."""
    agents = []
    
    if not os.path.isdir(agents_dir):
        print(f"  Agents directory not found: {agents_dir}")
        return agents
    
    for agent_name in sorted(os.listdir(agents_dir)):
        sessions_dir = os.path.join(agents_dir, agent_name, "sessions")
        if not os.path.isdir(sessions_dir):
            continue
        
        # Check for active session files
        has_sessions = False
        for f in os.listdir(sessions_dir):
            if f.endswith(".jsonl") and ".deleted" not in f and ".reset" not in f:
                has_sessions = True
                break
        
        if has_sessions:
            # Determine channel label based on agent name
            if agent_name == "main":
                folder = _guess_main_agent_name(agents_dir)
                channel = "telegram"
            elif agent_name.startswith("eyes-"):
                # eyes-kai -> folder=kai, channel=eyes
                base = agent_name[5:]  # remove "eyes-"
                folder = base
                channel = "eyes"
            else:
                folder = agent_name
                channel = "discord"
            
            agents.append({
                "dir": agent_name,
                "folder": folder,
                "channel": channel,
                "label": _agent_display_name(agent_name),
            })
    
    return agents


def _guess_main_agent_name(agents_dir):
    """Try to figure out the main agent's name from config or default to 'main'."""
    # Check if there's a config with agent name
    config_path = os.path.join(os.path.dirname(agents_dir), "config.yaml")
    if os.path.exists(config_path):
        try:
            with open(config_path) as f:
                for line in f:
                    if "name:" in line.lower() and "agent" not in line.lower():
                        name = line.split(":")[-1].strip().strip('"').strip("'").lower()
                        if name and len(name) < 20:
                            return name
        except:
            pass
    return "main"


def _agent_display_name(agent_dir):
    """Convert agent directory name to display label."""
    name_map = {
        "main": "Assistant",
    }
    if agent_dir in name_map:
        return name_map[agent_dir]
    # eyes-kai -> Kai, regular agent name -> capitalize
    if agent_dir.startswith("eyes-"):
        return agent_dir[5:].capitalize()
    return agent_dir.capitalize()


def find_session_files(agents_dir, agent_dir, backlog=False):
    """Find session files to process."""
    sessions_dir = os.path.join(agents_dir, agent_dir, "sessions")
    if not os.path.isdir(sessions_dir):
        return []
    
    candidates = []
    for f in os.listdir(sessions_dir):
        if f.endswith(".jsonl") and ".deleted" not in f and ".reset" not in f:
            full_path = os.path.join(sessions_dir, f)
            mtime = os.path.getmtime(full_path)
            candidates.append((mtime, full_path))
    
    if not candidates:
        return []
    
    candidates.sort()  # oldest first
    
    if backlog:
        return [path for _, path in candidates]
    else:
        # Just the most recent
        return [candidates[-1][1]]


def clean_user_text(text):
    """Strip metadata blocks from user messages for cleaner archives."""
    if "Sender (untrusted metadata)" not in text and "Conversation info (untrusted" not in text:
        return text
    
    lines = text.split("\n")
    clean = []
    skip = False
    for line in lines:
        if "```json" in line or "Sender (untrusted" in line or "Conversation info" in line:
            skip = True
        elif skip and "```" in line:
            skip = False
            continue
        elif not skip:
            clean.append(line)
    
    result = "\n".join(clean).strip()
    if result.startswith("[Telegram ") or result.startswith("[Discord "):
        bracket_end = result.find("]")
        if 0 < bracket_end < 200:
            result = result[bracket_end + 1:].strip()
    
    return result if result else text


def load_state(archive_dir):
    state_file = os.path.join(archive_dir, ".archiver-state.json")
    if os.path.exists(state_file):
        with open(state_file) as f:
            return json.load(f)
    return {}


def save_state(archive_dir, state):
    state_file = os.path.join(archive_dir, ".archiver-state.json")
    with open(state_file, "w") as f:
        json.dump(state, f, indent=2)


def archive_file(session_file, folder_name, channel_label, display_name, archive_dir, state):
    """Archive messages from a single JSONL file."""
    state_key = f"{folder_name}:{channel_label}:{os.path.basename(session_file)}"
    last_line = state.get(f"{state_key}:line", 0)
    last_ts = state.get(f"{state_key}:ts", 0)
    
    folder_path = os.path.join(archive_dir, folder_name)
    os.makedirs(folder_path, exist_ok=True)
    
    new_entries = []
    current_line = 0
    max_ts = last_ts
    
    try:
        with open(session_file) as f:
            for line in f:
                current_line += 1
                if current_line <= last_line:
                    continue
                
                line = line.strip()
                if not line:
                    continue
                
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue
                
                if entry.get("type") != "message":
                    continue
                
                msg = entry.get("message", {})
                ts = msg.get("timestamp", 0)
                
                if ts <= last_ts:
                    continue
                
                role = msg.get("role", "unknown")
                content_parts = msg.get("content", [])
                
                texts = []
                for part in content_parts:
                    if isinstance(part, dict):
                        if part.get("type") == "text":
                            t = part.get("text", "").strip()
                            if (t and t != "NO_REPLY"
                                and t != "HEARTBEAT_OK"
                                and not t.startswith("[Internal")):
                                texts.append(t)
                    elif isinstance(part, str):
                        part = part.strip()
                        if part and part != "NO_REPLY" and part != "HEARTBEAT_OK":
                            texts.append(part)
                
                if not texts:
                    continue
                
                try:
                    dt = datetime.fromtimestamp(ts / 1000)
                    time_str = dt.strftime("%H:%M:%S")
                    date_str = dt.strftime("%Y-%m-%d")
                except (OSError, ValueError):
                    time_str = "??:??:??"
                    date_str = datetime.now().strftime("%Y-%m-%d")
                
                if role == "user":
                    label = "User"
                    text = clean_user_text(" ".join(texts))
                elif role == "assistant":
                    label = display_name
                    text = " ".join(texts)
                else:
                    label = role.title()
                    text = " ".join(texts)
                
                if not text.strip():
                    continue
                
                if len(text) > 10000:
                    text = text[:10000] + "\n... [truncated]"
                
                new_entries.append({
                    "time": time_str,
                    "date": date_str,
                    "ts": ts,
                    "label": label,
                    "text": text,
                })
                
                if ts > max_ts:
                    max_ts = ts
    
    except Exception as e:
        print(f"  Error reading {session_file}: {e}")
        return 0
    
    if new_entries:
        by_date = {}
        for e in new_entries:
            d = e["date"]
            if d not in by_date:
                by_date[d] = []
            by_date[d].append(e)
        
        total_written = 0
        for date, entries in by_date.items():
            date_file = os.path.join(folder_path, f"{channel_label}-{date}.md")
            if not os.path.exists(date_file):
                with open(date_file, "w") as f:
                    f.write(f"# {display_name} — {channel_label} — {date}\n\n")
            
            with open(date_file, "a") as f:
                for e in entries:
                    f.write(f"[{e['time']}] **{e['label']}**: {e['text']}\n\n")
                    total_written += 1
        
        state[f"{state_key}:line"] = current_line
        state[f"{state_key}:ts"] = max_ts
        return total_written
    else:
        state[f"{state_key}:line"] = current_line
        return 0


def main():
    backlog = "--backlog" in sys.argv
    
    agents_dir, workspace = find_openclaw_dirs()
    archive_dir = os.path.join(workspace, "history", "sessions")
    os.makedirs(archive_dir, exist_ok=True)
    
    today = datetime.now().strftime("%Y-%m-%d")
    mode = "BACKLOG (all files)" if backlog else today
    print(f"[Total Recall] {mode}")
    
    # Auto-discover agents
    agents = discover_agents(agents_dir)
    if not agents:
        print("  No agents found. Check your OpenClaw installation.")
        return
    
    print(f"  Found {len(agents)} agents: {', '.join(a['folder'] + '/' + a['channel'] for a in agents)}")
    
    state = load_state(archive_dir)
    total = 0
    
    for agent in agents:
        session_files = find_session_files(agents_dir, agent["dir"], backlog=backlog)
        for sf in session_files:
            try:
                count = archive_file(
                    sf, agent["folder"], agent["channel"],
                    agent["label"], archive_dir, state
                )
                if count > 0:
                    print(f"  {agent['folder']}/{agent['channel']}: {count} entries")
                total += count
            except Exception as e:
                print(f"  Error {agent['folder']}/{agent['channel']}: {e}")
    
    save_state(archive_dir, state)
    
    if total > 0:
        print(f"[Total Recall] {total} entries archived.")
    else:
        print("[Total Recall] No new entries.")


if __name__ == "__main__":
    main()
