#!/usr/bin/env python3
"""
Agent Workflow API 测试脚本
测试 /api/{agent_id}/v1/workflows/run 端点的转发功能
"""

import asyncio
import aiohttp
import json
from typing import Dict, Any

# 测试配置
TEST_CONFIG = {
    "proxy_server": "http://localhost:8000",
    "agent_id": "64d891a9-342f-40eb-8bc2-8ec29d71f84d",  # 正确的agent_id
    "test_payload": {
        "inputs": {
            "job_description": "Senior Full-Stack Developer - We are seeking an experienced full-stack developer to join our fintech startup. Responsibilities include: developing scalable web applications using React/Node.js, designing RESTful APIs and microservices architecture, implementing secure payment processing systems, collaborating with cross-functional teams in an agile environment. Requirements: 5+ years experience in JavaScript/TypeScript, proficiency in React, Node.js, and PostgreSQL, experience with AWS/Docker, strong understanding of financial regulations and security best practices. We offer competitive salary ($120k-150k), equity options, remote work flexibility, and comprehensive benefits.",
            "user_description": "Experienced Full-Stack Developer with 6+ years in web development and 3 years specifically in fintech. Technical expertise includes: React, Vue.js, Node.js, Express, PostgreSQL, MongoDB, AWS (EC2, S3, Lambda), Docker, Kubernetes. Previously worked at two fintech startups where I led development of payment processing systems handling $10M+ monthly transactions. Successfully architected and implemented PCI-DSS compliant applications. Strong background in agile methodologies, TDD, and DevOps practices. Bachelor's degree in Computer Science from UC Berkeley. Seeking opportunities to leverage my fintech experience in a growth-stage company with modern tech stack and strong engineering culture."
        },
        "response_mode": "streaming",
        "user": "test_user"
    }
}

async def test_agent_workflow():
    """测试agent工作流转发"""
    
    # 构建测试URL
    url = f"{TEST_CONFIG['proxy_server']}/api/{TEST_CONFIG['agent_id']}/v1/workflows/run"
    
    print(f"🧪 测试Agent工作流转发")
    print(f"📍 目标URL: {url}")
    print(f"🏷️  Agent ID: {TEST_CONFIG['agent_id']}")
    print(f"📦 测试负载: {json.dumps(TEST_CONFIG['test_payload'], indent=2)}")
    print("=" * 50)
    
    async with aiohttp.ClientSession() as session:
        try:
            # 发送POST请求
            async with session.post(
                url,
                json=TEST_CONFIG['test_payload'],
                headers={
                    "Content-Type": "application/json",
                    "User-Agent": "Agent-Workflow-Test/1.0"
                },
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                
                print(f"📊 响应状态码: {response.status}")
                print(f"📋 响应头: {dict(response.headers)}")
                
                # 读取响应内容
                if response.status == 200:
                    try:
                        response_data = await response.json()
                        print(f"✅ 成功响应:")
                        print(json.dumps(response_data, indent=2, ensure_ascii=False))
                    except:
                        response_text = await response.text()
                        print(f"✅ 成功响应 (文本):")
                        print(response_text)
                else:
                    error_text = await response.text()
                    print(f"❌ 错误响应:")
                    print(error_text)
                    
        except asyncio.TimeoutError:
            print("⏰ 请求超时")
        except aiohttp.ClientError as e:
            print(f"🔌 连接错误: {str(e)}")
        except Exception as e:
            print(f"💥 未预期错误: {str(e)}")

async def test_proxy_health():
    """测试代理服务健康状态"""
    
    health_url = f"{TEST_CONFIG['proxy_server']}/health"
    print(f"\n🏥 测试代理服务健康检查")
    print(f"📍 目标URL: {health_url}")
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(health_url) as response:
                if response.status == 200:
                    health_data = await response.json()
                    print(f"✅ 代理服务健康状态:")
                    print(json.dumps(health_data, indent=2))
                else:
                    print(f"❌ 健康检查失败: {response.status}")
        except Exception as e:
            print(f"💥 健康检查错误: {str(e)}")

async def test_config_creation():
    """测试手动创建agent配置"""
    
    config_url = f"{TEST_CONFIG['proxy_server']}/api/configs"
    print(f"\n⚙️  测试手动创建Agent配置")
    print(f"📍 目标URL: {config_url}")
    
    config_data = {
        "name": f"agent_{TEST_CONFIG['agent_id']}",
        "targets": [
            {
                "url": "http://82.156.12.112:6317/",
                "weight": 1,
                "max_connections": 100,
                "health_check_url": "http://82.156.12.112:6317/health"
            }
        ],
        "load_balance_strategy": "round_robin",
        "enable_caching": False,
        "cache_ttl": 300,
        "health_check_interval": 60,
        "max_retries": 3,
        "timeout": 30,
        "api_key": "app-vuDt4VAYhWKYuyZ9y1tpXqzi"  # 正确的API key
    }
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.post(
                config_url,
                json=config_data,
                headers={"Content-Type": "application/json"}
            ) as response:
                if response.status in [200, 201]:
                    result = await response.json()
                    print(f"✅ 配置创建成功:")
                    print(json.dumps(result, indent=2, default=str))
                elif response.status == 409:
                    print(f"ℹ️  配置已存在")
                else:
                    error_text = await response.text()
                    print(f"❌ 配置创建失败: {response.status}")
                    print(error_text)
        except Exception as e:
            print(f"💥 配置创建错误: {str(e)}")

async def main():
    """主测试函数"""
    print("🚀 开始Agent Workflow API测试")
    print("=" * 50)
    
    # 测试代理服务健康状态
    await test_proxy_health()
    
    # 测试配置创建
    await test_config_creation()
    
    # 等待一秒让配置生效
    await asyncio.sleep(1)
    
    # 测试工作流转发
    await test_agent_workflow()
    
    print("\n" + "=" * 50)
    print("🏁 测试完成")

if __name__ == "__main__":
    asyncio.run(main())
