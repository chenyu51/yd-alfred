#!/usr/bin/env python3
"""
Alfred增强版入口 - 支持历史记录、多语言检测等高级功能
"""
import sys
import json
import os
import hashlib
import time
import uuid
import http_client as requests
from datetime import datetime
from dataclasses import dataclass, asdict
from typing import Optional, List
import re

DEFAULT_CONFIG = {
    "app_key": "",
    "app_secret": "",
    "api_url": "https://openapi.youdao.com/api",
    "timeout": 5,
    "max_history": 50,
}

# 数据模型
@dataclass
class TranslationResult:
    original_text: str
    translated_text: str
    from_language: str
    to_language: str
    timestamp: datetime
    success: bool
    error_message: Optional[str] = None

@dataclass
class HistoryItem:
    original: str
    translated: str
    from_lang: str
    to_lang: str
    timestamp: str

# 历史记录管理
class HistoryManager:
    def __init__(self, max_items: int = 50):
        self.max_items = max_items
        self.history_file = os.path.join(os.path.dirname(__file__), 'config', 'history.json')
        self._ensure_config_dir()
    
    def _ensure_config_dir(self):
        config_dir = os.path.dirname(self.history_file)
        if not os.path.exists(config_dir):
            os.makedirs(config_dir, exist_ok=True)
    
    def add_translation(self, result: TranslationResult):
        if not result.success:
            return
        
        history = self.get_history()
        
        # 创建新的历史项
        new_item = HistoryItem(
            original=result.original_text,
            translated=result.translated_text,
            from_lang=result.from_language,
            to_lang=result.to_language,
            timestamp=result.timestamp.isoformat()
        )
        
        # 检查是否已存在相同翻译
        for item in history:
            if item.original == new_item.original and item.translated == new_item.translated:
                return  # 不重复添加
        
        # 添加到历史记录开头
        history.insert(0, new_item)
        
        # 限制历史记录数量
        if len(history) > self.max_items:
            history = history[:self.max_items]
        
        # 保存历史记录
        self._save_history(history)
    
    def get_history(self) -> List[HistoryItem]:
        try:
            if os.path.exists(self.history_file):
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return [HistoryItem(**item) for item in data]
        except Exception:
            pass
        return []
    
    def _save_history(self, history: List[HistoryItem]):
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump([asdict(item) for item in history], f, ensure_ascii=False, indent=2)
        except Exception:
            pass
    
    def search_history(self, query: str) -> List[HistoryItem]:
        history = self.get_history()
        query_lower = query.lower()
        
        matches = []
        for item in history:
            if (query_lower in item.original.lower() or 
                query_lower in item.translated.lower()):
                matches.append(item)
        
        return matches[:10]  # 最多返回10个匹配项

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

# 增强翻译服务
class EnhancedTranslationService:
    def __init__(self, api_client: YoudaoAPIClient):
        self.api_client = api_client
        self.history_manager = HistoryManager()
    
    def detect_language(self, text: str) -> str:
        # 中文字符检测
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
        # 英文字符检测
        english_chars = len(re.findall(r'[a-zA-Z]', text))
        # 日文字符检测
        japanese_chars = len(re.findall(r'[\u3040-\u309f\u30a0-\u30ff]', text))
        # 韩文字符检测
        korean_chars = len(re.findall(r'[\uac00-\ud7af]', text))
        
        total_chars = chinese_chars + english_chars + japanese_chars + korean_chars
        
        if total_chars == 0:
            return 'unknown'
        
        # 计算各语言比例
        chinese_ratio = chinese_chars / total_chars
        japanese_ratio = japanese_chars / total_chars
        korean_ratio = korean_chars / total_chars
        
        if chinese_ratio > 0.3:
            return 'zh'
        elif japanese_ratio > 0.3:
            return 'ja'
        elif korean_ratio > 0.3:
            return 'ko'
        else:
            return 'en'
    
    def translate(self, text: str, target_lang: str = None) -> TranslationResult:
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
        
        # 确定目标语言
        if target_lang:
            to_lang = target_lang
            from_lang = detected_lang
        else:
            # 自动选择目标语言
            if detected_lang == 'zh':
                from_lang, to_lang = 'zh', 'en'
            elif detected_lang == 'ja':
                from_lang, to_lang = 'ja', 'zh'
            elif detected_lang == 'ko':
                from_lang, to_lang = 'ko', 'zh'
            else:
                from_lang, to_lang = 'en', 'zh'
        
        api_response = self.api_client.translate(text, from_lang, to_lang)
        
        if api_response.get('errorCode') == '0':
            translation = api_response.get('translation', [])
            result = TranslationResult(
                original_text=text,
                translated_text=translation[0] if translation else '',
                from_language=from_lang,
                to_language=to_lang,
                timestamp=datetime.now(),
                success=True
            )
            
            # 添加到历史记录
            self.history_manager.add_translation(result)
            return result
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

