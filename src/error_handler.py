"""
统一错误处理模块
"""
import logging
import traceback
from typing import Dict, Any, Optional
from .models import AlfredItem


class ErrorHandler:
    """错误处理器"""
    
    def __init__(self, debug_mode: bool = False):
        """初始化错误处理器
        
        Args:
            debug_mode: 是否启用调试模式
        """
        self.debug_mode = debug_mode
        self._setup_logging()
    
    def _setup_logging(self):
        """设置日志"""
        if self.debug_mode:
            logging.basicConfig(
                level=logging.DEBUG,
                format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
        else:
            logging.basicConfig(level=logging.ERROR)
        
        self.logger = logging.getLogger(__name__)
    
    def handle_network_error(self, error: Exception) -> AlfredItem:
        """处理网络错误
        
        Args:
            error: 网络异常
            
        Returns:
            AlfredItem: 错误提示项
        """
        self.logger.error(f"Network error: {str(error)}")
        
        error_type = type(error).__name__
        
        if "timeout" in str(error).lower() or "TimeoutError" in error_type:
            return AlfredItem(
                uid="network_timeout",
                title="网络连接超时",
                subtitle="请检查网络连接后重试",
                arg="",
                valid=False,
                icon={"type": "default", "path": "icon.png"}
            )
        elif "connection" in str(error).lower() or "ConnectionError" in error_type:
            return AlfredItem(
                uid="network_connection",
                title="网络连接失败",
                subtitle="请检查网络连接和防火墙设置",
                arg="",
                valid=False,
                icon={"type": "default", "path": "icon.png"}
            )
        else:
            return AlfredItem(
                uid="network_unknown",
                title="网络错误",
                subtitle=f"网络请求失败: {str(error)}",
                arg="",
                valid=False,
                icon={"type": "default", "path": "icon.png"}
            )
    
    def handle_api_error(self, error_code: str, error_message: str = None) -> AlfredItem:
        """处理API错误
        
        Args:
            error_code: 错误码
            error_message: 错误消息
            
        Returns:
            AlfredItem: 错误提示项
        """
        self.logger.error(f"API error: {error_code} - {error_message}")
        
        # API错误码映射
        error_mappings = {
            '101': ('API密钥无效', '请检查配置文件中的app_key和app_secret'),
            '102': ('不支持的语言', '当前只支持中英文互译'),
            '103': ('文本过长', '单次翻译文本不能超过5000字符'),
            '108': ('API密钥无效', '请检查配置文件中的app_key和app_secret'),
            '111': ('开发者账号无效', '请检查有道智云账号状态'),
            '202': ('签名验证失败', '请检查API密钥配置'),
            '401': ('账户欠费', '请前往有道智云充值'),
            '411': ('访问频率受限', '请稍后再试'),
            'timeout': ('请求超时', '网络连接超时，请重试'),
            'connection_error': ('连接失败', '无法连接到翻译服务'),
        }
        
        title, subtitle = error_mappings.get(
            error_code, 
            ('翻译失败', error_message or f'错误码: {error_code}')
        )
        
        return AlfredItem(
            uid=f"api_error_{error_code}",
            title=title,
            subtitle=subtitle,
            arg="",
            valid=False,
            icon={"type": "default", "path": "icon.png"}
        )
    
    def handle_config_error(self, error: Exception) -> AlfredItem:
        """处理配置错误
        
        Args:
            error: 配置异常
            
        Returns:
            AlfredItem: 错误提示项
        """
        self.logger.error(f"Config error: {str(error)}")
        
        error_str = str(error).lower()
        
        if "not found" in error_str or "no such file" in error_str:
            return AlfredItem(
                uid="config_not_found",
                title="配置文件不存在",
                subtitle="将自动创建默认配置文件，请配置API密钥",
                arg="",
                valid=False,
                icon={"type": "default", "path": "icon.png"}
            )
        elif "json" in error_str or "decode" in error_str:
            return AlfredItem(
                uid="config_invalid_json",
                title="配置文件格式错误",
                subtitle="配置文件JSON格式不正确，请检查语法",
                arg="",
                valid=False,
                icon={"type": "default", "path": "icon.png"}
            )
        elif "permission" in error_str:
            return AlfredItem(
                uid="config_permission",
                title="配置文件权限错误",
                subtitle="无法读取或写入配置文件，请检查文件权限",
                arg="",
                valid=False,
                icon={"type": "default", "path": "icon.png"}
            )
        else:
            return AlfredItem(
                uid="config_unknown",
                title="配置错误",
                subtitle=f"配置处理失败: {str(error)}",
                arg="",
                valid=False,
                icon={"type": "default", "path": "icon.png"}
            )
    
    def handle_translation_error(self, error: Exception) -> AlfredItem:
        """处理翻译错误
        
        Args:
            error: 翻译异常
            
        Returns:
            AlfredItem: 错误提示项
        """
        self.logger.error(f"Translation error: {str(error)}")
        
        return AlfredItem(
            uid="translation_error",
            title="翻译处理失败",
            subtitle=f"翻译服务异常: {str(error)}",
            arg="",
            valid=False,
            icon={"type": "default", "path": "icon.png"}
        )
    
    def handle_history_error(self, error: Exception) -> AlfredItem:
        """处理历史记录错误
        
        Args:
            error: 历史记录异常
            
        Returns:
            AlfredItem: 错误提示项
        """
        self.logger.error(f"History error: {str(error)}")
        
        return AlfredItem(
            uid="history_error",
            title="历史记录错误",
            subtitle=f"历史记录处理失败: {str(error)}",
            arg="",
            valid=False,
            icon={"type": "default", "path": "icon.png"}
        )
    
    def handle_unknown_error(self, error: Exception) -> AlfredItem:
        """处理未知错误
        
        Args:
            error: 未知异常
            
        Returns:
            AlfredItem: 错误提示项
        """
        self.logger.error(f"Unknown error: {str(error)}")
        
        if self.debug_mode:
            # 调试模式下显示详细错误信息
            error_detail = f"{type(error).__name__}: {str(error)}"
            if len(error_detail) > 100:
                error_detail = error_detail[:100] + "..."
        else:
            error_detail = "系统发生未知错误，请重试"
        
        return AlfredItem(
            uid="unknown_error",
            title="系统错误",
            subtitle=error_detail,
            arg="",
            valid=False,
            icon={"type": "default", "path": "icon.png"}
        )
    
    def create_error_item(self, title: str, subtitle: str, uid: str = "custom_error") -> AlfredItem:
        """创建自定义错误项
        
        Args:
            title: 错误标题
            subtitle: 错误描述
            uid: 唯一标识符
            
        Returns:
            AlfredItem: 错误提示项
        """
        return AlfredItem(
            uid=uid,
            title=title,
            subtitle=subtitle,
            arg="",
            valid=False,
            icon={"type": "default", "path": "icon.png"}
        )
    
    def get_error_recovery_suggestions(self, error_type: str) -> list:
        """获取错误恢复建议
        
        Args:
            error_type: 错误类型
            
        Returns:
            list: 恢复建议列表
        """
        suggestions = {
            'network': [
                '检查网络连接',
                '检查防火墙设置',
                '尝试使用VPN',
                '稍后重试'
            ],
            'api': [
                '检查API密钥配置',
                '确认账户余额',
                '检查API调用频率',
                '联系有道客服'
            ],
            'config': [
                '检查配置文件格式',
                '重新配置API密钥',
                '检查文件权限',
                '删除配置文件重新生成'
            ],
            'translation': [
                '检查输入文本格式',
                '减少文本长度',
                '重新启动workflow',
                '检查系统资源'
            ]
        }
        
        return suggestions.get(error_type, ['重启应用', '联系技术支持'])
    
    def log_error_with_context(self, error: Exception, context: Dict[str, Any]):
        """记录带上下文的错误
        
        Args:
            error: 异常对象
            context: 上下文信息
        """
        context_str = ", ".join([f"{k}={v}" for k, v in context.items()])
        self.logger.error(f"Error with context [{context_str}]: {str(error)}")
        
        if self.debug_mode:
            self.logger.debug(f"Traceback: {traceback.format_exc()}")


# 全局错误处理器实例
error_handler = ErrorHandler(debug_mode=False)