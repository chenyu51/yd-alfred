"""
配置管理模块
"""
import json
import os
from typing import Tuple, Dict, Any
from .interfaces import IConfigManager
from .models import Config


class ConfigManager(IConfigManager):
    """配置管理器实现"""
    
    def __init__(self, config_path: str = None):
        """初始化配置管理器
        
        Args:
            config_path: 配置文件路径，默认为 config/config.json
        """
        if config_path is None:
            # 获取当前脚本所在目录
            current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            config_path = os.path.join(current_dir, "config", "config.json")
        
        self.config_path = config_path
        self.config_dir = os.path.dirname(config_path)
        
        # 确保配置目录存在
        os.makedirs(self.config_dir, exist_ok=True)
    
    def load_config(self) -> Config:
        """加载配置文件"""
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                return Config(
                    app_key=data.get('app_key', ''),
                    app_secret=data.get('app_secret', ''),
                    api_url=data.get('api_url', 'https://openapi.youdao.com/api'),
                    timeout=data.get('timeout', 5),
                    max_history=data.get('max_history', 10)
                )
            else:
                # 配置文件不存在，创建默认配置
                default_config = self._create_default_config()
                self.save_config(default_config)
                return default_config
                
        except (json.JSONDecodeError, IOError) as e:
            # 配置文件损坏，创建默认配置
            default_config = self._create_default_config()
            self.save_config(default_config)
            return default_config
    
    def save_config(self, config: Config) -> bool:
        """保存配置文件"""
        try:
            config_data = {
                'app_key': config.app_key,
                'app_secret': config.app_secret,
                'api_url': config.api_url,
                'timeout': config.timeout,
                'max_history': config.max_history
            }
            
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)
            
            return True
            
        except IOError:
            return False
    
    def get_api_credentials(self) -> Tuple[str, str]:
        """获取API凭证"""
        config = self.load_config()
        return config.app_key, config.app_secret
    
    def validate_credentials(self) -> bool:
        """验证凭证有效性"""
        app_key, app_secret = self.get_api_credentials()
        
        # 基本验证：检查是否为空
        if not app_key or not app_secret:
            return False
        
        # 检查是否为默认模板值
        if app_key == "YOUR_YOUDAO_APP_KEY" or app_secret == "YOUR_YOUDAO_APP_SECRET":
            return False
        
        # 检查格式：有道API密钥通常是特定长度的字符串
        if len(app_key) < 10 or len(app_secret) < 10:
            return False
        
        # 检查字符格式：应该只包含字母数字
        if not app_key.replace('-', '').replace('_', '').isalnum():
            return False
        if not app_secret.replace('-', '').replace('_', '').isalnum():
            return False
        
        return True
    
    def _create_default_config(self) -> Config:
        """创建默认配置"""
        return Config(
            app_key='',
            app_secret='',
            api_url='https://openapi.youdao.com/api',
            timeout=5,
            max_history=10
        )
    
    def update_credentials(self, app_key: str, app_secret: str) -> bool:
        """更新API凭证"""
        try:
            config = self.load_config()
            config.app_key = app_key
            config.app_secret = app_secret
            return self.save_config(config)
        except Exception:
            return False
    
    def get_config_path(self) -> str:
        """获取配置文件路径"""
        return self.config_path
    
    def validate_config_format(self, config_data: Dict[str, Any]) -> Tuple[bool, str]:
        """验证配置文件格式
        
        Returns:
            Tuple[bool, str]: (是否有效, 错误信息)
        """
        required_fields = ['app_key', 'app_secret']
        
        for field in required_fields:
            if field not in config_data:
                return False, f"缺少必需字段: {field}"
        
        # 验证数据类型
        if not isinstance(config_data.get('timeout', 5), int):
            return False, "timeout 必须是整数"
        
        if not isinstance(config_data.get('max_history', 10), int):
            return False, "max_history 必须是整数"
        
        # 验证数值范围
        timeout = config_data.get('timeout', 5)
        if timeout < 1 or timeout > 30:
            return False, "timeout 必须在 1-30 秒之间"
        
        max_history = config_data.get('max_history', 10)
        if max_history < 1 or max_history > 100:
            return False, "max_history 必须在 1-100 之间"
        
        return True, ""
    
    def get_validation_error(self) -> str:
        """获取详细的验证错误信息"""
        app_key, app_secret = self.get_api_credentials()
        
        if not app_key or not app_secret:
            return "API密钥未配置，请在配置文件中设置 app_key 和 app_secret"
        
        if app_key == "YOUR_YOUDAO_APP_KEY" or app_secret == "YOUR_YOUDAO_APP_SECRET":
            return "请将配置文件中的 YOUR_YOUDAO_APP_KEY 和 YOUR_YOUDAO_APP_SECRET 替换为实际的API密钥"
        
        if len(app_key) < 10 or len(app_secret) < 10:
            return "API密钥长度不正确，请检查配置"
        
        if not app_key.replace('-', '').replace('_', '').isalnum() or not app_secret.replace('-', '').replace('_', '').isalnum():
            return "API密钥格式不正确，只能包含字母、数字、连字符和下划线"
        
        return "配置验证通过"