#!/usr/bin/env python3
"""
测试套件入口文件
运行所有测试并生成报告
"""
import sys
import os
import time
import subprocess
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def run_test_file(test_file, test_name):
    """运行单个测试文件"""
    print(f"\n{'='*60}")
    print(f"🧪 运行测试: {test_name}")
    print(f"{'='*60}")
    
    try:
        # 运行测试文件
        result = subprocess.run(
            [sys.executable, test_file],
            cwd=project_root,
            capture_output=True,
            text=True,
            timeout=60
        )
        
        # 输出测试结果
        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print("错误输出:")
            print(result.stderr)
        
        success = result.returncode == 0
        print(f"\n{'✅ 测试通过' if success else '❌ 测试失败'}")
        return success
        
    except subprocess.TimeoutExpired:
        print("❌ 测试超时")
        return False
    except Exception as e:
        print(f"❌ 测试执行错误: {e}")
        return False

def check_server_status():
    """检查代理服务器状态"""
    print("🔍 检查代理服务器状态...")
    try:
        import requests
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print("✅ 代理服务器运行正常")
            return True
        else:
            print(f"❌ 代理服务器状态异常: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 无法连接到代理服务器: {e}")
        print("请确保服务器正在运行 (python start.py)")
        return False

def main():
    """主测试入口"""
    print("🚀 Universal HTTP Proxy - 测试套件")
    print("=" * 60)
    print(f"测试时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 检查服务器状态
    if not check_server_status():
        print("\n❌ 测试中止: 代理服务器未运行")
        return False
    
    # 定义测试文件列表
    tests = [
        ("tests/test_basic.py", "基础功能测试"),
        ("tests/test_agent_workflow.py", "Agent工作流测试"),
        ("tests/test_performance.py", "性能测试"),
    ]
    
    # 运行所有测试
    passed_tests = 0
    total_tests = len(tests)
    test_results = []
    
    for test_file, test_name in tests:
        test_path = project_root / test_file
        if test_path.exists():
            success = run_test_file(str(test_path), test_name)
            test_results.append((test_name, success))
            if success:
                passed_tests += 1
        else:
            print(f"⚠️  测试文件不存在: {test_file}")
            test_results.append((test_name, False))
    
    # 生成测试报告
    print(f"\n{'='*60}")
    print("📊 测试报告")
    print(f"{'='*60}")
    
    for test_name, success in test_results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"{test_name:<30} {status}")
    
    print(f"\n总计: {passed_tests}/{total_tests} 个测试通过")
    
    if passed_tests == total_tests:
        print("🎉 所有测试通过！代理服务运行良好。")
        return True
    else:
        print("⚠️  部分测试失败，请检查服务配置和网络连接。")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
