#!/usr/bin/env python3
"""
调试脚本 - 用于排查Alfred workflow问题
"""
import sys
import json
import os
import traceback

def debug_info():
    """输出调试信息"""
    info = {
        "python_version": sys.version,
        "python_path": sys.executable,
        "current_dir": os.getcwd(),
        "script_dir": os.path.dirname(os.path.abspath(__file__)),
        "args": sys.argv,
        "env_path": os.environ.get('PATH', ''),
        "pythonpath": os.environ.get('PYTHONPATH', ''),
    }
    
    # 检查文件是否存在
    files_to_check = [
        'main.py',
        'src/config_manager.py',
        'src/youdao_client.py',
        'config/config.json'
    ]
    
    file_status = {}
    for file_path in files_to_check:
        full_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), file_path)
        file_status[file_path] = {
            'exists': os.path.exists(full_path),
            'full_path': full_path
        }
    
    info['file_status'] = file_status
    
    # 检查Python模块
    modules_to_check = ['requests', 'json', 'hashlib', 'uuid']
    module_status = {}
    
    for module in modules_to_check:
        try:
            __import__(module)
            module_status[module] = 'OK'
        except ImportError as e:
            module_status[module] = f'ERROR: {str(e)}'
    
    info['module_status'] = module_status
    
    return info

def test_basic_functionality():
    """测试基本功能"""
    try:
        # 尝试导入主要模块
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        
        from src.config_manager import ConfigManager
        from src.youdao_client import YoudaoAPIClient
        
        # 测试配置管理
        config_manager = ConfigManager()
        config = config_manager.load_config()
        
        result = {
            'config_loaded': True,
            'app_key': config.app_key[:10] + '...' if config.app_key else 'EMPTY',
            'app_secret': config.app_secret[:10] + '...' if config.app_secret else 'EMPTY',
            'credentials_valid': config_manager.validate_credentials()
        }
        
        # 测试API客户端
        if config_manager.validate_credentials():
            api_client = YoudaoAPIClient(config.app_key, config.app_secret)
            test_result = api_client.test_connection()
            result['api_test'] = test_result
        
        return result
        
    except Exception as e:
        return {
            'error': str(e),
            'traceback': traceback.format_exc()
        }

def main():
    """主函数"""
    query = sys.argv[1] if len(sys.argv) > 1 else ""
    
    if query == "debug":
        # 输出调试信息
        debug_result = debug_info()
        print(json.dumps(debug_result, indent=2, ensure_ascii=False))
    elif query == "test":
        # 测试基本功能
        test_result = test_basic_functionality()
        print(json.dumps(test_result, indent=2, ensure_ascii=False))
    else:
        # 创建Alfred格式的调试输出
        items = [
            {
                "uid": "debug_info",
                "title": "调试信息",
                "subtitle": f"Python: {sys.version.split()[0]}, 工作目录: {os.getcwd()}",
                "arg": "debug_info",
                "valid": True
            },
            {
                "uid": "test_function",
                "title": "测试功能",
                "subtitle": "测试配置和API连接",
                "arg": "test_function",
                "valid": True
            }
        ]
        
        result = {"items": items}
        print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()