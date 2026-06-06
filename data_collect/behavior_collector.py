"""
BehaviorCollector - 行为数据采集工具
支持多种数据源的自动采集
"""

import json
import os
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from config import Settings


class BehaviorCollector:
    """行为数据采集器"""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or Settings.DATABASE_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    def collect_from_log_file(
        self,
        log_path: Path,
        behavior_type: str = "learning"
    ) -> int:
        """从日志文件采集数据"""
        if not log_path.exists():
            return 0

        count = 0
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()

        with open(log_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue

                try:
                    data = json.loads(line)
                    cursor.execute(
                        """INSERT INTO behavior_logs
                           (timestamp, behavior_type, content, metadata, source)
                           VALUES (?, ?, ?, ?, ?)""",
                        (
                            data.get("timestamp", datetime.now().isoformat()),
                            behavior_type,
                            data.get("content", ""),
                            json.dumps(data.get("metadata")),
                            str(log_path)
                        )
                    )
                    count += 1
                except json.JSONDecodeError:
                    continue

        conn.commit()
        conn.close()
        return count

    def collect_study_time(
        self,
        subject: str,
        duration: int,
        content: Optional[str] = None
    ) -> int:
        """记录学习时长"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()

        today = datetime.now().strftime("%Y-%m-%d")
        cursor.execute(
            """INSERT INTO learning_records (date, subject, duration, content)
               VALUES (?, ?, ?, ?)""",
            (today, subject, duration, content)
        )

        row_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return row_id

    def import_code_mistakes(self, mistakes: List[Dict[str, Any]]) -> int:
        """批量导入代码错题"""
        if not mistakes:
            return 0

        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()

        count = 0
        for mistake in mistakes:
            try:
                cursor.execute(
                    """INSERT INTO code_mistakes
                       (timestamp, language, problem_title, mistake_type,
                        error_message, solution, understanding)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (
                        mistake.get("timestamp", datetime.now().isoformat()),
                        mistake.get("language", "unknown"),
                        mistake.get("problem_title", ""),
                        mistake.get("mistake_type", ""),
                        mistake.get("error_message", ""),
                        mistake.get("solution"),
                        mistake.get("understanding")
                    )
                )
                count += 1
            except Exception:
                continue

        conn.commit()
        conn.close()
        return count

    def collect_file_activity(self, directory: Path) -> List[Dict[str, Any]]:
        """采集文件活动"""
        activities = []

        if not directory.exists():
            return activities

        for root, _, files in os.walk(directory):
            for file in files:
                file_path = Path(root) / file
                try:
                    stat = file_path.stat()
                    activities.append({
                        "file": str(file_path),
                        "size": stat.st_size,
                        "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                        "extension": file_path.suffix
                    })
                except Exception:
                    continue

        return activities

    def auto_collect(self, data_dir: Path) -> Dict[str, int]:
        """自动采集数据目录中的所有数据"""
        results = {"log_files": 0, "activities": 0}

        if not data_dir.exists():
            return results

        # 采集日志文件
        log_dir = data_dir / "logs"
        if log_dir.exists():
            for log_file in log_dir.glob("*.jsonl"):
                count = self.collect_from_log_file(log_file)
                results["log_files"] += count

        return results

    def export_data(self, output_path: Path, data_type: str = "all") -> bool:
        """导出数据"""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        tables = {
            "behavior": "behavior_logs",
            "task": "task_records",
            "code": "code_mistakes",
            "learning": "learning_records"
        }

        if data_type == "all":
            table_names = list(tables.values())
        else:
            table_names = [tables.get(data_type)]
            if not table_names[0]:
                conn.close()
                return False

        export_data = {}
        for table in table_names:
            cursor.execute(f"SELECT * FROM {table}")
            export_data[table] = [dict(row) for row in cursor.fetchall()]

        conn.close()

        try:
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)
            return True
        except Exception:
            return False
