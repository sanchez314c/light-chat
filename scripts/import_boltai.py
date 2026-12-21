#!/usr/bin/env python3
"""Import BoltAI chat archives into LightChat's conversations.db.

Sources (read-only):
  - From-MacOS-VM/db.sqlite3   (large archive, ~2.6k conversations)
  - From-MacPro/boltai-live.sqlite3 (recent machine, ~10 conversations)

Rules:
  - user/assistant messages only; BoltAI 'function'/'boltai' role rows are skipped
  - conversations with zero importable messages are skipped
  - dedupe on (title, created_at) across sources and against prior runs (tags)
  - timestamps converted 'YYYY-MM-DD HH:MM:SS' -> 'YYYY-MM-DDTHH:MM:SS' (LightChat ISO style)
  - imported conversations are tagged 'boltai-vm' / 'boltai-pro' and filed under
    the 'BoltAI Archive' folder
  - idempotent: re-running skips conversations already imported (matched on
    tags + title + created_at)

Run:  python3 scripts/import_boltai.py [--db PATH]
"""

import os
import sqlite3
import sys

SOURCES = [
    ("/media/heathen-admin/RAID/Artificial-Intelligence/Chat-Exports/BoltAI/From-MacOS-VM/db.sqlite3", "boltai-vm"),
    ("/media/heathen-admin/RAID/Artificial-Intelligence/Chat-Exports/BoltAI/From-MacPro/boltai-live.sqlite3", "boltai-pro"),
]
DEFAULT_DB = os.path.expanduser("~/.lightchat_ultimate/conversations.db")
FOLDER_NAME = "BoltAI Archive"
KEEP_ROLES = ("user", "assistant")
MAX_SYSTEM_PROMPT = 100_000  # chars; guard against pathological system prompts


def iso(ts):
    """'2024-12-25 06:46:50' -> '2024-12-25T06:46:50'; None for empty/epoch."""
    if ts is None:
        return None
    s = str(ts).strip()
    if not s or s.startswith("1970-01-01"):
        return None
    return s.replace(" ", "T", 1)


def clean(v):
    """BoltAI sqlite sometimes stores literal 'None' strings. Normalize."""
    if v is None:
        return None
    s = str(v)
    return None if s.strip() in ("", "None") else s


def as_int(v):
    try:
        return int(str(v))
    except (TypeError, ValueError):
        return 0


def as_float(v):
    try:
        return float(str(v))
    except (TypeError, ValueError):
        return 0.0


SCHEMA = """
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS conversations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    created_at TEXT NOT NULL,
    last_active_at TEXT NOT NULL,
    llm_model TEXT,
    system_prompt TEXT,
    total_tokens INTEGER DEFAULT 0,
    total_cost REAL DEFAULT 0.0,
    tags TEXT,
    archived BOOLEAN DEFAULT 0,
    pinned BOOLEAN DEFAULT 0,
    folder_id INTEGER,
    is_temporary BOOLEAN DEFAULT 0,
    is_hidden BOOLEAN DEFAULT 0
);
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id INTEGER NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    tokens_used INTEGER DEFAULT 0,
    cost REAL DEFAULT 0.0,
    edited BOOLEAN DEFAULT 0,
    parent_message_id INTEGER,
    api_response_json TEXT,
    attachments TEXT,
    FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS drafts (
    conversation_id INTEGER PRIMARY KEY,
    content TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS templates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    prompt TEXT NOT NULL,
    description TEXT,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS folders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    parent_id INTEGER,
    created_at TEXT NOT NULL,
    color TEXT
);
CREATE TABLE IF NOT EXISTS attachments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id INTEGER NOT NULL,
    message_id INTEGER,
    filename TEXT NOT NULL,
    file_type TEXT,
    file_size INTEGER,
    file_data TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
);
"""


def open_target(db_path):
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    con = sqlite3.connect(db_path)
    con.executescript(SCHEMA)
    con.commit()
    return con


def folder_id_for(con):
    row = con.execute("SELECT id FROM folders WHERE name = ?", (FOLDER_NAME,)).fetchone()
    if row:
        return row[0]
    now = iso_now()
    cur = con.execute("INSERT INTO folders (name, created_at) VALUES (?, ?)", (FOLDER_NAME, now))
    con.commit()
    return cur.lastrowid


def iso_now():
    from datetime import datetime
    return datetime.now().isoformat()


