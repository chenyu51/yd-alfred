#!/usr/bin/env python3
"""
简化版Alfred入口 - 用于调试
"""
import sys
import json
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def create_alfred_item(uid, title, subtitle, arg, valid=True):
    """创建Alfred项目"""
    return {
        "uid": uid,
        "title": title,
        "subtitle": subtitle,
        "arg": arg,
        "valid": valid,
        "icon": {"type": "default", "path": "icon.png"}
    }

def main():
    """主函数"""
    try:
        query = sys.argv[1] if len(sys.argv) > 1 else ""
        
        if not query.strip():
            # 空查询
            items = [create_alfred_item(
                "help",
                "有道翻译 - Youdao Translator",
                "输入文本进行翻译，例如：yd hello 或 yd 你好",
                "",
                False
            )]
        elif query.strip() == "test":
            # 测试项
            items = [create_alfred_item(
                "test",
                "测试成功",
                "Alfred workflow 正常工作",
                "test_success",
                True
            )]
        else:
            # 尝试翻译
            try:
                from src.config_manager import ConfigManager
                from src.youdao_client import YoudaoAPIClient
                from src.translation_service import TranslationService
                
                # 初始化组件
                config_manager = ConfigManager()
                config = config_manager.load_config()
                
                if not config_manager.validate_credentials():
                    items = [create_alfred_item(
                        "config_error",
                        "配置错误",
                        "API密钥配置无效",
                        "",
                        False
                    )]
                else:
                    api_client = YoudaoAPIClient(config.app_key, config.app_secret)
                    translation_service = TranslationService(api_client, config_manager)
                    
                    # 执行翻译
                    result = translation_service.translate(query.strip())
                    
                    if result.success:
                        items = [create_alfred_item(
                            "translation_result",
                            result.translated_text,
                            f"{result.original_text} ({result.from_language} → {result.to_language})",
                            result.translated_text,
                            True
                        )]
                    else:
                        items = [create_alfred_item(
                            "translation_error",
                            "翻译失败",
                            result.error_message or "未知错误",
                            "",
                            False
                        )]
                        
            except Exception as e:
                items = [create_alfred_item(
                    "import_error",
                    "模块导入错误",
                    str(e),
                    "",
                    False
                )]
        
        # 输出结果
        result = {"items": items}
        print(json.dumps(result, ensure_ascii=False, indent=2))
        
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
        print(json.dumps(error_result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()