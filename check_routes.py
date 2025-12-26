from backend.main import app

# 打印所有注册的路由
print("Flask应用注册的路由:")
print("=" * 50)
for rule in app.url_map.iter_rules():
    print(f"{rule}")
print("=" * 50)
