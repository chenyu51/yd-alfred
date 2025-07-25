#!/usr/bin/env python3
"""
通用版Alfred入口 - 兼容所有Alfred版本
"""
import sys
import json
import os

# 添加当前目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

def create_alfred_item(uid, title, subtitle, arg, valid=True, mods=None):
    """创建Alfred项目"""
    item = {
        "uid": uid,
        "title": title,
        "subtitle": subtitle,
        "arg": arg,
        "valid": valid
    }
    
    if mods:
        item["mods"] = mods
    
    return item

def main():
    """主函数"""
    try:
        query = sys.argv[1] if len(sys.argv) > 1 else ""
        
        if not query.strip():
            # 空查询 - 显示帮助
            items = [create_alfred_item(
                "help",
                "有道翻译 - Youdao Translator",
                "输入文本进行翻译，例如：yd hello 或 yd 你好",
                "",
                False
            )]
        elif query.strip().lower() == "config":
            # 配置检查
            try:
                from src.config_manager import ConfigManager
                config_manager = ConfigManager()
                
                if config_manager.validate_credentials():
                    items = [create_alfred_item(
                        "config_ok",
                        "配置状态：正常",
                        "API密钥已配置且有效",
                        "config_ok",
                        True
                    )]
                else:
                    items = [create_alfred_item(
                        "config_error",
                        "配置状态：需要配置",
                        "请检查API密钥配置",
                        "config_error",
                        False
                    )]
            except Exception as e:
                items = [create_alfred_item(
                    "config_import_error",
                    "配置模块错误",
                    str(e),
                    "",
                    False
                )]
        elif query.strip().lower().startswith("history"):
            # 历史记录
            items = [create_alfred_item(
                "history_placeholder",
                "历史记录功能",
                "历史记录功能开发中...",
                "",
                False
            )]
        else:
            # 翻译功能
            try:
                from src.config_manager import ConfigManager
                from src.youdao_client import YoudaoAPIClient
                from src.translation_service import TranslationService
                
                # 初始化组件
                config_manager = ConfigManager()
                config = config_manager.load_config()
                
                if not config_manager.validate_credentials():
                    items = [create_alfred_item(
                        "config_invalid",
                        "配置错误",
                        "API密钥未配置或无效，请检查配置",
                        "",
                        False
                    )]
                else:
                    # 执行翻译
                    api_client = YoudaoAPIClient(config.app_key, config.app_secret)
                    translation_service = TranslationService(api_client, config_manager)
                    
                    result = translation_service.translate(query.strip())
                    
                    if result.success:
                        # 创建修饰键
                        mods = {
                            "cmd": {
                                "arg": result.original_text,
                                "subtitle": f"复制原文: {result.original_text}"
                            },
                            "alt": {
                                "arg": f"{result.original_text} | {result.translated_text}",
                                "subtitle": f"复制原文和译文"
                            }
                        }
                        
                        # 语言显示
                        lang_names = {'zh': '中文', 'en': '英文'}
                        from_lang = lang_names.get(result.from_language, result.from_language)
                        to_lang = lang_names.get(result.to_language, result.to_language)
                        
                        items = [create_alfred_item(
                            "translation_result",
                            result.translated_text,
                            f"{result.original_text} ({from_lang} → {to_lang})",
                            result.translated_text,
                            True,
                            mods
                        )]
                    else:
                        items = [create_alfred_item(
                            "translation_error",
                            "翻译失败",
                            result.error_message or "未知错误",
                            "",
                            False
                        )]
                        
            except ImportError as e:
                items = [create_alfred_item(
                    "import_error",
                    "模块导入失败",
                    f"请确保已安装依赖: {str(e)}",
                    "",
                    False
                )]
            except Exception as e:
                items = [create_alfred_item(
                    "unknown_error",
                    "系统错误",
                    str(e),
                    "",
                    False
                )]
        
        # 输出结果
        result = {"items": items}
        print(json.dumps(result, ensure_ascii=False))
        
    except Exception as e:
        # 最终错误处理
        error_result = {
            "items": [{
                "uid": "fatal_error",
                "title": "系统错误",
                "subtitle": str(e),
                "arg": "",
                "valid": False
            }]
        }
        print(json.dumps(error_result, ensure_ascii=False))

if __name__ == "__main__":
    main()