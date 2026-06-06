"""测试模块"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path

from agent_core.agent_scheduler import AgentScheduler
from memory_engine.user_database import UserDatabase
from memory_engine.vector_store import VectorStore
from config import Settings


class TestSettings:
    """配置类测试"""
    
    def test_ensure_dirs(self):
        """测试目录创建"""
        Settings.ensure_dirs()
        assert Settings.DATABASE_PATH.parent.exists()
        assert Settings.LOG_FILE.parent.exists()
    
    def test_validate_empty_key(self):
        """测试空API密钥验证"""
        with patch('config.Settings.LLM_API_KEY', ''):
            assert Settings.validate() == False
    
    def test_validate_with_key(self):
        """测试有效API密钥验证"""
        with patch('config.Settings.LLM_API_KEY', 'test-key'):
            assert Settings.validate() == True


class TestUserDatabase:
    """用户数据库测试"""
    
    def setup_method(self):
        """设置测试环境"""
        self.test_db_path = Path(__file__).parent / "test_db.db"
        self.db = UserDatabase(db_path=self.test_db_path)
    
    def teardown_method(self):
        """清理测试环境"""
        if self.test_db_path.exists():
            self.test_db_path.unlink()
    
    def test_insert_behavior(self):
        """测试插入行为数据"""
        result = self.db.insert_behavior(
            behavior_type="test",
            content="test content",
            timestamp="2024-01-01 00:00:00"
        )
        assert result is not None
    
    def test_get_recent_behaviors(self):
        """测试获取最近行为"""
        behaviors = self.db.get_recent_behaviors(limit=10)
        assert isinstance(behaviors, list)


class TestVectorStore:
    """向量存储测试"""
    
    def test_add_and_search(self):
        """测试添加和搜索"""
        store = VectorStore()
        store.add_text("测试文本", {"type": "test"}, "test_collection")
        results = store.search("测试", collection_name="test_collection")
        assert isinstance(results, list)


class TestAgentScheduler:
    """Agent调度器测试"""
    
    @patch('agent_core.agent_scheduler.ObserverAgent')
    @patch('agent_core.agent_scheduler.PersonalityAgent')
    @patch('agent_core.agent_scheduler.ExecutorAgent')
    def test_initialization(self, mock_executor, mock_personality, mock_observer):
        """测试调度器初始化"""
        scheduler = AgentScheduler()
        assert scheduler is not None
    
    @patch('agent_core.agent_scheduler.ObserverAgent')
    @patch('agent_core.agent_scheduler.PersonalityAgent')
    @patch('agent_core.agent_scheduler.ExecutorAgent')
    def test_get_status(self, mock_executor, mock_personality, mock_observer):
        """测试获取状态"""
        scheduler = AgentScheduler()
        status = scheduler.get_status()
        assert "running" in status
        assert "user_profile" in status


class TestCLI:
    """CLI测试"""
    
    def test_cli_help(self):
        """测试CLI帮助信息"""
        from cli.main import app
        assert app is not None


class TestAPI:
    """API测试"""
    
    @pytest.fixture
    def client(self):
        """创建测试客户端"""
        from api.main import app
        from fastapi.testclient import TestClient
        return TestClient(app)
    
    def test_root_endpoint(self, client):
        """测试根路由"""
        response = client.get("/")
        assert response.status_code == 200
        assert "SelfLife-Agent API" in response.json()["message"]
    
    def test_status_endpoint(self, client):
        """测试状态接口"""
        response = client.get("/api/v1/status")
        assert response.status_code == 200
        assert "running" in response.json()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
