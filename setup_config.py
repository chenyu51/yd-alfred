#!/usr/bin/env python3
"""
配置助手脚本 - 帮助用户设置API密钥
"""
import json
import os
import sys

def main():
    """主函数"""
    print("🔧 Alfred Youdao Translator 配置助手")
    print("=" * 40)
    
    # 获取当前目录
    current_dir = os.path.dirname(os.path.abspath(__file__))
    config_dir = os.path.join(current_dir, "config")
    config_file = os.path.join(config_dir, "config.json")
    template_file = os.path.join(config_dir, "config.json.template")
    
    # 确保配置目录存在
    os.makedirs(config_dir, exist_ok=True)
    
    print(f"📁 配置文件位置: {config_file}")
    
    # 检查是否已有配置
    if os.path.exists(config_file):
        print("⚠️  发现现有配置文件")
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            app_key = config.get('app_key', '')
            app_secret = config.get('app_secret', '')
            
            if app_key and app_secret and len(app_key) > 10 and len(app_secret) > 10:
                print("✅ API密钥已配置")
                print(f"   App Key: {app_key[:10]}...")
                print(f"   App Secret: {app_secret[:10]}...")
                
                choice = input("\n是否要重新配置? (y/N): ").strip().lower()
                if choice != 'y':
                    print("配置保持不变")
                    return
            else:
                print("❌ API密钥未配置或使用默认值")
        except Exception as e:
            print(f"❌ 配置文件格式错误: {e}")
    
    # 获取用户输入
    print("\n📝 请输入有道翻译API密钥:")
    print("   获取地址: https://ai.youdao.com/")
    print("   注册账号 -> 创建应用 -> 获取密钥")
    
    app_key = input("\n请输入 App Key: ").strip()
    if not app_key:
        print("❌ App Key 不能为空")
        return
    
    app_secret = input("请输入 App Secret: ").strip()
    if not app_secret:
        print("❌ App Secret 不能为空")
        return
    
    # 创建配置
    config = {
        "app_key": app_key,
        "app_secret": app_secret,
        "api_url": "https://openapi.youdao.com/api",
        "timeout": 5,
        "max_history": 10
    }
    
    # 保存配置
    try:
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        
        print(f"\n✅ 配置已保存到: {config_file}")
        
        # 测试配置
        print("\n🧪 测试API连接...")
        test_result = test_api_connection(app_key, app_secret)
        
        if test_result:
            print("✅ API连接测试成功!")
            print("\n🎉 配置完成! 现在可以在Alfred中使用 'yd hello' 测试翻译")
        else:
            print("❌ API连接测试失败，请检查密钥是否正确")
            
    except Exception as e:
        print(f"❌ 保存配置失败: {e}")

def test_api_connection(app_key: str, app_secret: str) -> bool:
    """测试API连接"""
    try:
        import http_client as requests
        import hashlib
        import time
        import uuid
        
        # 构建测试请求
        text = "hello"
        salt = str(uuid.uuid4())
        curtime = str(int(time.time()))
        
        # 生成签名
        input_text = text
        sign_str = app_key + input_text + salt + curtime + app_secret
        sign = hashlib.sha256(sign_str.encode('utf-8')).hexdigest()
        
        params = {
            'q': text,
            'from': 'en',
            'to': 'zh',
            'appKey': app_key,
            'salt': salt,
            'sign': sign,
            'signType': 'v3',
            'curtime': curtime
        }
        
        response = requests.post(
            "https://openapi.youdao.com/api",
            data=params,
            timeout=5,
            headers={'Content-Type': 'application/x-www-form-urlencoded'}
        )
        
        result = response.json()
        return result.get('errorCode') == '0'
        
    except Exception as e:
        print(f"   测试过程中出错: {e}")
        return False

if __name__ == "__main__":
    main()
