import json
import re
from urllib.parse import urlparse
from typing import List, Dict, Optional

class HarParser:
    """HAR文件解析器"""
    
    def __init__(self, har_file_path: str):
        self.har_file = har_file_path
        self.requests_data = []
        self.base_urls = set()
        
    def parse(self) -> List[Dict]:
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
    
    def _extract_request_data(self, entry: Dict, index: int) -> Optional[Dict]:
        """提取单个请求数据"""
        request = entry['request']
        response = entry.get('response', {})
        
        # 清洗头部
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
    
    def _sanitize_headers(self, raw_headers: List[Dict]) -> Dict[str, str]:
        """清洗请求头"""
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
                # 清理非法字符
                clean_name = re.sub(r'[^\w\-]', '_', name)
                clean_headers[clean_name] = value
        
        # 合并Cookie
        if cookies:
            clean_headers['Cookie'] = '; '.join(cookies)
        
        return clean_headers
    
    def _extract_body(self, post_data: Dict) -> Optional[Dict]:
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