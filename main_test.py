#!/usr/bin/env python3
"""
测试版Alfred入口 - 用于调试
"""
import sys
import json

def main():
    try:
        query = sys.argv[1] if len(sys.argv) > 1 else ""
        
        # 简单的测试逻辑
        if not query.strip():
            result = {
                "items": [{
                    "uid": "help",
                    "title": "有道翻译测试版",
                    "subtitle": "输入文本进行翻译测试",
                    "arg": "",
                    "valid": False
                }]
            }
        else:
            # 简单的翻译模拟
            text = query.strip()
            
            # 检测语言
            import re
            chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
            english_chars = len(re.findall(r'[a-zA-Z]', text))
            
            if chinese_chars > english_chars:
                # 中文 -> 英文
                lang_from = "中文"
                lang_to = "英文"
                # 简单的翻译映射
                translations = {
                    "测试": "test",
                    "你好": "hello",
                    "世界": "world",
                    "翻译": "translate"
                }
                translated = translations.get(text, f"[{text}的英文翻译]")
            else:
                # 英文 -> 中文
                lang_from = "英文"
                lang_to = "中文"
                translations = {
                    "test": "测试",
                    "hello": "你好",
                    "world": "世界",
                    "translate": "翻译"
                }
                translated = translations.get(text.lower(), f"[{text}的中文翻译]")
            
            result = {
                "items": [{
                    "uid": "translation_result",
                    "title": translated,
                    "subtitle": f"{text} ({lang_from} → {lang_to})",
                    "arg": translated,
                    "valid": True
                }]
            }
        
        print(json.dumps(result, ensure_ascii=False))
        
    except Exception as e:
        error_result = {
            "items": [{
                "uid": "error",
                "title": "错误",
                "subtitle": str(e),
                "arg": "",
                "valid": False
            }]
        }
        print(json.dumps(error_result, ensure_ascii=False))

if __name__ == "__main__":
    main()