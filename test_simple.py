#!/usr/bin/env python3
"""
简化的API测试脚本
"""

import requests
import json


BASE_URL = "http://localhost:8000"


def test_health():
    """测试健康检查"""
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"健康检查: {response.status_code} - {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"健康检查失败: {e}")
        return False


def test_agent_configs():
    """测试Agent配置"""
    try:
        response = requests.get(f"{BASE_URL}/agent-configs", timeout=5)
        print(f"Agent配置: {response.status_code}")
        if response.status_code == 200:
            configs = response.json()
            print(f"  找到 {len(configs)} 个Agent配置")
            if configs:
                agent_id = configs[0]["agent_id"]
                print(f"  第一个Agent ID: {agent_id}")
                return True
        return False
    except Exception as e:
        print(f"Agent配置测试失败: {e}")
        return False


def test_statistics():
    """测试统计信息"""
    try:
        response = requests.get(f"{BASE_URL}/statistics", timeout=5)
        print(f"统计信息: {response.status_code} - {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"统计信息测试失败: {e}")
        return False


def main():
    """主测试函数"""
    print("=== 简化API测试 ===")
    
    tests = [
        ("健康检查", test_health),
        ("Agent配置", test_agent_configs),
        ("统计信息", test_statistics),
    ]
    
    passed = 0
    for name, test_func in tests:
        print(f"\n测试 {name}...")
        if test_func():
            passed += 1
            print("✅ 通过")
        else:
            print("❌ 失败")
    
    print(f"\n结果: {passed}/{len(tests)} 测试通过")
    
    if passed == len(tests):
        print("🎉 所有测试通过！PostgreSQL集成成功！")
    
    return passed == len(tests)


if __name__ == "__main__":
    main()
