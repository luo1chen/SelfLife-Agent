"""
ObserverAgent - Behavior Perception and Collection Agent
Collects local logs, learning records, task completion status, and coding mistakes
"""

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from config import Settings


class ObserverAgent:
    """Behavior perception and collection Agent"""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or Settings.DATABASE_PATH
        self._ensure_db()

    def _ensure_db(self):
        """Ensure database and tables exist"""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS behavior_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                behavior_type TEXT NOT NULL,
                content TEXT NOT NULL,
                metadata TEXT,
                source TEXT DEFAULT 'system'
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS task_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                task_name TEXT NOT NULL,
                task_type TEXT NOT NULL,
                status TEXT NOT NULL,
                completion_time TEXT,
                duration INTEGER,
                notes TEXT
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS code_mistakes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                language TEXT NOT NULL,
                problem_title TEXT,
                mistake_type TEXT,
                error_message TEXT,
                solution TEXT,
                understanding TEXT
            )
        """)
        conn.commit()
        conn.close()

    def log_behavior(
        self,
        behavior_type: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
        source: str = "system"
    ) -> int:
        """Record behavior log"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO behavior_logs (timestamp, behavior_type, content, metadata, source) VALUES (?, ?, ?, ?, ?)",
            (datetime.now().isoformat(), behavior_type, content, json.dumps(metadata) if metadata else None, source)
        )
        row_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return row_id

    def record_task(
        self,
        task_name: str,
        task_type: str,
        status: str,
        duration: Optional[int] = None,
        notes: Optional[str] = None
    ) -> int:
        """Record task completion"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        now = datetime.now().isoformat()
        completion_time = now if status in ("completed", "failed") else None

        cursor.execute(
            """INSERT INTO task_records
               (created_at, task_name, task_type, status, completion_time, duration, notes)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (now, task_name, task_type, status, completion_time, duration, notes)
        )
        row_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return row_id

    def record_code_mistake(
        self,
        language: str,
        problem_title: str,
        mistake_type: str,
        error_message: str,
        solution: Optional[str] = None,
        understanding: Optional[str] = None
    ) -> int:
        """Record coding mistakes"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO code_mistakes
               (timestamp, language, problem_title, mistake_type, error_message, solution, understanding)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (datetime.now().isoformat(), language, problem_title, mistake_type, error_message, solution, understanding)
        )
        row_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return row_id

    def get_recent_behaviors(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent behavior records"""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM behavior_logs ORDER BY timestamp DESC LIMIT ?",
            (limit,)
        )
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return rows

    def get_task_statistics(self) -> Dict[str, Any]:
        """Get task statistics"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()

        cursor.execute("""
            SELECT status, COUNT(*) as count
            FROM task_records
            GROUP BY status
        """)
        status_counts = {row[0]: row[1] for row in cursor.fetchall()}

        cursor.execute("""
            SELECT task_type, COUNT(*) as count
            FROM task_records
            GROUP BY task_type
        """)
        type_counts = {row[0]: row[1] for row in cursor.fetchall()}

        conn.close()
        return {
            "status": status_counts,
            "types": type_counts,
            "total": sum(status_counts.values())
        }

    def collect_learning_log(self, log_path: Path) -> int:
        """Collect data from learning log file"""
        if not log_path.exists():
            return 0

        count = 0
        with open(log_path, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    data = json.loads(line.strip())
                    self.log_behavior(
                        behavior_type=data.get("type", "learning"),
                        content=data.get("content", ""),
                        metadata=data.get("metadata"),
                        source=str(log_path)
                    )
                    count += 1
                except json.JSONDecodeError:
                    continue
        return count

    def run_cycle(self) -> Dict[str, int]:
        """Execute one cycle of data collection"""
        results = {"behaviors": 0, "tasks": 0}

        # Collect from pre-configured learning log path
        learning_log = Settings.BASE_DIR / "data" / "learning_logs.jsonl"
        if learning_log.exists():
            results["behaviors"] = self.collect_learning_log(learning_log)

        return results
