"""
有道翻译API客户端
"""
import hashlib
import time
import uuid
import http_client as requests
from typing import Dict, Any
from .interfaces import IYoudaoAPIClient


class YoudaoAPIClient(IYoudaoAPIClient):
    """有道翻译API客户端实现"""
    
    def __init__(self, app_key: str, app_secret: str, api_url: str = "https://openapi.youdao.com/api", timeout: int = 5, max_retries: int = 3):
        """初始化API客户端
        
        Args:
            app_key: 应用ID
            app_secret: 应用密钥
            api_url: API地址
            timeout: 请求超时时间
            max_retries: 最大重试次数
        """
        self.app_key = app_key
        self.app_secret = app_secret
        self.api_url = api_url
        self.timeout = timeout
        self.max_retries = max_retries
    
    def translate(self, text: str, from_lang: str, to_lang: str) -> Dict[str, Any]:
        """执行翻译
        
        Args:
            text: 要翻译的文本
            from_lang: 源语言
            to_lang: 目标语言
            
        Returns:
            Dict: API响应结果
        """
        last_error = None
        
        for attempt in range(self.max_retries + 1):
            try:
                params = self.build_request_params(text, from_lang, to_lang)
                
                response = requests.post(
                    self.api_url,
                    data=params,
                    timeout=self.timeout,
                    headers={'Content-Type': 'application/x-www-form-urlencoded'}
                )
                
                response.raise_for_status()
                result = response.json()
                
                # 检查API返回的错误码
                error_code = result.get('errorCode', '0')
                if error_code == '0':
                    return result
                elif self._should_retry(error_code):
                    if attempt < self.max_retries:
                        time.sleep(0.5 * (attempt + 1))  # 递增延迟
                        continue
                    else:
                        return result
                else:
                    return result
                    
            except requests.exceptions.Timeout as e:
                last_error = {"errorCode": "timeout", "error": "请求超时"}
                if attempt < self.max_retries:
                    time.sleep(1)
                    continue
            except requests.exceptions.ConnectionError as e:
                last_error = {"errorCode": "connection_error", "error": "网络连接失败"}
                if attempt < self.max_retries:
                    time.sleep(1)
                    continue
            except requests.exceptions.RequestException as e:
                last_error = {"errorCode": "request_error", "error": str(e)}
                if attempt < self.max_retries:
                    time.sleep(0.5)
                    continue
            except Exception as e:
                last_error = {"errorCode": "unknown_error", "error": str(e)}
                break
        
        return last_error or {"errorCode": "max_retries_exceeded", "error": "超过最大重试次数"}
    
    def generate_sign(self, text: str, salt: str) -> str:
        """生成签名
        
        Args:
            text: 要翻译的文本
            salt: 随机数
            
        Returns:
            str: 签名字符串
        """
        # 根据有道API文档，签名生成规则：
        # sign = sha256(应用ID + input + salt + curtime + 应用密钥)
        # 其中input为：
        # - 如果q长度<=20，则input=q
        # - 如果q长度>20，则input=q前10个字符+q长度+q后10个字符
        
        if len(text) <= 20:
            input_text = text
        else:
            input_text = text[:10] + str(len(text)) + text[-10:]
        
        curtime = str(int(time.time()))
        sign_str = self.app_key + input_text + salt + curtime + self.app_secret
        
        return hashlib.sha256(sign_str.encode('utf-8')).hexdigest()
    
    def build_request_params(self, text: str, from_lang: str, to_lang: str) -> Dict[str, str]:
        """构建请求参数
        
        Args:
            text: 要翻译的文本
            from_lang: 源语言
            to_lang: 目标语言
            
        Returns:
            Dict: 请求参数
        """
        salt = str(uuid.uuid4())
        curtime = str(int(time.time()))
        sign = self.generate_sign(text, salt)
        
        params = {
            'q': text,
            'from': from_lang,
            'to': to_lang,
            'appKey': self.app_key,
            'salt': salt,
            'sign': sign,
            'signType': 'v3',
            'curtime': curtime
        }
        
        return params
    
    def parse_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """解析API响应
        
        Args:
            response: API原始响应
            
        Returns:
            Dict: 解析后的结果
        """
        error_code = response.get('errorCode', '0')
        
        if error_code == '0':
            # 翻译成功
            translation = response.get('translation', [])
            return {
                'success': True,
                'translation': translation[0] if translation else '',
                'original': response.get('query', ''),
                'from': response.get('l', '').split('2')[0] if '2' in response.get('l', '') else '',
                'to': response.get('l', '').split('2')[1] if '2' in response.get('l', '') else ''
            }
        else:
            # 翻译失败
            error_messages = {
                '101': 'API密钥无效',
                '102': '不支持的语言类型',
                '103': '翻译文本过长',
                '104': '不支持的API类型',
                '105': '不支持的签名类型',
                '106': '不支持的响应类型',
                '107': '不支持的传输加密类型',
                '108': 'API密钥无效',
                '109': 'batchLog格式不正确',
                '110': '无相关服务的有效实例',
                '111': '开发者账号无效',
                '201': '解密失败',
                '202': '签名检验失败',
                '203': '访问IP地址不在可访问IP列表',
                '301': '辞典查询失败',
                '302': '翻译查询失败',
                '303': '服务端的其它异常',
                '401': '账户已经欠费',
                '411': '访问频率受限',
                'timeout': '请求超时，请重试',
                'connection_error': '网络连接失败，请检查网络',
                'request_error': '请求错误',
                'unknown_error': '未知错误'
            }
            
            error_message = error_messages.get(str(error_code), f'未知错误码: {error_code}')
            
            return {
                'success': False,
                'error_code': str(error_code),
                'error_message': error_message,
                'original': response.get('query', '')
            }
    
    def _should_retry(self, error_code: str) -> bool:
        """判断是否应该重试
        
        Args:
            error_code: 错误码
            
        Returns:
            bool: 是否应该重试
        """
        # 可重试的错误码
        retryable_errors = {
            '303',  # 服务端的其它异常
            '411',  # 访问频率受限
            'timeout',
            'connection_error',
            'request_error'
        }
        
        return str(error_code) in retryable_errors
    
    def test_connection(self) -> Dict[str, Any]:
        """测试API连接
        
        Returns:
            Dict: 测试结果
        """
        try:
            # 使用简单的文本测试连接
            result = self.translate("hello", "en", "zh")
            
            if result.get('errorCode') == '0':
                return {
                    'success': True,
                    'message': 'API连接正常'
                }
            else:
                return {
                    'success': False,
                    'error_code': result.get('errorCode'),
                    'message': f"API测试失败: {result.get('error', '未知错误')}"
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f'连接测试异常: {str(e)}'
            }
