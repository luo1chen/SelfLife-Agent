"""配置模块"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """应用配置类"""

    BASE_DIR = Path(__file__).parent.parent

    # LLM 配置
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")
    LLM_API_KEY = os.getenv("LLM_API_KEY", "")
    LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
    LLM_BASE_URL = os.getenv("LLM_BASE_URL", "")

    # 向量存储配置
    VECTOR_STORE_TYPE = os.getenv("VECTOR_STORE_TYPE", "chroma")
    CHROMA_DB_PATH = BASE_DIR / "data" / "chroma_db"
    FAISS_INDEX_PATH = BASE_DIR / "data" / "faiss_index"

    # 数据库配置
    DATABASE_PATH = BASE_DIR / "data" / "user_data.db"

    # Agent 配置
    OBSERVER_INTERVAL = int(os.getenv("OBSERVER_INTERVAL", "300"))
    EXECUTOR_CHECK_INTERVAL = int(os.getenv("EXECUTOR_CHECK_INTERVAL", "60"))
    PERSONALITY_UPDATE_INTERVAL = int(os.getenv("PERSONALITY_UPDATE_INTERVAL", "3600"))

    # 日志配置
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = BASE_DIR / "logs" / "selflife_agent.log"

    # 数据采集配置
    DATA_COLLECT_ENABLED = os.getenv("DATA_COLLECT_ENABLED", "true").lower() == "true"

    @classmethod
    def ensure_dirs(cls):
        """确保必要的目录存在"""
        dirs = [
            cls.CHROMA_DB_PATH,
            cls.FAISS_INDEX_PATH,
            cls.DATABASE_PATH.parent,
            cls.LOG_FILE.parent,
        ]
        for d in dirs:
            d.mkdir(parents=True, exist_ok=True)

    @classmethod
    def validate(cls) -> bool:
        """验证配置是否有效"""
        if not cls.LLM_API_KEY:
            print("警告: 未设置 LLM_API_KEY，部分功能可能不可用")
            return False
        return True