def get_api_credentials():
    """从Alfred环境变量获取API密钥"""
    app_key = os.environ.get('app_key', '').strip()
    app_secret = os.environ.get('app_secret', '').strip()
    if app_key and app_secret:
        return app_key, app_secret
    config = load_config_file()
    return config.get("app_key", "").strip(), config.get("app_secret", "").strip()


def get_config_path() -> str:
    return os.path.join(os.path.dirname(__file__), "config", "config.json")


def load_config_file() -> dict:
    config_path = get_config_path()
    if not os.path.exists(config_path):
        return dict(DEFAULT_CONFIG)
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        merged = dict(DEFAULT_CONFIG)
        merged.update(data if isinstance(data, dict) else {})
        return merged
    except Exception:
        return dict(DEFAULT_CONFIG)


def save_config_file(app_key: str, app_secret: str) -> bool:
    config_path = get_config_path()
    config_dir = os.path.dirname(config_path)
    os.makedirs(config_dir, exist_ok=True)
    try:
        config = load_config_file()
        config["app_key"] = app_key
        config["app_secret"] = app_secret
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False

def get_query_from_args():
    """从命令行参数获取查询内容"""
    if len(sys.argv) < 2:
        return ""
    
    query = sys.argv[1]
    if query == "{query}":
        return ""
    
    if len(sys.argv) > 2:
        query = " ".join(sys.argv[1:])
    
    return query

def format_language_name(lang_code: str) -> str:
    """格式化语言名称"""
    lang_map = {
        'zh': '中文',
        'en': '英文', 
        'ja': '日文',
        'ko': '韩文',
        'fr': '法文',
        'de': '德文',
        'es': '西班牙文',
        'ru': '俄文'
    }
    return lang_map.get(lang_code, lang_code)

