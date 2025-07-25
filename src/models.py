"""
数据模型定义
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Dict, Any


@dataclass
class TranslationResult:
    """翻译结果数据模型"""
    original_text: str
    translated_text: str
    from_language: str
    to_language: str
    timestamp: datetime
    success: bool
    error_message: Optional[str] = None


@dataclass
class HistoryRecord:
    """历史记录数据模型"""
    id: str
    original_text: str
    translated_text: str
    from_language: str
    to_language: str
    timestamp: datetime


@dataclass
class AlfredItem:
    """Alfred结果项数据模型"""
    uid: str
    title: str
    subtitle: str
    arg: str
    icon: Optional[Dict[str, Any]] = None
    valid: bool = True
    autocomplete: Optional[str] = None
    mods: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为Alfred JSON格式"""
        result = {
            "uid": self.uid,
            "title": self.title,
            "subtitle": self.subtitle,
            "arg": self.arg,
            "valid": self.valid
        }
        
        if self.icon:
            result["icon"] = self.icon
        if self.autocomplete:
            result["autocomplete"] = self.autocomplete
        if self.mods:
            result["mods"] = self.mods
            
        return result


@dataclass
class Config:
    """配置数据模型"""
    app_key: str
    app_secret: str
    api_url: str = "https://openapi.youdao.com/api"
    timeout: int = 5
    max_history: int = 10