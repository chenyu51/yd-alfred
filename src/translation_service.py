"""
翻译服务核心逻辑
"""
import re
from datetime import datetime
from typing import Tuple, Optional
from .interfaces import ITranslationService, IYoudaoAPIClient, IConfigManager
from .models import TranslationResult


class TranslationService(ITranslationService):
    """翻译服务实现"""
    
    def __init__(self, api_client: IYoudaoAPIClient, config_manager: IConfigManager):
        """初始化翻译服务
        
        Args:
            api_client: API客户端
            config_manager: 配置管理器
        """
        self.api_client = api_client
        self.config_manager = config_manager
        self._translation_cache = {}  # 简单的内存缓存
    
    def translate(self, text: str) -> TranslationResult:
        """翻译文本
        
        Args:
            text: 要翻译的文本
            
        Returns:
            TranslationResult: 翻译结果
        """
        if not text or not text.strip():
            return TranslationResult(
                original_text=text,
                translated_text="",
                from_language="",
                to_language="",
                timestamp=datetime.now(),
                success=False,
                error_message="输入文本为空"
            )
        
        text = text.strip()
        
        # 检查缓存
        cache_key = f"{text}"
        if cache_key in self._translation_cache:
            cached_result = self._translation_cache[cache_key]
            # 返回新的时间戳但保持其他信息
            return TranslationResult(
                original_text=cached_result.original_text,
                translated_text=cached_result.translated_text,
                from_language=cached_result.from_language,
                to_language=cached_result.to_language,
                timestamp=datetime.now(),
                success=cached_result.success,
                error_message=cached_result.error_message
            )
        
        # 检测语言和翻译方向
        from_lang, to_lang = self.get_translation_direction(text)
        
        # 调用API进行翻译
        api_response = self.api_client.translate(text, from_lang, to_lang)
        parsed_result = self.api_client.parse_response(api_response)
        
        if parsed_result['success']:
            result = TranslationResult(
                original_text=text,
                translated_text=parsed_result['translation'],
                from_language=from_lang,
                to_language=to_lang,
                timestamp=datetime.now(),
                success=True
            )
        else:
            result = TranslationResult(
                original_text=text,
                translated_text="",
                from_language=from_lang,
                to_language=to_lang,
                timestamp=datetime.now(),
                success=False,
                error_message=parsed_result['error_message']
            )
        
        # 缓存结果（只缓存成功的结果）
        if result.success:
            self._translation_cache[cache_key] = result
            
            # 限制缓存大小
            if len(self._translation_cache) > 100:
                # 移除最旧的条目
                oldest_key = next(iter(self._translation_cache))
                del self._translation_cache[oldest_key]
        
        return result
    
    def detect_language(self, text: str) -> str:
        """检测语言
        
        Args:
            text: 要检测的文本
            
        Returns:
            str: 语言代码 ('zh', 'en', 'mixed', 'unknown')
        """
        if not text or not text.strip():
            return 'unknown'
        
        text = text.strip()
        
        # 统计中文字符数量
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
        
        # 统计英文字符数量（字母）
        english_chars = len(re.findall(r'[a-zA-Z]', text))
        
        # 总字符数（排除空格和标点）
        total_chars = chinese_chars + english_chars
        
        if total_chars == 0:
            return 'unknown'
        
        # 计算比例
        chinese_ratio = chinese_chars / total_chars
        english_ratio = english_chars / total_chars
        
        # 判断主要语言
        if chinese_ratio > 0.7:
            return 'zh'
        elif english_ratio > 0.7:
            return 'en'
        elif chinese_ratio > 0.3 and english_ratio > 0.3:
            return 'mixed'
        elif chinese_ratio > english_ratio:
            return 'zh'
        elif english_ratio > chinese_ratio:
            return 'en'
        else:
            return 'unknown'
    
    def get_translation_direction(self, text: str) -> Tuple[str, str]:
        """获取翻译方向
        
        Args:
            text: 要翻译的文本
            
        Returns:
            Tuple[str, str]: (源语言, 目标语言)
        """
        detected_lang = self.detect_language(text)
        
        if detected_lang == 'zh':
            return 'zh', 'en'
        elif detected_lang == 'en':
            return 'en', 'zh'
        elif detected_lang == 'mixed':
            # 对于混合语言，根据主要成分决定
            chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
            english_chars = len(re.findall(r'[a-zA-Z]', text))
            
            if chinese_chars >= english_chars:
                return 'zh', 'en'
            else:
                return 'en', 'zh'
        else:
            # 默认假设为英文翻译为中文
            return 'en', 'zh'
    
    def is_chinese_text(self, text: str) -> bool:
        """判断是否为中文文本
        
        Args:
            text: 要判断的文本
            
        Returns:
            bool: 是否为中文文本
        """
        return self.detect_language(text) == 'zh'
    
    def is_english_text(self, text: str) -> bool:
        """判断是否为英文文本
        
        Args:
            text: 要判断的文本
            
        Returns:
            bool: 是否为英文文本
        """
        return self.detect_language(text) == 'en'
    
    def clear_cache(self) -> None:
        """清空翻译缓存"""
        self._translation_cache.clear()
    
    def get_cache_size(self) -> int:
        """获取缓存大小"""
        return len(self._translation_cache)
    
    def validate_text_length(self, text: str) -> Tuple[bool, Optional[str]]:
        """验证文本长度
        
        Args:
            text: 要验证的文本
            
        Returns:
            Tuple[bool, Optional[str]]: (是否有效, 错误信息)
        """
        if not text:
            return False, "文本不能为空"
        
        # 有道API限制单次翻译文本长度为5000字符
        if len(text) > 5000:
            return False, "文本长度超过5000字符限制"
        
        # 检查是否只包含空白字符
        if not text.strip():
            return False, "文本不能只包含空白字符"
        
        return True, None