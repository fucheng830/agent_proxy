#!/usr/bin/env python3
"""
代理服务性能测试
测试负载均衡、并发请求等性能相关功能
"""
import asyncio
import aiohttp
import time
import json
from concurrent.futures import ThreadPoolExecutor
import requests

# 测试配置
TEST_CONFIG = {
    "proxy_server": "http://localhost:8000",
    "concurrent_requests": 5,
    "test_duration": 10  # 秒
}

async def single_request_test(session, request_id):
    """单个请求测试"""
    url = f"{TEST_CONFIG['proxy_server']}/health"
    start_time = time.time()
    
    try:
        async with session.get(url) as response:
            end_time = time.time()
            return {
                "request_id": request_id,
                "status_code": response.status,
                "response_time": end_time - start_time,
                "success": response.status == 200
            }
    except Exception as e:
        end_time = time.time()
        return {
            "request_id": request_id,
            "status_code": 0,
            "response_time": end_time - start_time,
            "success": False,
            "error": str(e)
        }

async def concurrent_test():
    """并发请求测试"""
    print(f"🚀 开始并发测试 ({TEST_CONFIG['concurrent_requests']} 个并发请求)...")
    
    async with aiohttp.ClientSession() as session:
        # 创建并发任务
        tasks = []
        for i in range(TEST_CONFIG['concurrent_requests']):
            task = single_request_test(session, i + 1)
            tasks.append(task)
        
        # 执行并发请求
        start_time = time.time()
        results = await asyncio.gather(*tasks)
        end_time = time.time()
        
        # 分析结果
        successful_requests = sum(1 for r in results if r['success'])
        failed_requests = len(results) - successful_requests
        avg_response_time = sum(r['response_time'] for r in results) / len(results)
        total_time = end_time - start_time
        
        print(f"📊 并发测试结果:")
        print(f"  总请求数: {len(results)}")
        print(f"  成功请求: {successful_requests}")
        print(f"  失败请求: {failed_requests}")
        print(f"  平均响应时间: {avg_response_time:.3f}s")
        print(f"  总耗时: {total_time:.3f}s")
        print(f"  请求成功率: {(successful_requests/len(results)*100):.1f}%")
        
        return successful_requests == len(results)

def stress_test():
    """压力测试"""
    print(f"\n⚡ 开始压力测试 (持续 {TEST_CONFIG['test_duration']} 秒)...")
    
    request_count = 0
    success_count = 0
    start_time = time.time()
    
    while time.time() - start_time < TEST_CONFIG['test_duration']:
        try:
            response = requests.get(f"{TEST_CONFIG['proxy_server']}/health", 
                                  timeout=5)
            request_count += 1
            if response.status_code == 200:
                success_count += 1
        except:
            request_count += 1
        
        # 短暂延迟避免过度压力
        time.sleep(0.1)
    
    end_time = time.time()
    actual_duration = end_time - start_time
    rps = request_count / actual_duration  # 每秒请求数
    
    print(f"📊 压力测试结果:")
    print(f"  测试时长: {actual_duration:.1f}s")
    print(f"  总请求数: {request_count}")
    print(f"  成功请求: {success_count}")
    print(f"  失败请求: {request_count - success_count}")
    print(f"  每秒请求数: {rps:.1f} RPS")
    print(f"  成功率: {(success_count/request_count*100):.1f}%")
    
    return success_count > 0

async def main():
    """主测试函数"""
    print("🚀 开始代理服务性能测试")
    print("=" * 60)
    
    success_count = 0
    total_tests = 2
    
    # 并发测试
    if await concurrent_test():
        success_count += 1
        print("✅ 并发测试通过")
    else:
        print("❌ 并发测试失败")
    
    # 压力测试
    if stress_test():
        success_count += 1
        print("✅ 压力测试通过")
    else:
        print("❌ 压力测试失败")
    
    print("\n" + "=" * 60)
    print(f"🏁 性能测试完成: {success_count}/{total_tests} 通过")
    
    return success_count == total_tests

if __name__ == "__main__":
    asyncio.run(main())
