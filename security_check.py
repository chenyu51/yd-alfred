#!/usr/bin/env python3
"""
安全检查脚本 - 检查代码中是否包含硬编码的API密钥
"""
import os
import re
import json
from typing import List, Tuple

def check_file_for_secrets(file_path: str) -> List[Tuple[int, str]]:
    """检查文件中是否包含可疑的API密钥"""
    suspicious_patterns = [
        # 长字符串模式（可能是API密钥）
        r'["\'][a-zA-Z0-9]{20,}["\']',
        # 特定的API密钥模式
        r'app_key\s*=\s*["\'][^"\']{10,}["\']',
        r'app_secret\s*=\s*["\'][^"\']{10,}["\']',
        # 有道相关的密钥模式
        r'youdao.*["\'][a-zA-Z0-9]{10,}["\']',
    ]
    
    issues = []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            
            # 跳过注释行
            if line.startswith('#') or line.startswith('//'):
                continue
                
            # 跳过明显的占位符
            if any(placeholder in line for placeholder in [
                '请在此处输入', 'YOUR_', 'PLACEHOLDER', 'EXAMPLE', 
                'test_key', 'demo_key', 'sample_key'
            ]):
                continue
            
            for pattern in suspicious_patterns:
                if re.search(pattern, line, re.IGNORECASE):
                    # 进一步检查是否是真实的密钥
                    match = re.search(pattern, line, re.IGNORECASE)
                    if match:
                        matched_text = match.group()
                        # 排除明显的非密钥字符串
                        if not any(safe_string in matched_text.lower() for safe_string in [
                            'http', 'https', 'api', 'url', 'path', 'file',
                            'error', 'message', 'title', 'subtitle'
                        ]):
                            issues.append((line_num, line.strip()))
                            
    except Exception as e:
        print(f"检查文件 {file_path} 时出错: {e}")
    
    return issues

def check_config_files() -> List[str]:
    """检查配置文件是否包含真实的API密钥"""
    config_issues = []
    config_files = [
        'config/config.json',
        'config/config.json.template'
    ]
    
    for config_file in config_files:
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                
                app_key = config_data.get('app_key', '')
                app_secret = config_data.get('app_secret', '')
                
                # 检查是否包含真实的密钥
                if app_key and len(app_key) > 10 and not any(placeholder in app_key for placeholder in [
                    '请在此处输入', 'YOUR_', 'PLACEHOLDER', 'EXAMPLE'
                ]):
                    config_issues.append(f"{config_file}: app_key 可能包含真实密钥")
                
                if app_secret and len(app_secret) > 10 and not any(placeholder in app_secret for placeholder in [
                    '请在此处输入', 'YOUR_', 'PLACEHOLDER', 'EXAMPLE'
                ]):
                    config_issues.append(f"{config_file}: app_secret 可能包含真实密钥")
                    
            except Exception as e:
                config_issues.append(f"检查配置文件 {config_file} 时出错: {e}")
    
    return config_issues

def main():
    """主函数"""
    print("🔍 开始安全检查...")
    print("=" * 50)
    
    # 检查Python文件
    python_files = []
    for root, dirs, files in os.walk('.'):
        # 跳过隐藏目录和构建目录
        dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['build', 'dist', '__pycache__']]
        
        for file in files:
            if file.endswith('.py'):
                python_files.append(os.path.join(root, file))
    
    total_issues = 0
    
    print(f"📁 检查 {len(python_files)} 个Python文件...")
    for file_path in python_files:
        issues = check_file_for_secrets(file_path)
        if issues:
            print(f"\n⚠️  {file_path} 发现可疑内容:")
            for line_num, line in issues:
                print(f"   第{line_num}行: {line}")
            total_issues += len(issues)
    
    # 检查配置文件
    print(f"\n📋 检查配置文件...")
    config_issues = check_config_files()
    if config_issues:
        print("\n⚠️  配置文件问题:")
        for issue in config_issues:
            print(f"   {issue}")
        total_issues += len(config_issues)
    
    print("\n" + "=" * 50)
    if total_issues == 0:
        print("✅ 安全检查通过！未发现硬编码的API密钥。")
    else:
        print(f"❌ 发现 {total_issues} 个潜在的安全问题，请检查上述内容。")
    
    print("\n💡 安全建议:")
    print("   - 确保所有API密钥都通过配置文件或环境变量管理")
    print("   - 不要在代码中硬编码任何敏感信息")
    print("   - 使用明显的占位符（如'请在此处输入您的密钥'）")
    print("   - 定期运行此安全检查脚本")

if __name__ == "__main__":
    main()