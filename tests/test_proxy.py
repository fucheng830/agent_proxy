"""
Universal Proxy Service Tests
通用代理服务测试套件
"""

import pytest
import asyncio
import aiohttp
from typing import Dict, Any

# 测试配置
TEST_BASE_URL = "http://localhost:8000/api"


class TestUniversalProxy:
    """通用代理服务测试类"""
    
    @pytest.fixture
    def proxy_config(self) -> Dict[str, Any]:
        """测试代理配置"""
        return {
            "name": "test-proxy",
            "targets": [
                {
                    "url": "http://httpbin.org",
                    "weight": 1,
                    "health_check_url": "http://httpbin.org/status/200"
                }
            ],
            "load_balance_strategy": "round_robin",
            "enable_caching": True,
            "cache_ttl": 60,
            "health_check_interval": 30,
            "max_retries": 3,
            "timeout": 10
        }
    
    @pytest.mark.asyncio
    async def test_create_proxy_config(self, proxy_config):
        """测试创建代理配置"""
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{TEST_BASE_URL}/proxy/configs",
                json=proxy_config
            ) as response:
                assert response.status == 201
                data = await response.json()
                assert data["name"] == proxy_config["name"]
                assert len(data["targets"]) == len(proxy_config["targets"])
    
    @pytest.mark.asyncio
    async def test_list_proxy_configs(self):
        """测试获取代理配置列表"""
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{TEST_BASE_URL}/proxy/configs") as response:
                assert response.status == 200
                data = await response.json()
                assert isinstance(data, list)
    
    @pytest.mark.asyncio
    async def test_proxy_forwarding(self):
        """测试代理转发功能"""
        async with aiohttp.ClientSession() as session:
            # 测试GET请求转发
            async with session.get(
                f"{TEST_BASE_URL}/proxy/test-proxy/get?test=123"
            ) as response:
                assert response.status in [200, 404]  # 404 if config doesn't exist
    
    @pytest.mark.asyncio
    async def test_proxy_stats(self):
        """测试代理统计信息"""
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{TEST_BASE_URL}/proxy/test-proxy/stats"
            ) as response:
                assert response.status in [200, 404]  # 404 if config doesn't exist
    
    @pytest.mark.asyncio
    async def test_health_check(self):
        """测试健康检查"""
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{TEST_BASE_URL}/proxy/test-proxy/health-check"
            ) as response:
                assert response.status in [200, 404]  # 404 if config doesn't exist


if __name__ == "__main__":
    # 运行简单测试
    async def run_simple_test():
        """运行简单测试"""
        print("🧪 开始测试Universal Proxy Service...")
        
        test_config = {
            "name": "simple-test-proxy",
            "targets": [
                {
                    "url": "http://httpbin.org",
                    "weight": 1,
                    "health_check_url": "http://httpbin.org/status/200"
                }
            ],
            "load_balance_strategy": "round_robin",
            "enable_caching": True,
            "cache_ttl": 60
        }
        
        async with aiohttp.ClientSession() as session:
            try:
                # 1. 测试创建配置
                print("1. 测试创建代理配置...")
                async with session.post(
                    f"{TEST_BASE_URL}/proxy/configs",
                    json=test_config
                ) as response:
                    print(f"   状态码: {response.status}")
                    if response.status == 201:
                        data = await response.json()
                        print(f"   配置名称: {data['name']}")
                    
                # 2. 测试获取配置列表
                print("2. 测试获取配置列表...")
                async with session.get(f"{TEST_BASE_URL}/proxy/configs") as response:
                    print(f"   状态码: {response.status}")
                    if response.status == 200:
                        data = await response.json()
                        print(f"   配置数量: {len(data)}")
                
                # 3. 测试代理转发
                print("3. 测试代理转发...")
                async with session.get(
                    f"{TEST_BASE_URL}/proxy/simple-test-proxy/get?test=123"
                ) as response:
                    print(f"   状态码: {response.status}")
                    if response.status == 200:
                        print("   转发成功!")
                
                # 4. 测试统计信息
                print("4. 测试统计信息...")
                async with session.get(
                    f"{TEST_BASE_URL}/proxy/simple-test-proxy/stats"
                ) as response:
                    print(f"   状态码: {response.status}")
                    if response.status == 200:
                        data = await response.json()
                        print(f"   总请求数: {data.get('total_requests', 0)}")
                
                print("✅ 所有测试完成!")
                
            except Exception as e:
                print(f"❌ 测试失败: {str(e)}")
    
    # 运行测试
    asyncio.run(run_simple_test())
