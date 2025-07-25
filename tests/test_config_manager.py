"""
配置管理器测试
"""
import unittest
import tempfile
import os
import json
from src.config_manager import ConfigManager
from src.models import Config


class TestConfigManager(unittest.TestCase):
    """配置管理器测试类"""
    
    def setUp(self):
        """测试前准备"""
        self.temp_dir = tempfile.mkdtemp()
        self.config_path = os.path.join(self.temp_dir, "config.json")
        self.config_manager = ConfigManager(self.config_path)
    
    def tearDown(self):
        """测试后清理"""
        if os.path.exists(self.config_path):
            os.remove(self.config_path)
        os.rmdir(self.temp_dir)
    
    def test_create_default_config(self):
        """测试创建默认配置"""
        config = self.config_manager.load_config()
        
        self.assertEqual(config.app_key, '')
        self.assertEqual(config.app_secret, '')
        self.assertEqual(config.api_url, 'https://openapi.youdao.com/api')
        self.assertEqual(config.timeout, 5)
        self.assertEqual(config.max_history, 10)
    
    def test_save_and_load_config(self):
        """测试保存和加载配置"""
        test_config = Config(
            app_key='test_key',
            app_secret='PLACEHOLDER_SECRET',
            api_url='https://test.api.com',
            timeout=10,
            max_history=20
        )
        
        # 保存配置
        result = self.config_manager.save_config(test_config)
        self.assertTrue(result)
        
        # 加载配置
        loaded_config = self.config_manager.load_config()
        self.assertEqual(loaded_config.app_key, 'test_key')
        self.assertEqual(loaded_config.app_secret, 'test_secret')
        self.assertEqual(loaded_config.api_url, 'https://test.api.com')
        self.assertEqual(loaded_config.timeout, 10)
        self.assertEqual(loaded_config.max_history, 20)
    
    def test_get_api_credentials(self):
        """测试获取API凭证"""
        test_config = Config(
            app_key='PLACEHOLDER_APP_KEY',
            app_secret='PLACEHOLDER_APP_SECRET'
        )
        
        self.config_manager.save_config(test_config)
        app_key, app_secret = self.config_manager.get_api_credentials()
        
        self.assertEqual(app_key, 'my_app_key')
        self.assertEqual(app_secret, 'my_app_secret')
    
    def test_validate_credentials_empty(self):
        """测试验证空凭证"""
        result = self.config_manager.validate_credentials()
        self.assertFalse(result)
    
    def test_validate_credentials_template_values(self):
        """测试验证模板值"""
        test_config = Config(
            app_key='YOUR_YOUDAO_APP_KEY',
            app_secret='YOUR_YOUDAO_APP_SECRET'
        )
        
        self.config_manager.save_config(test_config)
        result = self.config_manager.validate_credentials()
        self.assertFalse(result)
    
    def test_validate_credentials_valid(self):
        """测试验证有效凭证"""
        test_config = Config(
            app_key='PLACEHOLDER_VALID_APP_KEY_FOR_TESTING',
            app_secret='PLACEHOLDER_VALID_APP_SECRET_FOR_TESTING'
        )
        
        self.config_manager.save_config(test_config)
        result = self.config_manager.validate_credentials()
        self.assertTrue(result)
    
    def test_validate_config_format_valid(self):
        """测试验证有效配置格式"""
        config_data = {
            'app_key': 'test_key',
            'app_secret': 'test_secret',
            'timeout': 5,
            'max_history': 10
        }
        
        is_valid, error = self.config_manager.validate_config_format(config_data)
        self.assertTrue(is_valid)
        self.assertEqual(error, "")
    
    def test_validate_config_format_missing_field(self):
        """测试验证缺少字段的配置"""
        config_data = {
            'app_key': 'test_key'
            # 缺少 app_secret
        }
        
        is_valid, error = self.config_manager.validate_config_format(config_data)
        self.assertFalse(is_valid)
        self.assertIn("缺少必需字段", error)
    
    def test_validate_config_format_invalid_timeout(self):
        """测试验证无效超时配置"""
        config_data = {
            'app_key': 'test_key',
            'app_secret': 'test_secret',
            'timeout': 'invalid'
        }
        
        is_valid, error = self.config_manager.validate_config_format(config_data)
        self.assertFalse(is_valid)
        self.assertIn("timeout 必须是整数", error)
    
    def test_update_credentials(self):
        """测试更新凭证"""
        result = self.config_manager.update_credentials('new_key', 'new_secret')
        self.assertTrue(result)
        
        app_key, app_secret = self.config_manager.get_api_credentials()
        self.assertEqual(app_key, 'new_key')
        self.assertEqual(app_secret, 'new_secret')
    
    def test_corrupted_config_file(self):
        """测试损坏的配置文件"""
        # 创建损坏的JSON文件
        with open(self.config_path, 'w') as f:
            f.write('invalid json content')
        
        # 应该返回默认配置
        config = self.config_manager.load_config()
        self.assertEqual(config.app_key, '')
        self.assertEqual(config.app_secret, '')


if __name__ == '__main__':
    unittest.main()