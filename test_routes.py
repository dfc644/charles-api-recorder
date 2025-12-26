from flask import Flask
import requests

# 测试所有可用路由
try:
    response = requests.get('http://localhost:8000/')
    print(f"根路径状态码: {response.status_code}")
    print(f"根路径响应: {response.text}")
    
    # 测试健康检查接口
    response = requests.get('http://localhost:8000/api/health')
    print(f"\n健康检查状态码: {response.status_code}")
    print(f"健康检查响应: {response.text}")
    
    # 测试HAR统计接口
    response = requests.get('http://localhost:8000/api/har/stats')
    print(f"\nHAR统计状态码: {response.status_code}")
    print(f"HAR统计响应: {response.text}")
    
    # 测试测试用例接口
    response = requests.get('http://localhost:8000/api/test-cases')
    print(f"\n测试用例接口状态码: {response.status_code}")
    print(f"测试用例接口响应: {response.text[:200]}...")
    
except Exception as e:
    print(f"请求失败: {e}")