def main():
    """主函数"""
    try:
        query = get_query_from_args()
        
        if not query.strip():
            # 空查询 - 显示帮助和最近历史
            history_manager = HistoryManager()
            recent_history = history_manager.get_history()[:3]
            
            items = [{
                "uid": "help",
                "title": "有道翻译 - Youdao Translator",
                "subtitle": "输入文本进行翻译，支持中英互译",
                "arg": "",
                "valid": False
            }]
            
            if recent_history:
                items.append({
                    "uid": "history_separator",
                    "title": "━━━ 最近翻译 ━━━",
                    "subtitle": "输入 'history' 查看完整历史记录",
                    "arg": "",
                    "valid": False
                })
                
                for item in recent_history:
                    from_lang = format_language_name(item.from_lang)
                    to_lang = format_language_name(item.to_lang)
                    items.append({
                        "uid": f"history_{item.timestamp}",
                        "title": item.translated,
                        "subtitle": f"{item.original} ({from_lang} → {to_lang})",
                        "arg": item.translated,
                        "valid": True
                    })
            
            result = {"items": items}
            
        elif query.strip().lower() == "config":
            # 配置检查
            app_key, app_secret = get_api_credentials()
            if app_key and app_secret and len(app_key) > 10 and len(app_secret) > 10:
                result = {
                    "items": [{
                        "uid": "config_ok",
                        "title": "✅ 配置状态：正常",
                        "subtitle": f"API密钥已配置 (App Key: {app_key[:10]}...)",
                        "arg": "config_ok",
                        "valid": True
                    }]
                }
            else:
                result = {
                    "items": [{
                        "uid": "config_error",
                        "title": "⚠️ 配置状态：需要配置",
                        "subtitle": "输入：yd config set <AppKey> <AppSecret> 进行配置",
                        "arg": "config_error",
                        "valid": False
                    }]
                }
        elif query.strip().lower().startswith("config "):
            # 配置设置：config set <app_key> <app_secret> 或 config <app_key> <app_secret>
            parts = query.strip().split()
            if len(parts) >= 3 and parts[1].lower() == "set":
                app_key = parts[2]
                app_secret = parts[3] if len(parts) >= 4 else ""
            else:
                app_key = parts[1] if len(parts) >= 2 else ""
                app_secret = parts[2] if len(parts) >= 3 else ""

            if not app_key or not app_secret:
                result = {
                    "items": [{
                        "uid": "config_set_help",
                        "title": "配置格式错误",
                        "subtitle": "用法：yd config set <AppKey> <AppSecret>",
                        "arg": "",
                        "valid": False
                    }]
                }
            elif len(app_key) < 10 or len(app_secret) < 10:
                result = {
                    "items": [{
                        "uid": "config_set_invalid",
                        "title": "配置失败",
                        "subtitle": "AppKey/AppSecret 长度不正确，请检查后重试",
                        "arg": "",
                        "valid": False
                    }]
                }
            else:
                saved = save_config_file(app_key, app_secret)
                config_path = get_config_path()
                if saved:
                    result = {
                        "items": [{
                            "uid": "config_set_ok",
                            "title": "✅ 配置已保存",
                            "subtitle": f"已写入配置文件: {config_path}",
                            "arg": "config_ok",
                            "valid": True
                        }]
                    }
                else:
                    result = {
                        "items": [{
                            "uid": "config_set_fail",
                            "title": "配置保存失败",
                            "subtitle": f"请检查配置目录权限: {config_path}",
                            "arg": "",
                            "valid": False
                        }]
                    }
                
        elif query.strip().lower() == "history":
            # 显示历史记录
            history_manager = HistoryManager()
            history = history_manager.get_history()[:20]
            
            if history:
                items = []
                for item in history:
                    from_lang = format_language_name(item.from_lang)
                    to_lang = format_language_name(item.to_lang)
                    items.append({
                        "uid": f"history_{item.timestamp}",
                        "title": item.translated,
                        "subtitle": f"{item.original} ({from_lang} → {to_lang})",
                        "arg": item.translated,
                        "valid": True,
                        "mods": {
                            "cmd": {
                                "arg": item.original,
                                "subtitle": f"复制原文: {item.original}"
                            }
                        }
                    })
                result = {"items": items}
            else:
                result = {
                    "items": [{
                        "uid": "no_history",
                        "title": "暂无翻译历史",
                        "subtitle": "开始翻译一些文本来建立历史记录",
                        "arg": "",
                        "valid": False
                    }]
                }
                
        elif query.startswith("h:") or query.startswith("history:"):
            # 历史记录搜索
            search_term = query.split(":", 1)[1].strip()
            if search_term:
                history_manager = HistoryManager()
                matches = history_manager.search_history(search_term)
                
                if matches:
                    items = []
                    for item in matches:
                        from_lang = format_language_name(item.from_lang)
                        to_lang = format_language_name(item.to_lang)
                        items.append({
                            "uid": f"search_{item.timestamp}",
                            "title": item.translated,
                            "subtitle": f"{item.original} ({from_lang} → {to_lang})",
                            "arg": item.translated,
                            "valid": True
                        })
                    result = {"items": items}
                else:
                    result = {
                        "items": [{
                            "uid": "no_matches",
                            "title": f"未找到包含 '{search_term}' 的翻译记录",
                            "subtitle": "尝试其他关键词或查看完整历史记录",
                            "arg": "",
                            "valid": False
                        }]
                    }
            else:
                result = {
                    "items": [{
                        "uid": "search_help",
                        "title": "历史记录搜索",
                        "subtitle": "格式: h:关键词 或 history:关键词",
                        "arg": "",
                        "valid": False
                    }]
                }
        else:
            # 翻译功能
            app_key, app_secret = get_api_credentials()
            
            if not app_key or not app_secret:
                result = {
                    "items": [{
                        "uid": "config_needed",
                        "title": "需要配置API密钥",
                        "subtitle": "输入：yd config set <AppKey> <AppSecret> 进行配置",
                        "arg": "",
                        "valid": False
                    }]
                }
            else:
                try:
                    api_client = YoudaoAPIClient(app_key, app_secret)
                    translation_service = EnhancedTranslationService(api_client)
                    
                    translation_result = translation_service.translate(query.strip())
                    
                    if translation_result.success:
                        from_lang = format_language_name(translation_result.from_language)
                        to_lang = format_language_name(translation_result.to_language)
                        
                        result = {
                            "items": [{
                                "uid": "translation_result",
                                "title": translation_result.translated_text,
                                "subtitle": f"{translation_result.original_text} ({from_lang} → {to_lang})",
                                "arg": translation_result.translated_text,
                                "valid": True,
                                "mods": {
                                    "cmd": {
                                        "arg": translation_result.original_text,
                                        "subtitle": f"复制原文: {translation_result.original_text}"
                                    },
                                    "alt": {
                                        "arg": f"{translation_result.original_text} | {translation_result.translated_text}",
                                        "subtitle": "复制原文和译文"
                                    }
                                }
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
