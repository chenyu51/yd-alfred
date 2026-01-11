#!/usr/bin/env python3
"""
独立版Alfred入口 - 无依赖导入
"""
import sys
import json
import os
import hashlib
import time
import uuid
import http_client as requests
from datetime import datetime
from dataclasses import dataclass
from typing import Tuple, Optional

# 数据模型
@dataclass
class Config:
    app_key: str
    app_secret: str
    api_url: str = "https://openapi.youdao.com/api"
    timeout: int = 5
    max_history: int = 10

@dataclass
class TranslationResult:
    original_text: str
    translated_text: str
    from_language: str
    to_language: str
    timestamp: datetime
    success: bool
    error_message: Optional[str] = None

# 配置管理
class ConfigManager:
    def __init__(self):
        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.config_path = os.path.join(current_dir, "config", "config.json")
        self.config_dir = os.path.dirname(self.config_path)
        os.makedirs(self.config_dir, exist_ok=True)
    
    def load_config(self) -> Config:
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                return Config(
                    app_key=config_data.get('app_key', ''),
                    app_secret=config_data.get('app_secret', ''),
                    api_url=config_data.get('api_url', 'https://openapi.youdao.com/api'),
                    timeout=config_data.get('timeout', 5),
                    max_history=config_data.get('max_history', 10)
                )
            else:
                # 创建默认配置
                default_config = Config(
                    app_key='',
                    app_secret=''
                )
                self.save_config(default_config)
                return default_config
        except Exception:
            return Config(
                app_key='',
                app_secret=''
            )
    
    def save_config(self, config: Config) -> bool:
        try:
            config_data = {
                'app_key': config.app_key,
                'app_secret': config.app_secret,
                'api_url': config.api_url,
                'timeout': config.timeout,
                'max_history': config.max_history
            }
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)
            return True
        except:
            return False
    
    def validate_credentials(self) -> bool:
        config = self.load_config()
        return (config.app_key and config.app_secret and 
                len(config.app_key) > 10 and len(config.app_secret) > 10)

# API客户端
class YoudaoAPIClient:
    def __init__(self, app_key: str, app_secret: str):
        self.app_key = app_key
        self.app_secret = app_secret
        self.api_url = "https://openapi.youdao.com/api"
        self.timeout = 5
    
    def generate_sign(self, text: str, salt: str) -> str:
        if len(text) <= 20:
            input_text = text
        else:
            input_text = text[:10] + str(len(text)) + text[-10:]
        
        curtime = str(int(time.time()))
        sign_str = self.app_key + input_text + salt + curtime + self.app_secret
        return hashlib.sha256(sign_str.encode('utf-8')).hexdigest()
    
    def translate(self, text: str, from_lang: str, to_lang: str) -> dict:
        try:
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
            
            response = requests.post(
                self.api_url,
                data=params,
                timeout=self.timeout,
                headers={'Content-Type': 'application/x-www-form-urlencoded'}
            )
            
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"errorCode": "request_error", "error": str(e)}

# 翻译服务
class TranslationService:
    def __init__(self, api_client: YoudaoAPIClient):
        self.api_client = api_client
    
    def detect_language(self, text: str) -> str:
        import re
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
        english_chars = len(re.findall(r'[a-zA-Z]', text))
        total_chars = chinese_chars + english_chars
        
        if total_chars == 0:
            return 'unknown'
        
        chinese_ratio = chinese_chars / total_chars
        return 'zh' if chinese_ratio > 0.5 else 'en'
    
    def translate(self, text: str) -> TranslationResult:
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
        detected_lang = self.detect_language(text)
        
        if detected_lang == 'zh':
            from_lang, to_lang = 'zh', 'en'
        else:
            from_lang, to_lang = 'en', 'zh'
        
        api_response = self.api_client.translate(text, from_lang, to_lang)
        
        if api_response.get('errorCode') == '0':
            translation = api_response.get('translation', [])
            return TranslationResult(
                original_text=text,
                translated_text=translation[0] if translation else '',
                from_language=from_lang,
                to_language=to_lang,
                timestamp=datetime.now(),
                success=True
            )
        else:
            error_messages = {
                '101': 'API密钥无效',
                '102': '不支持的语言类型',
                '103': '翻译文本过长',
                '401': '账户已经欠费',
                '411': '访问频率受限',
                'request_error': '网络请求失败'
            }
            error_code = str(api_response.get('errorCode', 'unknown'))
            error_message = error_messages.get(error_code, f'翻译失败: {error_code}')
            
            return TranslationResult(
                original_text=text,
                translated_text="",
                from_language=from_lang,
                to_language=to_lang,
                timestamp=datetime.now(),
                success=False,
                error_message=error_message
            )

def main():
    """主函数"""
    try:
        query = sys.argv[1] if len(sys.argv) > 1 else ""
        
        if not query.strip():
            # 空查询
            result = {
                "items": [{
                    "uid": "help",
                    "title": "有道翻译 - Youdao Translator",
                    "subtitle": "输入文本进行翻译，例如：yd hello 或 yd 你好",
                    "arg": "",
                    "valid": False
                }]
            }
        else:
            # 翻译功能
            try:
                config_manager = ConfigManager()
                config = config_manager.load_config()
                
                if not config_manager.validate_credentials():
                    result = {
                        "items": [{
                            "uid": "config_error",
                            "title": "配置错误",
                            "subtitle": "API密钥未配置或无效",
                            "arg": "",
                            "valid": False
                        }]
                    }
                else:
                    api_client = YoudaoAPIClient(config.app_key, config.app_secret)
                    translation_service = TranslationService(api_client)
                    
                    translation_result = translation_service.translate(query.strip())
                    
                    if translation_result.success:
                        # 语言显示
                        lang_map = {'zh': '中文', 'en': '英文'}
                        from_lang = lang_map.get(translation_result.from_language, translation_result.from_language)
                        to_lang = lang_map.get(translation_result.to_language, translation_result.to_language)
                        
                        result = {
                            "items": [{
                                "uid": "translation_result",
                                "title": translation_result.translated_text,
                                "subtitle": f"{translation_result.original_text} ({from_lang} → {to_lang})",
                                "arg": translation_result.translated_text,
                                "valid": True
                            }]
                        }
                    else:
                        result = {
                            "items": [{
                                "uid": "translation_error",
                                "title": "翻译失败",
                                "subtitle": translation_result.error_message or "未知错误",
                                "arg": "",
                                "valid": False
                            }]
                        }
                        
            except Exception as e:
                result = {
                    "items": [{
                        "uid": "system_error",
                        "title": "系统错误",
                        "subtitle": str(e),
                        "arg": "",
                        "valid": False
                    }]
                }
        
        print(json.dumps(result, ensure_ascii=False))
        
    except Exception as e:
        # 最终错误处理
        error_result = {
            "items": [{
                "uid": "fatal_error",
                "title": "致命错误",
                "subtitle": str(e),
                "arg": "",
                "valid": False
            }]
        }
        print(json.dumps(error_result, ensure_ascii=False))

if __name__ == "__main__":
    main()
