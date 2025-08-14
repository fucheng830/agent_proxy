"""
Agent代理服务数据库测试
"""
import pytest
import asyncio
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db, init_database, close_database
from app.services.agent_repository import AgentConfigRepository, ProxyLogRepository
from app.services.agent_proxy_service import agent_proxy_service
from app.models.proxy import ProxyConfigCreate, ProxyConfigUpdate


@pytest.fixture(scope="session")
def event_loop():
    """创建事件循环"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session", autouse=True)
async def setup_database():
    """设置测试数据库"""
    await init_database()
    yield
    await close_database()


@pytest.fixture
async def db_session():
    """获取数据库会话"""
    async for session in get_db():
        yield session
        break


@pytest.fixture
async def agent_repo(db_session):
    """获取Agent配置仓库"""
    return AgentConfigRepository(db_session)


@pytest.fixture
async def log_repo(db_session):
    """获取日志仓库"""
    return ProxyLogRepository(db_session)


@pytest.fixture
async def sample_agent_config():
    """示例Agent配置"""
    return ProxyConfigCreate(
        agent_id="test-agent-123",
        name="测试Agent",
        description="用于测试的Agent配置",
        api_key="test-api-key",
        base_url="https://api.test.com/",
        timeout=30,
        cache_ttl=300,
        health_check_enabled=True,
        is_active=True
    )


class TestAgentConfigRepository:
    """Agent配置仓库测试"""
    
    async def test_create_agent_config(self, agent_repo, sample_agent_config):
        """测试创建Agent配置"""
        config = await agent_repo.create(sample_agent_config, "test_user")
        
        assert config.agent_id == sample_agent_config.agent_id
        assert config.name == sample_agent_config.name
        assert config.api_key == sample_agent_config.api_key
        assert config.base_url == str(sample_agent_config.base_url)
        assert config.is_active == sample_agent_config.is_active
        assert config.created_by == "test_user"
    
    async def test_get_agent_config_by_id(self, agent_repo, sample_agent_config):
        """测试根据Agent ID获取配置"""
        # 先创建配置
        created_config = await agent_repo.create(sample_agent_config, "test_user")
        
        # 获取配置
        config = await agent_repo.get_by_agent_id(sample_agent_config.agent_id)
        
        assert config is not None
        assert config.agent_id == sample_agent_config.agent_id
        assert config.id == created_config.id
    
    async def test_update_agent_config(self, agent_repo, sample_agent_config):
        """测试更新Agent配置"""
        # 先创建配置
        await agent_repo.create(sample_agent_config, "test_user")
        
        # 更新配置
        update_data = ProxyConfigUpdate(
            name="更新后的名称",
            timeout=60,
            is_active=False
        )
        
        updated_config = await agent_repo.update(
            sample_agent_config.agent_id, 
            update_data, 
            "test_updater"
        )
        
        assert updated_config is not None
        assert updated_config.name == "更新后的名称"
        assert updated_config.timeout == 60
        assert updated_config.is_active == False
        assert updated_config.updated_by == "test_updater"
    
    async def test_delete_agent_config(self, agent_repo, sample_agent_config):
        """测试删除Agent配置"""
        # 先创建配置
        await agent_repo.create(sample_agent_config, "test_user")
        
        # 删除配置
        success = await agent_repo.delete(sample_agent_config.agent_id)
        assert success == True
        
        # 验证配置已删除
        config = await agent_repo.get_by_agent_id(sample_agent_config.agent_id)
        assert config is None
    
    async def test_search_agent_configs(self, agent_repo):
        """测试搜索Agent配置"""
        # 创建多个配置
        configs = [
            ProxyConfigCreate(
                agent_id=f"search-test-{i}",
                name=f"搜索测试配置 {i}",
                description="用于搜索测试",
                api_key=f"search-key-{i}",
                base_url=f"https://search-test-{i}.com/"
            )
            for i in range(3)
        ]
        
        for config in configs:
            await agent_repo.create(config, "search_test")
        
        # 搜索配置
        results = await agent_repo.search("搜索测试", 0, 10)
        assert len(results) >= 3
        
        # 验证搜索结果
        for result in results[:3]:
            assert "搜索测试" in result.name


class TestProxyLogRepository:
    """代理日志仓库测试"""
    
    async def test_create_log(self, log_repo):
        """测试创建代理日志"""
        log_entry = await log_repo.create_log(
            agent_id="test-agent-log",
            request_method="POST",
            request_path="/v1/workflows/run",
            response_status=200,
            duration_ms=150.5,
            target_url="https://api.test.com/v1/workflows/run",
            request_headers={"Authorization": "Bearer test"},
            response_headers={"Content-Type": "application/json"},
            request_body_size=1024,
            response_body_size=2048
        )
        
        assert log_entry.agent_id == "test-agent-log"
        assert log_entry.request_method == "POST"
        assert log_entry.response_status == 200
        assert log_entry.duration_ms == 150.5
    
    async def test_get_logs(self, log_repo):
        """测试获取日志"""
        # 创建测试日志
        agent_id = "test-agent-logs"
        for i in range(5):
            await log_repo.create_log(
                agent_id=agent_id,
                request_method="GET",
                request_path=f"/test/{i}",
                response_status=200,
                duration_ms=100.0 + i,
                target_url=f"https://api.test.com/test/{i}"
            )
        
        # 获取日志
        logs = await log_repo.get_logs(agent_id, 0, 10)
        assert len(logs) == 5
        
        # 验证日志顺序（最新的在前面）
        assert logs[0].request_path == "/test/4"
        assert logs[4].request_path == "/test/0"
    
    async def test_get_stats(self, log_repo):
        """测试获取统计信息"""
        agent_id = "test-agent-stats"
        
        # 创建不同状态的日志
        test_logs = [
            (200, 100.0),  # 成功
            (200, 150.0),  # 成功
            (404, 50.0),   # 客户端错误
            (500, 200.0),  # 服务器错误
        ]
        
        for status, duration in test_logs:
            await log_repo.create_log(
                agent_id=agent_id,
                request_method="POST",
                request_path="/test",
                response_status=status,
                duration_ms=duration,
                target_url="https://api.test.com/test"
            )
        
        # 获取统计信息
        stats = await log_repo.get_stats(agent_id)
        
        assert stats["total_requests"] == 4
        assert stats["success_requests"] == 2
        assert stats["error_requests"] == 2
        assert stats["success_rate"] == 50.0
        assert stats["average_duration_ms"] == 125.0


class TestAgentProxyService:
    """Agent代理服务测试"""
    
    async def test_get_agent_config_cache(self, agent_repo, sample_agent_config):
        """测试Agent配置缓存"""
        # 先创建配置
        await agent_repo.create(sample_agent_config, "test_user")
        
        # 启动代理服务
        await agent_proxy_service.start()
        
        try:
            # 第一次获取（从数据库）
            config1 = await agent_proxy_service.get_agent_config(sample_agent_config.agent_id)
            assert config1 is not None
            
            # 第二次获取（从缓存）
            config2 = await agent_proxy_service.get_agent_config(sample_agent_config.agent_id)
            assert config2 is not None
            assert config1.id == config2.id
            
        finally:
            await agent_proxy_service.close()
    
    async def test_invalidate_cache(self, agent_repo, sample_agent_config):
        """测试缓存失效"""
        # 先创建配置
        await agent_repo.create(sample_agent_config, "test_user")
        
        # 启动代理服务
        await agent_proxy_service.start()
        
        try:
            # 获取配置（缓存）
            config = await agent_proxy_service.get_agent_config(sample_agent_config.agent_id)
            assert config is not None
            
            # 使缓存失效
            agent_proxy_service.invalidate_cache(sample_agent_config.agent_id)
            
            # 再次获取（应该从数据库重新加载）
            config2 = await agent_proxy_service.get_agent_config(sample_agent_config.agent_id)
            assert config2 is not None
            
        finally:
            await agent_proxy_service.close()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
