#!/usr/bin/env python3
"""
Alfred Workflow 测试脚本
"""
import sys
import json
import subprocess
from pathlib import Path


def test_workflow_command(query: str) -> dict:
    """测试workflow命令
    
    Args:
        query: 测试查询
        
    Returns:
        dict: 结果
    """
    try:
        # 运行main.py
        result = subprocess.run(
            [sys.executable, 'main.py', query],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent
        )
        
        if result.returncode == 0:
            return json.loads(result.stdout)
        else:
            return {
                "error": f"Exit code: {result.returncode}",
                "stderr": result.stderr,
                "stdout": result.stdout
            }
    except Exception as e:
        return {"error": str(e)}


def run_tests():
    """运行测试用例"""
    test_cases = [
        ("", "空查询测试"),
        ("hello", "英文翻译测试"),
        ("你好", "中文翻译测试"),
        ("yd history", "历史记录测试"),
        ("yd config", "配置检查测试"),
        ("a" * 5001, "长文本测试"),
        ("123456", "纯数字测试"),
        ("   ", "空白字符测试")
    ]
    
    print("=== Alfred Youdao Translator Workflow 测试 ===\n")
    
    for query, description in test_cases:
        print(f"测试: {description}")
        print(f"查询: '{query[:50]}{'...' if len(query) > 50 else ''}'")
        
        result = test_workflow_command(query)
        
        if "error" in result:
            print(f"❌ 错误: {result['error']}")
            if "stderr" in result:
                print(f"   stderr: {result['stderr']}")
        else:
            items = result.get("items", [])
            print(f"✅ 返回 {len(items)} 个结果:")
            
            for i, item in enumerate(items[:2]):  # 只显示前2个结果
                title = item.get("title", "")
                subtitle = item.get("subtitle", "")
                valid = item.get("valid", False)
                print(f"   {i+1}. {title}")
                print(f"      {subtitle}")
                print(f"      有效: {'是' if valid else '否'}")
        
        print("-" * 50)
    
    print("\n测试完成！")


def test_configuration():
    """测试配置"""
    print("=== 配置测试 ===\n")
    
    config_path = Path(__file__).parent / "config" / "config.json"
    
    if config_path.exists():
        print(f"✅ 配置文件存在: {config_path}")
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            required_keys = ['app_key', 'app_secret']
            for key in required_keys:
                if key in config and config[key]:
                    if len(config[key]) < 10:
                        print(f"⚠️  {key}: 需要配置实际值")
                    else:
                        print(f"✅ {key}: 已配置")
                else:
                    print(f"❌ {key}: 未配置")
        except Exception as e:
            print(f"❌ 配置文件读取错误: {e}")
    else:
        print(f"⚠️  配置文件不存在: {config_path}")
        print("   首次运行时会自动创建")


def main():
    """主函数"""
    if len(sys.argv) > 1 and sys.argv[1] == "config":
        test_configuration()
    else:
        run_tests()


if __name__ == "__main__":
    main()