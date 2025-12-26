import requests
import json

# 测试健康检查端点
print("测试健康检查端点...")
response = requests.get("http://127.0.0.1:8000/api/health")
print(f"状态码: {response.status_code}")
print(f"响应内容: {response.json()}")
print()

# 测试获取测试用例列表
print("测试获取测试用例列表...")
response = requests.get("http://127.0.0.1:8000/api/test-cases")
print(f"状态码: {response.status_code}")
print(f"响应内容: {response.json()}")
print()

# 测试获取执行历史记录
print("测试获取执行历史记录...")
response = requests.get("http://127.0.0.1:8000/api/execution/histories")
print(f"状态码: {response.status_code}")
print(f"响应内容: {response.json()}")
print()

print("测试完成！")