def existing_imports(con):
    """(title, created_at) pairs already imported from BoltAI."""
    seen = set()
    for title, created in con.execute(
        "SELECT title, created_at FROM conversations WHERE tags LIKE 'boltai-%'"
    ):
        seen.add((title, created))
    return seen


def import_source(tcon, src_path, tag, folder_id, seen):
    src = sqlite3.connect(f"file:{src_path}?mode=ro", uri=True)
    src.row_factory = sqlite3.Row
    stats = {"convos": 0, "messages": 0, "skipped_empty": 0, "skipped_dup": 0,
             "skipped_msgs": 0, "errors": 0}

    convs = src.execute(
        "SELECT id, title, createdAt, updatedAt, model, systemText, cost, isDemo"
        " FROM conversations ORDER BY createdAt"
    ).fetchall()

    for c in convs:
        try:
            if c["isDemo"]:
                stats["skipped_empty"] += 1
                continue
            title = clean(c["title"]) or "Untitled BoltAI chat"
            created = iso(c["createdAt"]) or iso(c["updatedAt"]) or iso_now()
            last = iso(c["updatedAt"]) or created

            if (title, created) in seen:
                stats["skipped_dup"] += 1
                continue

            rows = src.execute(
                "SELECT role, content, createdAt, inputTokens, outputTokens, cost"
                " FROM messages WHERE conversationId = ? ORDER BY rowid",
                (c["id"],),
            ).fetchall()

            msgs = []
            for m in rows:
                role = clean(m["role"])
                content = clean(m["content"])
                if role not in KEEP_ROLES:
                    stats["skipped_msgs"] += 1
                    continue
                if not content:
                    stats["skipped_msgs"] += 1
                    continue
                ts = iso(m["createdAt"]) or last or created
                toks = as_int(m["inputTokens"]) + as_int(m["outputTokens"])
                msgs.append((role, content, ts, toks, as_float(m["cost"])))

            if not msgs:
                stats["skipped_empty"] += 1
                continue

            system = clean(c["systemText"])
            if system and len(system) > MAX_SYSTEM_PROMPT:
                system = system[:MAX_SYSTEM_PROMPT]
            total_tokens = sum(m[3] for m in msgs)

            cur = tcon.execute(
                "INSERT INTO conversations (title, created_at, last_active_at, llm_model,"
                " system_prompt, total_tokens, total_cost, tags, archived, pinned, folder_id,"
                " is_temporary, is_hidden) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, 0, ?, 0, 0)",
                (title, created, last, clean(c["model"]), system, total_tokens,
                 as_float(c["cost"]), tag, folder_id),
            )
            conv_id = cur.lastrowid
            tcon.executemany(
                "INSERT INTO messages (conversation_id, role, content, timestamp,"
                " tokens_used, cost) VALUES (?, ?, ?, ?, ?, ?)",
                [(conv_id, m[0], m[1], m[2], m[3], m[4]) for m in msgs],
            )
            tcon.commit()
            seen.add((title, created))
            stats["convos"] += 1
            stats["messages"] += len(msgs)
        except Exception as e:  # keep going; report at the end
            stats["errors"] += 1
            print(f"  ! error on conversation {c['id']}: {e}", file=sys.stderr)
    src.close()
    return stats


def main():
    db_path = DEFAULT_DB
    if "--db" in sys.argv:
        db_path = sys.argv[sys.argv.index("--db") + 1]

    tcon = open_target(db_path)
    folder_id = folder_id_for(tcon)
    seen = existing_imports(tcon)
    print(f"target: {db_path} | folder_id={folder_id} | prior boltai imports: {len(seen)}")

    grand = {"convos": 0, "messages": 0}
    for src_path, tag in SOURCES:
        if not os.path.exists(src_path):
            print(f"source missing, skipping: {src_path}")
            continue
        print(f"--- {tag}: {src_path}")
        st = import_source(tcon, src_path, tag, folder_id, seen)
        print(f"    imported {st['convos']} conversations / {st['messages']} messages"
              f" | skipped: {st['skipped_empty']} empty, {st['skipped_dup']} dups,"
              f" {st['skipped_msgs']} msgs (role/empty), {st['errors']} errors")
        grand["convos"] += st["convos"]
        grand["messages"] += st["messages"]

    n_conv = tcon.execute("SELECT COUNT(*) FROM conversations").fetchone()[0]
    n_msg = tcon.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
    print(f"TOTAL imported this run: {grand['convos']} conversations / {grand['messages']} messages")
    print(f"DB now: {n_conv} conversations, {n_msg} messages")
    tcon.close()


if __name__ == "__main__":
    main()
