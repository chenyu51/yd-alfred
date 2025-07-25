#!/usr/bin/env python3
"""
Alfred Youdao Translator - Main Entry Point
"""
import sys
import json
import os
from src.models import AlfredItem
from src.config_manager import ConfigManager
from src.youdao_client import YoudaoAPIClient
from src.translation_service import TranslationService
from src.history_manager import HistoryManager
from src.error_handler import error_handler
from src.input_validator import InputValidator
from src.interfaces import IScriptFilter


class ScriptFilter(IScriptFilter):
    """Alfred Script Filter实现"""
    
    def __init__(self):
        """初始化Script Filter"""
        try:
            # 初始化组件
            self.config_manager = ConfigManager()
            self.history_manager = HistoryManager()
            self.input_validator = InputValidator()
            
            # 加载配置
            config = self.config_manager.load_config()
            
            # 初始化API客户端
            self.api_client = YoudaoAPIClient(
                app_key=config.app_key,
                app_secret=config.app_secret,
                api_url=config.api_url,
                timeout=config.timeout
            )
            
            # 初始化翻译服务
            self.translation_service = TranslationService(
                self.api_client,
                self.config_manager
            )
            
        except Exception as e:
            error_handler.log_error_with_context(e, {'component': 'ScriptFilter.__init__'})
            self.config_manager = None
            self.translation_service = None
            self.history_manager = None
            self.input_validator = InputValidator()  # 输入验证器总是可用
    
    def process_query(self, query: str) -> dict:
        """处理查询
        
        Args:
            query: 用户输入的查询
            
        Returns:
            dict: Alfred JSON格式结果
        """
        try:
            query = query.strip() if query else ""
            
            # 处理历史记录查询
            if query.lower().startswith('history'):
                return self._handle_history_query(query)
            
            # 处理配置查询
            if query.lower().startswith('config'):
                return self._handle_config_query()
            
            # 处理翻译查询
            if query:
                return self._handle_translation_query(query)
            else:
                return self._handle_empty_query()
                
        except Exception as e:
            return self.handle_error(e)
    
    def _handle_translation_query(self, query: str) -> dict:
        """处理翻译查询"""
        try:
            # 清理输入
            query = self.input_validator.sanitize_input(query)
            
            # 验证输入
            is_valid, error_msg, error_item = self.input_validator.validate_translation_input(query)
            if not is_valid:
                return self.format_results([error_item])
            
            if not self.translation_service:
                return self._create_config_error_result()
            
            # 验证配置
            if not self.config_manager.validate_credentials():
                return self._create_config_error_result()
            
            # 执行翻译
            result = self.translation_service.translate(query)
            
            if result.success:
                # 保存到历史记录
                direction = f"{result.from_language}-{result.to_language}"
                if self.history_manager:
                    self.history_manager.add_record(
                        result.original_text,
                        result.translated_text,
                        direction
                    )
                
                # 创建翻译结果项
                items = [self._create_translation_item(result)]
            else:
                # 使用错误处理器创建错误项
                if result.error_message and any(code in result.error_message for code in ['101', '102', '103', '401', '411']):
                    # 提取错误码
                    error_code = '101' if '101' in result.error_message else \
                                '102' if '102' in result.error_message else \
                                '103' if '103' in result.error_message else \
                                '401' if '401' in result.error_message else \
                                '411' if '411' in result.error_message else 'unknown'
                    items = [error_handler.handle_api_error(error_code, result.error_message)]
                else:
                    items = [error_handler.create_error_item("翻译失败", result.error_message or "未知错误")]
            
            return self.format_results(items)
            
        except Exception as e:
            error_handler.log_error_with_context(e, {'query': query, 'function': '_handle_translation_query'})
            items = [error_handler.handle_translation_error(e)]
            return self.format_results(items)
    
    def _handle_history_query(self, query: str) -> dict:
        """处理历史记录查询"""
        if not self.history_manager:
            items = [self._create_error_item("历史记录不可用", "历史记录功能初始化失败")]
            return self.format_results(items)
        
        # 解析历史查询
        parts = query.split(' ', 1)
        search_query = parts[1].strip() if len(parts) > 1 else ""
        
        if search_query:
            # 搜索历史记录
            records = self.history_manager.search_history(search_query, 10)
        else:
            # 获取最近记录
            records = self.history_manager.get_recent_records(10)
        
        if records:
            # 添加帮助项
            alfred_items = [self.history_manager.create_history_help_item()]
            # 添加历史记录项
            alfred_items.extend(self.history_manager.format_for_alfred(records))
        else:
            # 无历史记录
            alfred_items = [self.history_manager.create_no_history_item()]
        
        return {"items": alfred_items}
    
    def _handle_config_query(self) -> dict:
        """处理配置查询"""
        if not self.config_manager:
            items = [self._create_error_item("配置不可用", "配置管理器初始化失败")]
            return self.format_results(items)
        
        config_path = self.config_manager.get_config_path()
        
        if self.config_manager.validate_credentials():
            # 配置有效
            items = [AlfredItem(
                uid="config_valid",
                title="配置状态：正常",
                subtitle=f"API密钥已配置且有效 - 配置文件: {config_path}",
                arg=config_path,
                valid=True
            )]
        else:
            # 配置无效
            error_msg = self.config_manager.get_validation_error()
            items = [AlfredItem(
                uid="config_invalid",
                title="配置状态：需要配置",
                subtitle=f"{error_msg} - 点击打开配置文件",
                arg=config_path,
                valid=True
            )]
        
        return self.format_results(items)
    
    def _handle_empty_query(self) -> dict:
        """处理空查询"""
        # 显示帮助信息和使用示例
        items = [self._create_help_item()]
        
        # 添加使用示例
        examples = self.input_validator.get_usage_examples()[:3]  # 只显示前3个示例
        items.extend(examples)
        
        return self.format_results(items)
    
    def _create_translation_item(self, result) -> AlfredItem:
        """创建翻译结果项"""
        # 语言显示名称
        lang_names = {'zh': '中文', 'en': '英文'}
        from_lang = lang_names.get(result.from_language, result.from_language)
        to_lang = lang_names.get(result.to_language, result.to_language)
        
        # 创建修饰键配置
        mods = {
            "cmd": {
                "arg": result.original_text,
                "subtitle": f"复制原文: {result.original_text}"
            },
            "alt": {
                "arg": f"{result.original_text} | {result.translated_text}",
                "subtitle": f"复制原文和译文: {result.original_text} | {result.translated_text}"
            }
        }
        
        return AlfredItem(
            uid="translation_result",
            title=result.translated_text,
            subtitle=f"{result.original_text} ({from_lang} → {to_lang})",
            arg=result.translated_text,
            valid=True,
            icon={"type": "default", "path": "icon.png"},
            mods=mods
        )
    
    def _create_help_item(self) -> AlfredItem:
        """创建帮助项"""
        return AlfredItem(
            uid="help",
            title="有道翻译 - Youdao Translator",
            subtitle="输入文本进行翻译 | 'yd history' 查看历史 | 'yd config' 检查配置",
            arg="",
            valid=False,
            icon={"type": "default", "path": "icon.png"}
        )
    
    def _create_error_item(self, title: str, subtitle: str) -> AlfredItem:
        """创建错误项"""
        return AlfredItem(
            uid="error",
            title=title,
            subtitle=subtitle,
            arg="",
            valid=False,
            icon={"type": "default", "path": "icon.png"}
        )
    
    def _create_config_error_result(self) -> dict:
        """创建配置错误结果"""
        if self.config_manager:
            error_msg = self.config_manager.get_validation_error()
            config_path = self.config_manager.get_config_path()
        else:
            error_msg = "配置管理器初始化失败"
            config_path = ""
        
        items = [AlfredItem(
            uid="config_error",
            title="配置错误",
            subtitle=f"{error_msg} - 点击打开配置文件",
            arg=config_path,
            valid=True,
            icon={"type": "default", "path": "icon.png"}
        )]
        
        return self.format_results(items)
    
    def format_results(self, results: list) -> dict:
        """格式化结果为Alfred JSON格式"""
        items = []
        for item in results:
            if isinstance(item, AlfredItem):
                items.append(item.to_dict())
            elif isinstance(item, dict):
                items.append(item)
        
        return {"items": items}
    
    def handle_error(self, error: Exception) -> dict:
        """处理错误"""
        error_item = self._create_error_item("发生错误", str(error))
        return self.format_results([error_item])


def main():
    """主入口函数"""
    try:
        # 获取查询参数
        query = sys.argv[1] if len(sys.argv) > 1 else ""
        
        # 创建Script Filter实例
        script_filter = ScriptFilter()
        
        # 处理查询
        result = script_filter.process_query(query)
        
        # 输出结果
        print(json.dumps(result, ensure_ascii=False, indent=2))
        
    except Exception as e:
        # 最后的错误处理
        error_result = {
            "items": [{
                "uid": "fatal_error",
                "title": "系统错误",
                "subtitle": str(e),
                "arg": "",
                "valid": False
            }]
        }
        print(json.dumps(error_result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()