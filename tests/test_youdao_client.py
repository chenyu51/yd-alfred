"""
有道API客户端测试
"""
import unittest
from unittest.mock import Mock, patch
import hashlib
import time
from src.youdao_client import YoudaoAPIClient


class TestYoudaoAPIClient(unittest.TestCase):
    """有道API客户端测试类"""
    
    def setUp(self):
        """测试前准备"""
        self.app_key = "PLACEHOLDER_APP_KEY_FOR_TESTING"
        self.app_secret = "PLACEHOLDER_APP_SECRET_FOR_TESTING"
        self.client = YoudaoAPIClient(self.app_key, self.app_secret)
    
    def test_generate_sign_short_text(self):
        """测试短文本签名生成"""
        text = "hello"
        salt = "test_salt"
        
        # 模拟时间
        with patch('time.time', return_value=1234567890):
            sign = self.client.generate_sign(text, salt)
            
            # 验证签名生成逻辑
            expected_str = self.app_key + text + salt + "1234567890" + self.app_secret
            expected_sign = hashlib.sha256(expected_str.encode('utf-8')).hexdigest()
            
            self.assertEqual(sign, expected_sign)
    
    def test_generate_sign_long_text(self):
        """测试长文本签名生成"""
        text = "this is a very long text that exceeds twenty characters"
        salt = "test_salt"
        
        with patch('time.time', return_value=1234567890):
            sign = self.client.generate_sign(text, salt)
            
            # 对于长文本，input应该是前10个字符+长度+后10个字符
            input_text = text[:10] + str(len(text)) + text[-10:]
            expected_str = self.app_key + input_text + salt + "1234567890" + self.app_secret
            expected_sign = hashlib.sha256(expected_str.encode('utf-8')).hexdigest()
            
            self.assertEqual(sign, expected_sign)
    
    def test_build_request_params(self):
        """测试请求参数构建"""
        text = "hello"
        from_lang = "en"
        to_lang = "zh"
        
        with patch('uuid.uuid4', return_value=Mock()), \
             patch('time.time', return_value=1234567890):
            
            params = self.client.build_request_params(text, from_lang, to_lang)
            
            # 验证必需参数
            self.assertEqual(params['q'], text)
            self.assertEqual(params['from'], from_lang)
            self.assertEqual(params['to'], to_lang)
            self.assertEqual(params['appKey'], self.app_key)
            self.assertEqual(params['signType'], 'v3')
            self.assertEqual(params['curtime'], '1234567890')
            self.assertIn('salt', params)
            self.assertIn('sign', params)
    
    def test_parse_response_success(self):
        """测试成功响应解析"""
        response = {
            'errorCode': '0',
            'translation': ['你好'],
            'query': 'hello',
            'l': 'en2zh-CHS'
        }
        
        result = self.client.parse_response(response)
        
        self.assertTrue(result['success'])
        self.assertEqual(result['translation'], '你好')
        self.assertEqual(result['original'], 'hello')
        self.assertEqual(result['from'], 'en')
        self.assertEqual(result['to'], 'zh-CHS')
    
    def test_parse_response_error(self):
        """测试错误响应解析"""
        response = {
            'errorCode': '101',
            'query': 'hello'
        }
        
        result = self.client.parse_response(response)
        
        self.assertFalse(result['success'])
        self.assertEqual(result['error_code'], '101')
        self.assertEqual(result['error_message'], 'API密钥无效')
        self.assertEqual(result['original'], 'hello')
    
    def test_should_retry(self):
        """测试重试判断"""
        # 应该重试的错误
        self.assertTrue(self.client._should_retry('303'))
        self.assertTrue(self.client._should_retry('411'))
        self.assertTrue(self.client._should_retry('timeout'))
        self.assertTrue(self.client._should_retry('connection_error'))
        
        # 不应该重试的错误
        self.assertFalse(self.client._should_retry('101'))
        self.assertFalse(self.client._should_retry('102'))
        self.assertFalse(self.client._should_retry('401'))
    
    @patch('requests.post')
    def test_translate_success(self, mock_post):
        """测试翻译成功"""
        mock_response = Mock()
        mock_response.json.return_value = {
            'errorCode': '0',
            'translation': ['你好'],
            'query': 'hello',
            'l': 'en2zh-CHS'
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        
        result = self.client.translate("hello", "en", "zh")
        
        self.assertEqual(result['errorCode'], '0')
        self.assertEqual(result['translation'], ['你好'])
    
    @patch('requests.post')
    def test_translate_timeout_with_retry(self, mock_post):
        """测试超时重试"""
        import requests
        
        # 前两次超时，第三次成功
        mock_post.side_effect = [
            requests.exceptions.Timeout(),
            requests.exceptions.Timeout(),
            Mock(json=lambda: {'errorCode': '0', 'translation': ['你好']}, raise_for_status=lambda: None)
        ]
        
        with patch('time.sleep'):  # 跳过实际睡眠
            result = self.client.translate("hello", "en", "zh")
        
        self.assertEqual(result['errorCode'], '0')
        self.assertEqual(mock_post.call_count, 3)
    
    @patch('requests.post')
    def test_translate_max_retries_exceeded(self, mock_post):
        """测试超过最大重试次数"""
        import requests
        
        # 所有请求都超时
        mock_post.side_effect = requests.exceptions.Timeout()
        
        with patch('time.sleep'):  # 跳过实际睡眠
            result = self.client.translate("hello", "en", "zh")
        
        self.assertEqual(result['errorCode'], 'timeout')
        self.assertEqual(mock_post.call_count, 4)  # 1次初始请求 + 3次重试
    
    @patch('requests.post')
    def test_translate_connection_error(self, mock_post):
        """测试连接错误"""
        import requests
        
        mock_post.side_effect = requests.exceptions.ConnectionError()
        
        with patch('time.sleep'):
            result = self.client.translate("hello", "en", "zh")
        
        self.assertEqual(result['errorCode'], 'connection_error')
        self.assertIn('网络连接失败', result['error'])
    
    @patch('requests.post')
    def test_test_connection_success(self, mock_post):
        """测试连接测试成功"""
        mock_response = Mock()
        mock_response.json.return_value = {
            'errorCode': '0',
            'translation': ['你好']
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        
        result = self.client.test_connection()
        
        self.assertTrue(result['success'])
        self.assertEqual(result['message'], 'API连接正常')
    
    @patch('requests.post')
    def test_test_connection_failure(self, mock_post):
        """测试连接测试失败"""
        mock_response = Mock()
        mock_response.json.return_value = {
            'errorCode': '101',
            'error': 'API密钥无效'
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        
        result = self.client.test_connection()
        
        self.assertFalse(result['success'])
        self.assertEqual(result['error_code'], '101')
        self.assertIn('API测试失败', result['message'])


if __name__ == '__main__':
    unittest.main()