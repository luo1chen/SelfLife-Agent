"""
UserDatabase - 用户数据持久化模块
基于SQLite的轻量化本地数据库
"""

import json
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional


class UserDatabase:
    """用户数据库"""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or Path("data/user_data.db")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_tables()

    def _init_tables(self) -> None:
        """初始化数据库表"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()

        # 用户信息表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_info (
                key TEXT PRIMARY KEY,
                value TEXT,
                updated_at TEXT NOT NULL
            )
        """)

        # 行为日志表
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

        # 任务记录表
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

        # 编程错题表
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

        # 学习记录表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS learning_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                subject TEXT NOT NULL,
                duration INTEGER,
                content TEXT,
                notes TEXT
            )
        """)

        conn.commit()
        conn.close()

    def set_user_info(self, key: str, value: Any) -> None:
        """设置用户信息"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO user_info (key, value, updated_at) VALUES (?, ?, ?)",
            (key, json.dumps(value), datetime.now().isoformat())
        )
        conn.commit()
        conn.close()

    def get_user_info(self, key: str, default: Any = None) -> Any:
        """获取用户信息"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        cursor.execute("SELECT value FROM user_info WHERE key = ?", (key,))
        row = cursor.fetchone()
        conn.close()

        if row:
            return json.loads(row[0])
        return default

    def add_behavior_log(
        self,
        behavior_type: str,
        content: str,
        metadata: Optional[Dict] = None,
        source: str = "system"
    ) -> int:
        """添加行为日志"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO behavior_logs (timestamp, behavior_type, content, metadata, source)
               VALUES (?, ?, ?, ?, ?)""",
            (datetime.now().isoformat(), behavior_type, content,
             json.dumps(metadata) if metadata else None, source)
        )
        row_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return row_id

    def get_behavior_logs(
        self,
        behavior_type: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """获取行为日志"""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        if behavior_type:
            cursor.execute(
                """SELECT * FROM behavior_logs
                   WHERE behavior_type = ?
                   ORDER BY timestamp DESC LIMIT ?""",
                (behavior_type, limit)
            )
        else:
            cursor.execute(
                "SELECT * FROM behavior_logs ORDER BY timestamp DESC LIMIT ?",
                (limit,)
            )

        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return rows

    def add_task(
        self,
        task_name: str,
        task_type: str,
        notes: Optional[str] = None
    ) -> int:
        """添加任务"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO task_records
               (created_at, task_name, task_type, status, notes)
               VALUES (?, ?, ?, 'pending', ?)""",
            (datetime.now().isoformat(), task_name, task_type, notes)
        )
        row_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return row_id

    def update_task_status(self, task_id: int, status: str) -> bool:
        """更新任务状态"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()

        now = datetime.now().isoformat()
        if status == "completed":
            cursor.execute(
                "UPDATE task_records SET status = ?, completion_time = ? WHERE id = ?",
                (status, now, task_id)
            )
        else:
            cursor.execute(
                "UPDATE task_records SET status = ? WHERE id = ?",
                (status, task_id)
            )

        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return success

    def get_tasks(
        self,
        status: Optional[str] = None,
        task_type: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """获取任务列表"""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        query = "SELECT * FROM task_records WHERE 1=1"
        params = []

        if status:
            query += " AND status = ?"
            params.append(status)
        if task_type:
            query += " AND task_type = ?"
            params.append(task_type)

        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)

        cursor.execute(query, params)
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return rows

    def add_learning_record(
        self,
        date: str,
        subject: str,
        duration: int,
        content: Optional[str] = None,
        notes: Optional[str] = None
    ) -> int:
        """添加学习记录"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO learning_records (date, subject, duration, content, notes)
               VALUES (?, ?, ?, ?, ?)""",
            (date, subject, duration, content, notes)
        )
        row_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return row_id

    def get_learning_stats(self, days: int = 30) -> Dict[str, Any]:
        """获取学习统计"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()

        start_date = (datetime.now().replace(day=1) if days == 30
                     else (datetime.now() - timedelta(days=days))).strftime("%Y-%m-%d")

        # 总学习时长
        cursor.execute(
            "SELECT SUM(duration) FROM learning_records WHERE date >= ?",
            (start_date,)
        )
        total_duration = cursor.fetchone()[0] or 0

        # 各科目时长
        cursor.execute(
            """SELECT subject, SUM(duration) as total
               FROM learning_records
               WHERE date >= ?
               GROUP BY subject""",
            (start_date,)
        )
        subject_stats = {row[0]: row[1] for row in cursor.fetchall()}

        conn.close()

        return {
            "total_duration": total_duration,
            "subjects": subject_stats,
            "period_days": days
        }

    def get_database_stats(self) -> Dict[str, int]:
        """获取数据库统计"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()

        stats = {}
        tables = ["behavior_logs", "task_records", "code_mistakes", "learning_records"]

        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            stats[table] = cursor.fetchone()[0]

        conn.close()
        return stats
