"""
核心接口定义
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Tuple, Optional
from .models import TranslationResult, HistoryRecord, Config


class IConfigManager(ABC):
    """配置管理接口"""
    
    @abstractmethod
    def load_config(self) -> Config:
        """加载配置"""
        pass
    
    @abstractmethod
    def save_config(self, config: Config) -> bool:
        """保存配置"""
        pass
    
    @abstractmethod
    def get_api_credentials(self) -> Tuple[str, str]:
        """获取API凭证"""
        pass
    
    @abstractmethod
    def validate_credentials(self) -> bool:
        """验证凭证有效性"""
        pass


class IYoudaoAPIClient(ABC):
    """有道API客户端接口"""
    
    @abstractmethod
    def translate(self, text: str, from_lang: str, to_lang: str) -> Dict:
        """执行翻译"""
        pass
    
    @abstractmethod
    def generate_sign(self, text: str, salt: str) -> str:
        """生成签名"""
        pass
    
    @abstractmethod
    def build_request_params(self, text: str, from_lang: str, to_lang: str) -> Dict:
        """构建请求参数"""
        pass


class ITranslationService(ABC):
    """翻译服务接口"""
    
    @abstractmethod
    def translate(self, text: str) -> TranslationResult:
        """翻译文本"""
        pass
    
    @abstractmethod
    def detect_language(self, text: str) -> str:
        """检测语言"""
        pass
    
    @abstractmethod
    def get_translation_direction(self, text: str) -> Tuple[str, str]:
        """获取翻译方向"""
        pass


class IHistoryManager(ABC):
    """历史记录管理接口"""
    
    @abstractmethod
    def add_record(self, original: str, translated: str, direction: str) -> None:
        """添加记录"""
        pass
    
    @abstractmethod
    def get_recent_records(self, limit: int = 10) -> List[HistoryRecord]:
        """获取最近记录"""
        pass
    
    @abstractmethod
    def clear_history(self) -> None:
        """清空历史"""
        pass


class IScriptFilter(ABC):
    """Script Filter接口"""
    
    @abstractmethod
    def process_query(self, query: str) -> Dict:
        """处理查询"""
        pass
    
    @abstractmethod
    def format_results(self, results: List) -> Dict:
        """格式化结果"""
        pass
    
    @abstractmethod
    def handle_error(self, error: Exception) -> Dict:
        """处理错误"""
        pass