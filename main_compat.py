#!/usr/bin/env python3
"""
兼容版Alfred入口 - 最大兼容性
"""
import sys
import json
import os

# 添加当前目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)
sys.path.insert(0, os.path.join(current_dir, 'src'))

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
                from config_manager import ConfigManager
                from youdao_client import YoudaoAPIClient
                from translation_service import TranslationService
                
                # 初始化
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
                    # 执行翻译
                    api_client = YoudaoAPIClient(config.app_key, config.app_secret)
                    translation_service = TranslationService(api_client, config_manager)
                    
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