import json
import re
import os
from urllib.parse import urlparse
from datetime import datetime

class CharlesAPIRecorder:
    def __init__(self, har_file_path):
        self.har_file = har_file_path
        self.requests_data = []
        self.base_urls = set()
        
    def parse_har(self):
        """解析HAR文件"""
        try:
            with open(self.har_file, 'r', encoding='utf-8') as f:
                har_data = json.load(f)
        except Exception as e:
            raise ValueError(f'HAR文件解析失败: {e}')
        
        entries = har_data.get('log', {}).get('entries', [])
        print(f'📊 找到 {len(entries)} 个请求记录')
        
        for i, entry in enumerate(entries):
            try:
                request_data = self._extract_request_data(entry, i+1)
                if request_data:
                    self.requests_data.append(request_data)
                    parsed_url = urlparse(request_data['url'])
                    self.base_urls.add(f'{parsed_url.scheme}://{parsed_url.netloc}')
            except Exception as e:
                print(f'⚠️ 跳过请求 #{i+1}: {e}')
                continue
        
        print(f'✅ 成功解析 {len(self.requests_data)} 个有效请求')
        return self.requests_data
    
    def _extract_request_data(self, entry, index):
        """提取请求数据"""
        request = entry['request']
        response = entry.get('response', {})
        
        # 清洗头部 - 关键修复Windows兼容性
        clean_headers = self._sanitize_headers(request.get('headers', []))
        
        # 处理请求体
        body_data = self._extract_body(request.get('postData', {}))
        
        url = request.get('url', '')
        if not url.startswith('http'):
            return None
        
        return {
            'index': index,
            'method': request.get('method', 'GET'),
            'url': url,
            'headers': clean_headers,
            'body': body_data,
            'status_code': response.get('status', 200),
            'response_time': entry.get('time', 0)
        }
    
    def _sanitize_headers(self, raw_headers):
        """清洗请求头 - 移除HTTP/2伪头部"""
        clean_headers = {}
        cookies = []
        
        # HTTP/2伪头部黑名单
        PSEUDO_HEADERS = {':method', ':authority', ':scheme', ':path', ':status', ':protocol'}
        
        for header in raw_headers:
            name = header.get('name', '').strip()
            value = header.get('value', '').strip()
            
            # 过滤伪头部
            if name.startswith(':') or name.lower() in PSEUDO_HEADERS:
                print(f'🚫 过滤伪头部: {name}')
                continue
            
            # 过滤Charles特定头
            if 'charles' in name.lower():
                continue
            
            # Cookie特殊处理
            if name.lower() == 'cookie':
                cookies.append(value)
            else:
                # 清理非法字符 - Windows路径兼容
                clean_name = re.sub(r'[^\w\-]', '_', name)
                clean_headers[clean_name] = value
        
        # 合并Cookie
        if cookies:
            clean_headers['Cookie'] = '; '.join(cookies)
        
        return clean_headers
    
    def _extract_body(self, post_data):
        """提取请求体数据"""
        if not post_data:
            return None
        
        text = post_data.get('text', '')
        mime_type = post_data.get('mimeType', '')
        
        if 'application/json' in mime_type:
            try:
                return json.loads(text)
            except:
                return text
        elif 'application/x-www-form-urlencoded' in mime_type:
            # 简单解析表单数据
            from urllib.parse import parse_qs
            try:
                return dict(parse_qs(text))
            except:
                return text
        else:
            return text
    
    def generate_code(self, config=None):
        """生成测试代码"""
        config = config or {}
        
        # 生成文件头部 - Windows换行符兼容
        script = f'''"""
Charles API自动化测试脚本 (Windows兼容版)
生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
请求总数: {len(self.requests_data)}
基础URL: {', '.join(self.base_urls)}

使用方法:
1. 安装依赖: pip install requests pytest
2. 运行测试: python -m pytest {__file__} -v
"""

import requests
import pytest
import json
import time
import sys
import os

# Windows环境设置
if sys.platform.startswith('win'):
    # 设置控制台编码
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer)

class TestCharlesAPI:
    def setup_method(self):
        """测试初始化"""
        self.session = requests.Session()
        self.session.timeout = 30
        
        # 添加通用请求头
        self.session.headers.update({{
            'User-Agent': 'Charles-API-Recorder/1.0 (Windows)'
        }})
        
        # Windows SSL证书验证设置
        self.session.verify = True
        
    def teardown_method(self):
        """测试清理"""
        if hasattr(self, 'session'):
            self.session.close()

'''
        
        # 生成测试方法
        for req_data in self.requests_data:
            script += self._generate_test_method(req_data)
        
        # 添加Windows兼容的辅助方法
        script += '''

    def _make_request(self, method, url, headers=None, **kwargs):
        """统一请求方法 - Windows优化版"""
        try:
            print(f'🔄 准备发送请求: {method.upper()} {url}')
            
            start_time = time.time()
            response = self.session.request(
                method=method,
                url=url,
                headers=headers or {},
                **kwargs
            )
            elapsed_time = time.time() - start_time
            
            print(f'📡 {method.upper()} {url}')
            print(f'📊 状态码: {response.status_code}, 耗时: {elapsed_time:.2f}s')
            print(f'📄 响应大小: {len(response.content)} bytes')
            
            return response
            
        except requests.exceptions.InvalidHeader as e:
            print(f'❌ 请求头错误: {e}')
            pytest.fail(f'请求头错误: {e}')
        except requests.exceptions.SSLError as e:
            print(f'❌ SSL证书错误: {e}')
            print('💡 提示: 可以在代码中添加 verify=False 参数跳过SSL验证')
            pytest.fail(f'SSL错误: {e}')
        except requests.exceptions.ConnectionError as e:
            print(f'❌ 连接错误: {e}')
            pytest.fail(f'连接错误: {e}')
        except requests.exceptions.RequestException as e:
            print(f'❌ 请求失败: {e}')
            pytest.fail(f'请求失败: {e}')

# Windows环境下直接运行
if __name__ == "__main__":
    print('🚀 Charles录制的API测试 (Windows版)')
    print('=' * 50)
    
    # 检查依赖
    try:
        import pytest
        print('✅ pytest 已安装')
    except ImportError:
        print('❌ pytest 未安装, 请运行: pip install pytest')
        sys.exit(1)
    
    try:
        import requests
        print('✅ requests 已安装')
    except ImportError:
        print('❌ requests 未安装, 请运行: pip install requests')
        sys.exit(1)
    
    print('=' * 50)
    
    # 运行测试
    import subprocess
    
    try:
        cmd = [sys.executable, '-m', 'pytest', __file__, '-v', '--tb=short']
        print(f'📋 执行命令: {" ".join(cmd)}')
        
        result = subprocess.run(cmd, 
                              capture_output=True, 
                              text=True, 
                              encoding='utf-8',
                              shell=True)  # Windows下需要shell=True
        
        print('📊 测试结果:')
        print(result.stdout)
        
        if result.stderr:
            print('⚠️ 错误信息:')
            print(result.stderr)
            
        print(f'📋 测试完成, 退出码: {result.returncode}')
            
    except Exception as e:
        print(f'❌ 运行失败: {e}')
        print('💡 请手动运行: python -m pytest this_file.py -v')
'''
        
        return script
    
    def _generate_test_method(self, req_data):
        """生成单个测试方法"""
        # 生成方法名 - Windows文件名兼容
        method_name = f'test_{req_data["method"].lower()}_{req_data["index"]:03d}'
        
        # 从URL路径生成描述性后缀
        url_path = urlparse(req_data['url']).path
        path_suffix = re.sub(r'[^\w]', '_', url_path)[:30]  # 限制长度
        if path_suffix and path_suffix != '_':
            method_name += f'_{path_suffix.strip("_")}'
        
        # 处理请求体参数
        body_param = ''
        if req_data['body']:
            if isinstance(req_data['body'], dict):
                # Windows换行符处理
                json_str = json.dumps(req_data['body'], indent=12, ensure_ascii=False)
                body_param = f',\n            json={json_str}'
            else:
                body_param = f',\n            data={repr(req_data["body"])}'
        
        return f'''
    def {method_name}(self):
        """
        测试: {req_data['method']} {req_data['url']}
        预期状态码: {req_data['status_code']}
        生成索引: {req_data['index']}
        """
        url = "{req_data['url']}"
        headers = {json.dumps(req_data['headers'], indent=8, ensure_ascii=False)}
        
        print(f'🎯 测试目标: {{url}}')
        
        response = self._make_request(
            method="{req_data['method'].lower()}",
            url=url,
            headers=headers{body_param}
        )
        
        # 基础状态码断言
        assert response.status_code == {req_data['status_code']}, \\
            f'期望状态码 {req_data['status_code']}，实际收到 {{response.status_code}}'
        
        # 响应时间断言（30秒超时）
        assert response.elapsed.total_seconds() < 30, \\
            f'响应时间过长: {{response.elapsed.total_seconds():.2f}}秒'
        
        # 尝试解析JSON响应
        content_type = response.headers.get('content-type', '')
        if 'application/json' in content_type:
            try:
                json_data = response.json()
                print(f'📄 JSON响应字段数: {{len(json_data) if isinstance(json_data, dict) else "非对象类型"}}')
                
                # 检查常见的错误字段
                if isinstance(json_data, dict):
                    if 'error' in json_data and json_data['error']:
                        print(f'⚠️ 接口返回错误: {{json_data["error"]}}')
                    elif 'message' in json_data:
                        print(f'💬 返回消息: {{json_data["message"]}}')
                    elif 'code' in json_data:
                        print(f'📋 返回码: {{json_data["code"]}}')
                        
            except json.JSONDecodeError as e:
                print(f'📄 JSON解析失败: {{e}}')
                print(f'📄 原始响应长度: {{len(response.text)}} 字符')
        else:
            print(f'📄 响应类型: {{content_type}}')
            print(f'📄 响应长度: {{len(response.text)}} 字符')
        
        print(f'✅ 测试通过: {method_name}')
        print('-' * 50)
        
        return response
'''
