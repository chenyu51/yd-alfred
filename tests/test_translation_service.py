"""
翻译服务测试
"""
import unittest
from unittest.mock import Mock
from datetime import datetime
from src.translation_service import TranslationService
from src.models import TranslationResult


class TestTranslationService(unittest.TestCase):
    """翻译服务测试类"""
    
    def setUp(self):
        """测试前准备"""
        self.mock_api_client = Mock()
        self.mock_config_manager = Mock()
        self.service = TranslationService(self.mock_api_client, self.mock_config_manager)
    
    def test_detect_language_chinese(self):
        """测试中文语言检测"""
        test_cases = [
            "你好世界",
            "这是一个测试",
            "中文测试文本",
            "你好 world",  # 中文为主
        ]
        
        for text in test_cases:
            with self.subTest(text=text):
                result = self.service.detect_language(text)
                self.assertEqual(result, 'zh')
    
    def test_detect_language_english(self):
        """测试英文语言检测"""
        test_cases = [
            "hello world",
            "this is a test",
            "English test text",
            "hello 世界",  # 英文为主
        ]
        
        for text in test_cases:
            with self.subTest(text=text):
                result = self.service.detect_language(text)
                self.assertEqual(result, 'en')
    
    def test_detect_language_mixed(self):
        """测试混合语言检测"""
        test_cases = [
            "hello 你好 world 世界",
            "this is 测试 text",
            "English 和 中文 mixed",
        ]
        
        for text in test_cases:
            with self.subTest(text=text):
                result = self.service.detect_language(text)
                self.assertIn(result, ['mixed', 'zh', 'en'])  # 可能被归类为任一种
    
    def test_detect_language_empty_or_unknown(self):
        """测试空文本或未知语言检测"""
        test_cases = [
            "",
            "   ",
            "123456",
            "!@#$%^",
        ]
        
        for text in test_cases:
            with self.subTest(text=text):
                result = self.service.detect_language(text)
                self.assertEqual(result, 'unknown')
    
    def test_get_translation_direction_chinese_to_english(self):
        """测试中文到英文翻译方向"""
        text = "你好世界"
        from_lang, to_lang = self.service.get_translation_direction(text)
        
        self.assertEqual(from_lang, 'zh')
        self.assertEqual(to_lang, 'en')
    
    def test_get_translation_direction_english_to_chinese(self):
        """测试英文到中文翻译方向"""
        text = "hello world"
        from_lang, to_lang = self.service.get_translation_direction(text)
        
        self.assertEqual(from_lang, 'en')
        self.assertEqual(to_lang, 'zh')
    
    def test_get_translation_direction_mixed_chinese_dominant(self):
        """测试混合语言（中文为主）翻译方向"""
        text = "你好 hello 世界 world 测试"  # 中文字符更多
        from_lang, to_lang = self.service.get_translation_direction(text)
        
        self.assertEqual(from_lang, 'zh')
        self.assertEqual(to_lang, 'en')
    
    def test_get_translation_direction_mixed_english_dominant(self):
        """测试混合语言（英文为主）翻译方向"""
        text = "hello world 你好"  # 英文字符更多
        from_lang, to_lang = self.service.get_translation_direction(text)
        
        self.assertEqual(from_lang, 'en')
        self.assertEqual(to_lang, 'zh')
    
    def test_is_chinese_text(self):
        """测试中文文本判断"""
        self.assertTrue(self.service.is_chinese_text("你好世界"))
        self.assertFalse(self.service.is_chinese_text("hello world"))
    
    def test_is_english_text(self):
        """测试英文文本判断"""
        self.assertTrue(self.service.is_english_text("hello world"))
        self.assertFalse(self.service.is_english_text("你好世界"))
    
    def test_validate_text_length_valid(self):
        """测试有效文本长度验证"""
        valid_text = "hello world"
        is_valid, error = self.service.validate_text_length(valid_text)
        
        self.assertTrue(is_valid)
        self.assertIsNone(error)
    
    def test_validate_text_length_empty(self):
        """测试空文本验证"""
        is_valid, error = self.service.validate_text_length("")
        
        self.assertFalse(is_valid)
        self.assertEqual(error, "文本不能为空")
    
    def test_validate_text_length_whitespace_only(self):
        """测试只包含空白字符的文本验证"""
        is_valid, error = self.service.validate_text_length("   \n\t  ")
        
        self.assertFalse(is_valid)
        self.assertEqual(error, "文本不能只包含空白字符")
    
    def test_validate_text_length_too_long(self):
        """测试过长文本验证"""
        long_text = "a" * 5001  # 超过5000字符限制
        is_valid, error = self.service.validate_text_length(long_text)
        
        self.assertFalse(is_valid)
        self.assertEqual(error, "文本长度超过5000字符限制")
    
    def test_translate_success(self):
        """测试翻译成功"""
        # 模拟API客户端返回成功结果
        self.mock_api_client.translate.return_value = {
            'errorCode': '0',
            'translation': ['你好'],
            'query': 'hello'
        }
        self.mock_api_client.parse_response.return_value = {
            'success': True,
            'translation': '你好',
            'original': 'hello'
        }
        
        result = self.service.translate("hello")
        
        self.assertTrue(result.success)
        self.assertEqual(result.original_text, "hello")
        self.assertEqual(result.translated_text, "你好")
        self.assertEqual(result.from_language, "en")
        self.assertEqual(result.to_language, "zh")
        self.assertIsInstance(result.timestamp, datetime)
    
    def test_translate_failure(self):
        """测试翻译失败"""
        # 模拟API客户端返回失败结果
        self.mock_api_client.translate.return_value = {
            'errorCode': '101'
        }
        self.mock_api_client.parse_response.return_value = {
            'success': False,
            'error_message': 'API密钥无效'
        }
        
        result = self.service.translate("hello")
        
        self.assertFalse(result.success)
        self.assertEqual(result.original_text, "hello")
        self.assertEqual(result.translated_text, "")
        self.assertEqual(result.error_message, "API密钥无效")
    
    def test_translate_empty_text(self):
        """测试翻译空文本"""
        result = self.service.translate("")
        
        self.assertFalse(result.success)
        self.assertEqual(result.error_message, "输入文本为空")
    
    def test_translate_with_cache(self):
        """测试翻译缓存功能"""
        # 第一次翻译
        self.mock_api_client.translate.return_value = {
            'errorCode': '0',
            'translation': ['你好']
        }
        self.mock_api_client.parse_response.return_value = {
            'success': True,
            'translation': '你好'
        }
        
        result1 = self.service.translate("hello")
        
        # 第二次翻译相同文本，应该使用缓存
        result2 = self.service.translate("hello")
        
        # API客户端应该只被调用一次
        self.mock_api_client.translate.assert_called_once()
        
        # 两次结果应该相同（除了时间戳）
        self.assertEqual(result1.original_text, result2.original_text)
        self.assertEqual(result1.translated_text, result2.translated_text)
    
    def test_clear_cache(self):
        """测试清空缓存"""
        # 先进行一次翻译以填充缓存
        self.mock_api_client.translate.return_value = {'errorCode': '0'}
        self.mock_api_client.parse_response.return_value = {
            'success': True,
            'translation': '你好'
        }
        
        self.service.translate("hello")
        self.assertGreater(self.service.get_cache_size(), 0)
        
        # 清空缓存
        self.service.clear_cache()
        self.assertEqual(self.service.get_cache_size(), 0)
    
    def test_cache_size_limit(self):
        """测试缓存大小限制"""
        # 模拟成功的翻译响应
        self.mock_api_client.translate.return_value = {'errorCode': '0'}
        self.mock_api_client.parse_response.return_value = {
            'success': True,
            'translation': 'translated'
        }
        
        # 添加超过100个缓存项
        for i in range(105):
            self.service.translate(f"text_{i}")
        
        # 缓存大小应该不超过100
        self.assertLessEqual(self.service.get_cache_size(), 100)


if __name__ == '__main__':
    unittest.main()