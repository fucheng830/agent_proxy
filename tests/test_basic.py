#!/usr/bin/env python3
"""
代理服务基础功能测试
包含健康检查、配置管理等基础测试
"""
import requests
import json
import time

# 测试配置
TEST_CONFIG = {
    "proxy_server": "http://localhost:8000",
    "timeout": 10
}

def test_health_check():
    """测试健康检查端点"""
    print("🏥 测试代理服务健康检查...")
    try:
        response = requests.get(f"{TEST_CONFIG['proxy_server']}/health", 
                              timeout=TEST_CONFIG['timeout'])
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            health_data = response.json()
            print(f"✅ 健康检查成功:")
            print(json.dumps(health_data, indent=2, ensure_ascii=False))
            return True
        else:
            print(f"❌ 健康检查失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 健康检查错误: {e}")
        return False

def test_config_list():
    """测试配置列表API"""
    print("\n📋 测试配置列表...")
    try:
        response = requests.get(f"{TEST_CONFIG['proxy_server']}/api/configs", 
                              timeout=TEST_CONFIG['timeout'])
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            configs = response.json()
            print(f"✅ 配置列表获取成功:")
            print(f"找到 {len(configs)} 个配置")
            for config in configs:
                print(f"  - {config['name']}: {len(config['targets'])} 个目标")
            return True
        else:
            print(f"❌ 配置列表获取失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 配置列表错误: {e}")
        return False

def test_agent_api_simple():
    """测试Agent API的简单请求"""
    print("\n🧪 测试Agent API (简化版)...")
    
    url = f"{TEST_CONFIG['proxy_server']}/api/64d891a9-342f-40eb-8bc2-8ec29d71f84d/v1/workflows/run"
    data = {
        "inputs": {
            "job_description": "Python开发工程师职位，要求3年以上经验",
            "user_description": "有5年Python开发经验，熟悉Django和FastAPI"
        },
        "response_mode": "streaming",
        "user": "test_user"
    }
    
    try:
        response = requests.post(url, json=data, timeout=TEST_CONFIG['timeout'])
        print(f"状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        
        if response.status_code == 200:
            print(f"✅ Agent API请求成功:")
            print(f"响应内容: {response.text[:500]}...")  # 只显示前500个字符
            return True
        else:
            print(f"❌ Agent API请求失败:")
            print(f"错误信息: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Agent API请求错误: {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 开始代理服务基础功能测试")
    print("=" * 60)
    
    success_count = 0
    total_tests = 3
    
    # 测试健康检查
    if test_health_check():
        success_count += 1
    
    # 测试配置列表
    if test_config_list():
        success_count += 1
    
    # 测试Agent API
    if test_agent_api_simple():
        success_count += 1
    
    print("\n" + "=" * 60)
    print(f"🏁 测试完成: {success_count}/{total_tests} 通过")
    
    if success_count == total_tests:
        print("🎉 所有测试通过！")
        return True
    else:
        print("⚠️  部分测试失败，请检查服务状态")
        return False

if __name__ == "__main__":
    main()
