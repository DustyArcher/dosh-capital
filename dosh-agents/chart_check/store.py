"""Saves every chart check and its result, and builds the scorecard.

SQLite keeps this simple to run and test. On the real server the developer can
point the same table at Postgres. Screenshots are saved in a private folder
(never served to the web) and linked only by an id.
"""
from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS chart_checks (
    id            TEXT PRIMARY KEY,
    member_id     TEXT NOT NULL,
    created_at    TEXT NOT NULL,            -- ISO time, UTC
    status        TEXT NOT NULL,            -- plan, no_setup, unreadable, unknown_market, price_mismatch, bad_levels
    symbol        TEXT,
    timeframe     TEXT,
    direction     TEXT,                     -- Dusti's read: buy, sell, none
    entry REAL, stop REAL, target1 REAL, target2 REAL,
    dosh_direction TEXT,                    -- Dosh's own view: buy, sell, none, or NULL if he had none
    agree         INTEGER,                  -- 1 agree, 0 disagree, NULL if no comparison
    third_direction TEXT,                   -- partner AI (e.g. Trade AI) once connected
    risk_label    TEXT,                     -- PASS or BLOCK from the risk engine
    read_json     TEXT NOT NULL,            -- the full AI reading
    image_file    TEXT,                     -- private file name, never a public URL
    outcome       TEXT,                     -- target2, target1, stop, neither; NULL while open
    outcome_at    TEXT,
    scored_at     TEXT
);
CREATE INDEX IF NOT EXISTS chart_checks_member ON chart_checks (member_id, created_at);
CREATE INDEX IF NOT EXISTS chart_checks_open ON chart_checks (status, outcome);
"""


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class CheckStore:
    def __init__(self, db_path: str | Path = ":memory:", image_dir: str | Path | None = None):
        self.db = sqlite3.connect(str(db_path), check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)
        self.image_dir = Path(image_dir) if image_dir else None
        if self.image_dir:
            self.image_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------ writing

    def save_image(self, image: bytes, ext: str) -> str | None:
        if not self.image_dir:
            return None
        name = f"{uuid.uuid4().hex}.{ext}"
        (self.image_dir / name).write_bytes(image)
        return name

    def add(self, member_id: str, row: dict, created_at: datetime | None = None) -> str:
        cid = uuid.uuid4().hex
        created = (created_at or utcnow()).isoformat()
        cols = ["id", "member_id", "created_at", "status", "symbol", "timeframe", "direction",
                "entry", "stop", "target1", "target2", "dosh_direction", "agree", "third_direction",
                "risk_label", "read_json", "image_file"]
        vals = [cid, member_id, created] + [row.get(c) for c in cols[3:15]] + [
            json.dumps(row.get("read", {})), row.get("image_file")]
        self.db.execute(f"INSERT INTO chart_checks ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})", vals)
        self.db.commit()
        return cid

    def set_outcome(self, cid: str, outcome: str | None, outcome_at: datetime | None, scored_at: datetime) -> None:
        self.db.execute("UPDATE chart_checks SET outcome=?, outcome_at=?, scored_at=? WHERE id=?",
                        (outcome, outcome_at.isoformat() if outcome_at else None, scored_at.isoformat(), cid))
        self.db.commit()

    # ------------------------------------------------------------ reading

    def count_today(self, member_id: str, now: datetime | None = None) -> int:
        day = (now or utcnow()).date().isoformat()
        r = self.db.execute("SELECT COUNT(*) FROM chart_checks WHERE member_id=? AND substr(created_at,1,10)=?",
                            (member_id, day)).fetchone()
        return int(r[0])

    def open_plans(self) -> list[sqlite3.Row]:
        return self.db.execute(
            "SELECT * FROM chart_checks WHERE status='plan' AND outcome IS NULL ORDER BY created_at").fetchall()

    def history(self, member_id: str, limit: int = 20) -> list[dict]:
        rows = self.db.execute(
            "SELECT id, created_at, status, symbol, timeframe, direction, entry, stop, target1, target2, "
            "dosh_direction, agree, risk_label, outcome FROM chart_checks WHERE member_id=? "
            "ORDER BY created_at DESC LIMIT ?", (member_id, max(1, min(limit, 100)))).fetchall()
        return [dict(r) for r in rows]

    def scorecard(self, member_id: str | None = None, last: int = 40) -> dict:
        """How often finished plans reached target 1, split by whether Dusti and Dosh agreed.

        member_id=None gives the totals across all members (counts only, no names)
        for DoshCapital's own review.
        """
        where, args = "status='plan' AND outcome IS NOT NULL AND agree IS NOT NULL", []
        if member_id is not None:
            where += " AND member_id=?"
            args.append(member_id)
        rows = self.db.execute(
            f"SELECT agree, outcome FROM chart_checks WHERE {where} ORDER BY created_at DESC LIMIT ?",
            args + [last]).fetchall()

        def group(flag: int) -> dict:
            g = [r for r in rows if r["agree"] == flag]
            hit = sum(1 for r in g if r["outcome"] in ("target1", "target2"))
            return {"checks": len(g), "hit_target1": hit,
                    "rate": round(hit / len(g), 3) if g else None}

        return {"last": len(rows), "agreed": group(1), "disagreed": group(0)}
