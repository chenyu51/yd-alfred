#!/usr/bin/env python3
"""
调试版Alfred入口 - 显示详细信息
"""
import sys
import json
import os

def main():
    try:
        # 获取所有参数信息
        args_info = {
            "argc": len(sys.argv),
            "argv": sys.argv,
            "query": sys.argv[1] if len(sys.argv) > 1 else "",
            "cwd": os.getcwd(),
            "python_path": sys.executable
        }
        
        query = sys.argv[1] if len(sys.argv) > 1 else ""
        
        result = {
            "items": [{
                "uid": "debug_info",
                "title": f"调试信息: 查询='{query}'",
                "subtitle": f"参数数量: {len(sys.argv)}, 工作目录: {os.getcwd()}",
                "arg": json.dumps(args_info, ensure_ascii=False),
                "valid": True
            }]
        }
        
        if query.strip():
            result["items"].append({
                "uid": "query_info",
                "title": f"接收到查询: {query}",
                "subtitle": f"长度: {len(query)}, 去空格后: '{query.strip()}'",
                "arg": query,
                "valid": True
            })
        
        print(json.dumps(result, ensure_ascii=False))
        
    except Exception as e:
        error_result = {
            "items": [{
                "uid": "error",
                "title": "调试错误",
                "subtitle": str(e),
                "arg": "",
                "valid": False
            }]
        }
        print(json.dumps(error_result, ensure_ascii=False))

if __name__ == "__main__":
    main()