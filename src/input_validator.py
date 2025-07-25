"""
输入验证模块
"""
import re
from typing import Tuple, Optional, List
from .models import AlfredItem


class InputValidator:
    """输入验证器"""
    
    def __init__(self):
        """初始化验证器"""
        self.max_text_length = 5000  # 有道API限制
        self.min_text_length = 1
        
        # 支持的命令
        self.supported_commands = ['history', 'config', 'help', 'clear']
    
    def validate_translation_input(self, text: str) -> Tuple[bool, Optional[str], Optional[AlfredItem]]:
        """验证翻译输入
        
        Args:
            text: 输入文本
            
        Returns:
            Tuple[bool, Optional[str], Optional[AlfredItem]]: (是否有效, 错误消息, 错误项)
        """
        if not text:
            return False, "输入不能为空", self._create_empty_input_item()
        
        # 去除首尾空白
        text = text.strip()
        
        if not text:
            return False, "输入不能只包含空白字符", self._create_whitespace_only_item()
        
        # 检查长度
        if len(text) < self.min_text_length:
            return False, "输入文本过短", self._create_too_short_item()
        
        if len(text) > self.max_text_length:
            return False, f"输入文本过长，最多支持{self.max_text_length}字符", self._create_too_long_item(len(text))
        
        # 检查是否包含有效字符
        if not self._contains_valid_characters(text):
            return False, "输入文本不包含有效的可翻译字符", self._create_invalid_chars_item()
        
        # 检查是否为纯数字或符号
        if self._is_only_numbers_or_symbols(text):
            return False, "输入不能只包含数字和符号", self._create_numbers_only_item()
        
        return True, None, None
    
    def validate_command_input(self, command: str) -> Tuple[bool, Optional[str], Optional[List[AlfredItem]]]:
        """验证命令输入
        
        Args:
            command: 命令字符串
            
        Returns:
            Tuple[bool, Optional[str], Optional[List[AlfredItem]]]: (是否有效, 错误消息, 建议项列表)
        """
        if not command:
            return True, None, self._create_command_help_items()
        
        command = command.strip().lower()
        parts = command.split(' ', 1)
        main_command = parts[0]
        
        if main_command in self.supported_commands:
            return True, None, None
        else:
            # 提供命令建议
            suggestions = self._get_command_suggestions(main_command)
            return False, f"未知命令: {main_command}", suggestions
    
    def sanitize_input(self, text: str) -> str:
        """清理输入文本
        
        Args:
            text: 原始输入
            
        Returns:
            str: 清理后的文本
        """
        if not text:
            return ""
        
        # 去除首尾空白
        text = text.strip()
        
        # 替换多个连续空白为单个空格
        text = re.sub(r'\s+', ' ', text)
        
        # 移除控制字符（保留换行符和制表符）
        text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', text)
        
        return text
    
    def detect_input_type(self, text: str) -> str:
        """检测输入类型
        
        Args:
            text: 输入文本
            
        Returns:
            str: 输入类型 ('command', 'translation', 'empty')
        """
        if not text or not text.strip():
            return 'empty'
        
        text = text.strip().lower()
        
        # 检查是否为命令
        if text.startswith(tuple(self.supported_commands)):
            return 'command'
        
        return 'translation'
    
    def _contains_valid_characters(self, text: str) -> bool:
        """检查是否包含有效字符
        
        Args:
            text: 输入文本
            
        Returns:
            bool: 是否包含有效字符
        """
        # 检查是否包含字母或中文字符
        has_letters = bool(re.search(r'[a-zA-Z]', text))
        has_chinese = bool(re.search(r'[\u4e00-\u9fff]', text))
        
        return has_letters or has_chinese
    
    def _is_only_numbers_or_symbols(self, text: str) -> bool:
        """检查是否只包含数字和符号
        
        Args:
            text: 输入文本
            
        Returns:
            bool: 是否只包含数字和符号
        """
        # 移除空白字符后检查
        text_no_space = re.sub(r'\s', '', text)
        
        # 如果移除数字、标点和符号后为空，则认为只包含数字和符号
        remaining = re.sub(r'[0-9\W]', '', text_no_space)
        
        return len(remaining) == 0 and len(text_no_space) > 0
    
    def _get_command_suggestions(self, command: str) -> List[AlfredItem]:
        """获取命令建议
        
        Args:
            command: 输入的命令
            
        Returns:
            List[AlfredItem]: 建议项列表
        """
        suggestions = []
        
        # 基于编辑距离的模糊匹配
        for cmd in self.supported_commands:
            if self._calculate_similarity(command, cmd) > 0.5:
                suggestions.append(self._create_command_suggestion_item(cmd))
        
        # 如果没有相似的命令，显示所有可用命令
        if not suggestions:
            suggestions = self._create_command_help_items()
        
        return suggestions
    
    def _calculate_similarity(self, s1: str, s2: str) -> float:
        """计算字符串相似度
        
        Args:
            s1: 字符串1
            s2: 字符串2
            
        Returns:
            float: 相似度 (0-1)
        """
        if not s1 or not s2:
            return 0.0
        
        # 简单的相似度计算
        max_len = max(len(s1), len(s2))
        common_chars = sum(1 for c in s1 if c in s2)
        
        return common_chars / max_len
    
    def _create_empty_input_item(self) -> AlfredItem:
        """创建空输入提示项"""
        return AlfredItem(
            uid="empty_input",
            title="请输入要翻译的文本",
            subtitle="支持中英文互译，例如：hello 或 你好",
            arg="",
            valid=False,
            icon={"type": "default", "path": "icon.png"}
        )
    
    def _create_whitespace_only_item(self) -> AlfredItem:
        """创建只包含空白字符提示项"""
        return AlfredItem(
            uid="whitespace_only",
            title="输入不能只包含空格",
            subtitle="请输入有效的文本内容",
            arg="",
            valid=False,
            icon={"type": "default", "path": "icon.png"}
        )
    
    def _create_too_short_item(self) -> AlfredItem:
        """创建文本过短提示项"""
        return AlfredItem(
            uid="text_too_short",
            title="输入文本过短",
            subtitle="请输入至少1个字符",
            arg="",
            valid=False,
            icon={"type": "default", "path": "icon.png"}
        )
    
    def _create_too_long_item(self, length: int) -> AlfredItem:
        """创建文本过长提示项"""
        return AlfredItem(
            uid="text_too_long",
            title="输入文本过长",
            subtitle=f"当前{length}字符，最多支持{self.max_text_length}字符",
            arg="",
            valid=False,
            icon={"type": "default", "path": "icon.png"}
        )
    
    def _create_invalid_chars_item(self) -> AlfredItem:
        """创建无效字符提示项"""
        return AlfredItem(
            uid="invalid_chars",
            title="输入文本无效",
            subtitle="请输入包含字母或中文的文本",
            arg="",
            valid=False,
            icon={"type": "default", "path": "icon.png"}
        )
    
    def _create_numbers_only_item(self) -> AlfredItem:
        """创建纯数字提示项"""
        return AlfredItem(
            uid="numbers_only",
            title="不支持纯数字翻译",
            subtitle="请输入包含文字的内容",
            arg="",
            valid=False,
            icon={"type": "default", "path": "icon.png"}
        )
    
    def _create_command_suggestion_item(self, command: str) -> AlfredItem:
        """创建命令建议项"""
        command_descriptions = {
            'history': '查看翻译历史记录',
            'config': '检查配置状态',
            'help': '显示帮助信息',
            'clear': '清空翻译历史'
        }
        
        description = command_descriptions.get(command, '执行命令')
        
        return AlfredItem(
            uid=f"cmd_suggest_{command}",
            title=f"yd {command}",
            subtitle=description,
            arg=command,
            valid=True,
            autocomplete=command,
            icon={"type": "default", "path": "icon.png"}
        )
    
    def _create_command_help_items(self) -> List[AlfredItem]:
        """创建命令帮助项列表"""
        items = []
        
        command_info = [
            ('history', '查看翻译历史记录'),
            ('config', '检查API配置状态'),
            ('help', '显示详细帮助信息'),
            ('clear', '清空翻译历史记录')
        ]
        
        for cmd, desc in command_info:
            items.append(AlfredItem(
                uid=f"cmd_help_{cmd}",
                title=f"yd {cmd}",
                subtitle=desc,
                arg=cmd,
                valid=True,
                autocomplete=cmd,
                icon={"type": "default", "path": "icon.png"}
            ))
        
        return items
    
    def get_usage_examples(self) -> List[AlfredItem]:
        """获取使用示例"""
        examples = [
            ("hello", "翻译英文单词"),
            ("你好", "翻译中文词语"),
            ("How are you?", "翻译英文句子"),
            ("今天天气很好", "翻译中文句子"),
            ("yd history", "查看翻译历史"),
            ("yd config", "检查配置状态")
        ]
        
        items = []
        for example, description in examples:
            items.append(AlfredItem(
                uid=f"example_{hash(example)}",
                title=example,
                subtitle=description,
                arg=example,
                valid=True,
                autocomplete=example,
                icon={"type": "default", "path": "icon.png"}
            ))
        
        return items