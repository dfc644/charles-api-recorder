import requests

# 测试HAR文件统计接口
try:
    response = requests.get('http://localhost:8000/api/har/stats')
    print(f"状态码: {response.status_code}")
    print(f"响应内容: {response.text}")
except Exception as e:
    print(f"请求失败: {e}")
