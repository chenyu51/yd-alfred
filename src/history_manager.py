"""
翻译历史管理模块
"""
import json
import os
import uuid
from datetime import datetime
from typing import List, Optional
from .interfaces import IHistoryManager
from .models import HistoryRecord


class HistoryManager(IHistoryManager):
    """翻译历史管理器实现"""
    
    def __init__(self, history_file: str = None):
        """初始化历史管理器
        
        Args:
            history_file: 历史文件路径，默认为 config/history.json
        """
        if history_file is None:
            # 获取当前脚本所在目录
            current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            history_file = os.path.join(current_dir, "config", "history.json")
        
        self.history_file = history_file
        self.history_dir = os.path.dirname(history_file)
        
        # 确保历史目录存在
        os.makedirs(self.history_dir, exist_ok=True)
    
    def add_record(self, original: str, translated: str, direction: str) -> None:
        """添加翻译记录
        
        Args:
            original: 原文
            translated: 译文
            direction: 翻译方向，格式为 "from_lang-to_lang"
        """
        try:
            # 解析翻译方向
            if '-' in direction:
                from_lang, to_lang = direction.split('-', 1)
            else:
                from_lang, to_lang = direction, 'unknown'
            
            # 创建新记录
            record = HistoryRecord(
                id=str(uuid.uuid4()),
                original_text=original,
                translated_text=translated,
                from_language=from_lang,
                to_language=to_lang,
                timestamp=datetime.now()
            )
            
            # 读取现有历史
            history = self._load_history()
            
            # 检查是否已存在相同的翻译记录
            existing_record = None
            for existing in history:
                if (existing.original_text == original and 
                    existing.translated_text == translated and
                    existing.from_language == from_lang and
                    existing.to_language == to_lang):
                    existing_record = existing
                    break
            
            if existing_record:
                # 更新现有记录的时间戳
                existing_record.timestamp = datetime.now()
            else:
                # 添加新记录到开头
                history.insert(0, record)
            
            # 限制历史记录数量
            max_history = 50  # 最多保存50条记录
            if len(history) > max_history:
                history = history[:max_history]
            
            # 保存历史
            self._save_history(history)
            
        except Exception as e:
            # 静默处理错误，不影响主要功能
            pass
    
    def get_recent_records(self, limit: int = 10) -> List[HistoryRecord]:
        """获取最近的翻译记录
        
        Args:
            limit: 返回记录数量限制
            
        Returns:
            List[HistoryRecord]: 历史记录列表
        """
        try:
            history = self._load_history()
            
            # 按时间戳排序（最新的在前）
            history.sort(key=lambda x: x.timestamp, reverse=True)
            
            return history[:limit]
            
        except Exception:
            return []
    
    def clear_history(self) -> None:
        """清空翻译历史"""
        try:
            if os.path.exists(self.history_file):
                os.remove(self.history_file)
        except Exception:
            pass
    
    def _load_history(self) -> List[HistoryRecord]:
        """加载历史记录
        
        Returns:
            List[HistoryRecord]: 历史记录列表
        """
        try:
            if not os.path.exists(self.history_file):
                return []
            
            with open(self.history_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            history = []
            for item in data:
                try:
                    record = HistoryRecord(
                        id=item.get('id', str(uuid.uuid4())),
                        original_text=item['original_text'],
                        translated_text=item['translated_text'],
                        from_language=item['from_language'],
                        to_language=item['to_language'],
                        timestamp=datetime.fromisoformat(item['timestamp'])
                    )
                    history.append(record)
                except (KeyError, ValueError):
                    # 跳过损坏的记录
                    continue
            
            return history
            
        except (json.JSONDecodeError, IOError):
            return []
    
    def _save_history(self, history: List[HistoryRecord]) -> None:
        """保存历史记录
        
        Args:
            history: 要保存的历史记录列表
        """
        try:
            data = []
            for record in history:
                data.append({
                    'id': record.id,
                    'original_text': record.original_text,
                    'translated_text': record.translated_text,
                    'from_language': record.from_language,
                    'to_language': record.to_language,
                    'timestamp': record.timestamp.isoformat()
                })
            
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                
        except IOError:
            pass
    
    def search_history(self, query: str, limit: int = 10) -> List[HistoryRecord]:
        """搜索历史记录
        
        Args:
            query: 搜索关键词
            limit: 返回记录数量限制
            
        Returns:
            List[HistoryRecord]: 匹配的历史记录列表
        """
        try:
            if not query or not query.strip():
                return self.get_recent_records(limit)
            
            query = query.strip().lower()
            history = self._load_history()
            
            # 搜索匹配的记录
            matched_records = []
            for record in history:
                if (query in record.original_text.lower() or 
                    query in record.translated_text.lower()):
                    matched_records.append(record)
            
            # 按时间戳排序（最新的在前）
            matched_records.sort(key=lambda x: x.timestamp, reverse=True)
            
            return matched_records[:limit]
            
        except Exception:
            return []
    
    def get_history_count(self) -> int:
        """获取历史记录总数
        
        Returns:
            int: 历史记录数量
        """
        try:
            history = self._load_history()
            return len(history)
        except Exception:
            return 0
    
    def remove_record(self, record_id: str) -> bool:
        """删除指定的历史记录
        
        Args:
            record_id: 记录ID
            
        Returns:
            bool: 是否删除成功
        """
        try:
            history = self._load_history()
            
            # 查找并删除记录
            for i, record in enumerate(history):
                if record.id == record_id:
                    del history[i]
                    self._save_history(history)
                    return True
            
            return False
            
        except Exception:
            return False
    
    def get_statistics(self) -> dict:
        """获取历史统计信息
        
        Returns:
            dict: 统计信息
        """
        try:
            history = self._load_history()
            
            if not history:
                return {
                    'total_count': 0,
                    'zh_to_en_count': 0,
                    'en_to_zh_count': 0,
                    'latest_translation': None
                }
            
            zh_to_en_count = sum(1 for r in history if r.from_language == 'zh' and r.to_language == 'en')
            en_to_zh_count = sum(1 for r in history if r.from_language == 'en' and r.to_language == 'zh')
            
            # 获取最新的翻译记录
            latest_record = max(history, key=lambda x: x.timestamp)
            
            return {
                'total_count': len(history),
                'zh_to_en_count': zh_to_en_count,
                'en_to_zh_count': en_to_zh_count,
                'latest_translation': {
                    'original': latest_record.original_text,
                    'translated': latest_record.translated_text,
                    'timestamp': latest_record.timestamp.isoformat()
                }
            }
            
        except Exception:
            return {
                'total_count': 0,
                'zh_to_en_count': 0,
                'en_to_zh_count': 0,
                'latest_translation': None
            }
    
    def format_for_alfred(self, records: List[HistoryRecord]) -> List[dict]:
        """将历史记录格式化为Alfred显示格式
        
        Args:
            records: 历史记录列表
            
        Returns:
            List[dict]: Alfred格式的记录列表
        """
        alfred_items = []
        
        for record in records:
            # 格式化时间显示
            time_str = record.timestamp.strftime("%m-%d %H:%M")
            
            # 创建语言方向显示
            lang_display = {
                'zh': '中文',
                'en': '英文'
            }
            from_lang_display = lang_display.get(record.from_language, record.from_language)
            to_lang_display = lang_display.get(record.to_language, record.to_language)
            
            # 截断过长的文本
            original_display = record.original_text
            translated_display = record.translated_text
            
            if len(original_display) > 30:
                original_display = original_display[:30] + "..."
            if len(translated_display) > 30:
                translated_display = translated_display[:30] + "..."
            
            alfred_item = {
                'uid': f"history_{record.id}",
                'title': translated_display,
                'subtitle': f"{original_display} ({from_lang_display}→{to_lang_display}) - {time_str}",
                'arg': record.translated_text,  # 复制译文到剪贴板
                'valid': True,
                'icon': {
                    'type': 'default',
                    'path': 'icon.png'
                },
                'mods': {
                    'cmd': {
                        'arg': record.original_text,  # Cmd+Enter复制原文
                        'subtitle': f"复制原文: {record.original_text}"
                    }
                }
            }
            
            alfred_items.append(alfred_item)
        
        return alfred_items
    
    def create_history_help_item(self) -> dict:
        """创建历史记录帮助项
        
        Returns:
            dict: Alfred帮助项
        """
        stats = self.get_statistics()
        
        return {
            'uid': 'history_help',
            'title': '翻译历史记录',
            'subtitle': f"共 {stats['total_count']} 条记录 (中→英: {stats['zh_to_en_count']}, 英→中: {stats['en_to_zh_count']})",
            'arg': '',
            'valid': False,
            'icon': {
                'type': 'default',
                'path': 'icon.png'
            }
        }
    
    def create_no_history_item(self) -> dict:
        """创建无历史记录提示项
        
        Returns:
            dict: Alfred提示项
        """
        return {
            'uid': 'no_history',
            'title': '暂无翻译历史',
            'subtitle': '开始翻译后，历史记录将显示在这里',
            'arg': '',
            'valid': False,
            'icon': {
                'type': 'default',
                'path': 'icon.png'
            }
        }