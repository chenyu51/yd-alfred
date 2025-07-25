"""
历史记录管理器测试
"""
import unittest
import tempfile
import os
import json
from datetime import datetime, timedelta
from src.history_manager import HistoryManager
from src.models import HistoryRecord


class TestHistoryManager(unittest.TestCase):
    """历史记录管理器测试类"""
    
    def setUp(self):
        """测试前准备"""
        self.temp_dir = tempfile.mkdtemp()
        self.history_file = os.path.join(self.temp_dir, "history.json")
        self.history_manager = HistoryManager(self.history_file)
    
    def tearDown(self):
        """测试后清理"""
        if os.path.exists(self.history_file):
            os.remove(self.history_file)
        os.rmdir(self.temp_dir)
    
    def test_add_record(self):
        """测试添加记录"""
        self.history_manager.add_record("hello", "你好", "en-zh")
        
        records = self.history_manager.get_recent_records(10)
        self.assertEqual(len(records), 1)
        
        record = records[0]
        self.assertEqual(record.original_text, "hello")
        self.assertEqual(record.translated_text, "你好")
        self.assertEqual(record.from_language, "en")
        self.assertEqual(record.to_language, "zh")
    
    def test_add_duplicate_record(self):
        """测试添加重复记录"""
        # 添加相同的翻译记录两次
        self.history_manager.add_record("hello", "你好", "en-zh")
        self.history_manager.add_record("hello", "你好", "en-zh")
        
        records = self.history_manager.get_recent_records(10)
        # 应该只有一条记录，但时间戳会更新
        self.assertEqual(len(records), 1)
    
    def test_get_recent_records_limit(self):
        """测试获取最近记录的数量限制"""
        # 添加15条记录
        for i in range(15):
            self.history_manager.add_record(f"text_{i}", f"译文_{i}", "en-zh")
        
        # 获取最近10条
        records = self.history_manager.get_recent_records(10)
        self.assertEqual(len(records), 10)
        
        # 验证是按时间倒序排列
        for i in range(1, len(records)):
            self.assertGreaterEqual(records[i-1].timestamp, records[i].timestamp)
    
    def test_clear_history(self):
        """测试清空历史"""
        # 添加一些记录
        self.history_manager.add_record("hello", "你好", "en-zh")
        self.history_manager.add_record("world", "世界", "en-zh")
        
        # 验证记录存在
        self.assertEqual(len(self.history_manager.get_recent_records(10)), 2)
        
        # 清空历史
        self.history_manager.clear_history()
        
        # 验证历史已清空
        self.assertEqual(len(self.history_manager.get_recent_records(10)), 0)
    
    def test_search_history(self):
        """测试搜索历史记录"""
        # 添加测试数据
        self.history_manager.add_record("hello world", "你好世界", "en-zh")
        self.history_manager.add_record("good morning", "早上好", "en-zh")
        self.history_manager.add_record("thank you", "谢谢", "en-zh")
        
        # 搜索包含"hello"的记录
        results = self.history_manager.search_history("hello")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].original_text, "hello world")
        
        # 搜索包含"好"的记录
        results = self.history_manager.search_history("好")
        self.assertEqual(len(results), 2)  # "你好世界" 和 "早上好"
        
        # 空搜索应该返回最近记录
        results = self.history_manager.search_history("")
        self.assertEqual(len(results), 3)
    
    def test_get_history_count(self):
        """测试获取历史记录数量"""
        self.assertEqual(self.history_manager.get_history_count(), 0)
        
        self.history_manager.add_record("hello", "你好", "en-zh")
        self.assertEqual(self.history_manager.get_history_count(), 1)
        
        self.history_manager.add_record("world", "世界", "en-zh")
        self.assertEqual(self.history_manager.get_history_count(), 2)
    
    def test_remove_record(self):
        """测试删除记录"""
        self.history_manager.add_record("hello", "你好", "en-zh")
        records = self.history_manager.get_recent_records(10)
        
        record_id = records[0].id
        
        # 删除记录
        result = self.history_manager.remove_record(record_id)
        self.assertTrue(result)
        
        # 验证记录已删除
        self.assertEqual(self.history_manager.get_history_count(), 0)
        
        # 删除不存在的记录
        result = self.history_manager.remove_record("non_existent_id")
        self.assertFalse(result)
    
    def test_get_statistics(self):
        """测试获取统计信息"""
        # 空历史的统计
        stats = self.history_manager.get_statistics()
        self.assertEqual(stats['total_count'], 0)
        self.assertEqual(stats['zh_to_en_count'], 0)
        self.assertEqual(stats['en_to_zh_count'], 0)
        self.assertIsNone(stats['latest_translation'])
        
        # 添加一些记录
        self.history_manager.add_record("hello", "你好", "en-zh")
        self.history_manager.add_record("你好", "hello", "zh-en")
        self.history_manager.add_record("world", "世界", "en-zh")
        
        stats = self.history_manager.get_statistics()
        self.assertEqual(stats['total_count'], 3)
        self.assertEqual(stats['zh_to_en_count'], 1)
        self.assertEqual(stats['en_to_zh_count'], 2)
        self.assertIsNotNone(stats['latest_translation'])
    
    def test_format_for_alfred(self):
        """测试Alfred格式化"""
        # 添加测试记录
        self.history_manager.add_record("hello", "你好", "en-zh")
        records = self.history_manager.get_recent_records(10)
        
        alfred_items = self.history_manager.format_for_alfred(records)
        
        self.assertEqual(len(alfred_items), 1)
        item = alfred_items[0]
        
        self.assertEqual(item['title'], "你好")
        self.assertIn("hello", item['subtitle'])
        self.assertIn("英文→中文", item['subtitle'])
        self.assertEqual(item['arg'], "你好")
        self.assertTrue(item['valid'])
        self.assertIn('mods', item)
        self.assertEqual(item['mods']['cmd']['arg'], "hello")
    
    def test_format_for_alfred_long_text(self):
        """测试长文本的Alfred格式化"""
        long_original = "This is a very long text that should be truncated when displayed"
        long_translated = "这是一个很长的文本，在显示时应该被截断处理"
        
        self.history_manager.add_record(long_original, long_translated, "en-zh")
        records = self.history_manager.get_recent_records(10)
        
        alfred_items = self.history_manager.format_for_alfred(records)
        item = alfred_items[0]
        
        # 标题和副标题中的文本应该被截断
        self.assertLess(len(item['title']), len(long_translated))
        self.assertIn("...", item['subtitle'])
        
        # 但arg中应该是完整的译文
        self.assertEqual(item['arg'], long_translated)
    
    def test_create_history_help_item(self):
        """测试创建历史帮助项"""
        # 添加一些记录
        self.history_manager.add_record("hello", "你好", "en-zh")
        self.history_manager.add_record("你好", "hello", "zh-en")
        
        help_item = self.history_manager.create_history_help_item()
        
        self.assertEqual(help_item['uid'], 'history_help')
        self.assertEqual(help_item['title'], '翻译历史记录')
        self.assertIn('共 2 条记录', help_item['subtitle'])
        self.assertIn('中→英: 1', help_item['subtitle'])
        self.assertIn('英→中: 1', help_item['subtitle'])
        self.assertFalse(help_item['valid'])
    
    def test_create_no_history_item(self):
        """测试创建无历史记录提示项"""
        no_history_item = self.history_manager.create_no_history_item()
        
        self.assertEqual(no_history_item['uid'], 'no_history')
        self.assertEqual(no_history_item['title'], '暂无翻译历史')
        self.assertIn('开始翻译后', no_history_item['subtitle'])
        self.assertFalse(no_history_item['valid'])
    
    def test_corrupted_history_file(self):
        """测试损坏的历史文件处理"""
        # 创建损坏的JSON文件
        with open(self.history_file, 'w') as f:
            f.write('invalid json content')
        
        # 应该返回空列表而不是崩溃
        records = self.history_manager.get_recent_records(10)
        self.assertEqual(len(records), 0)
        
        # 添加新记录应该正常工作
        self.history_manager.add_record("hello", "你好", "en-zh")
        records = self.history_manager.get_recent_records(10)
        self.assertEqual(len(records), 1)
    
    def test_history_size_limit(self):
        """测试历史记录数量限制"""
        # 添加超过50条记录
        for i in range(55):
            self.history_manager.add_record(f"text_{i}", f"译文_{i}", "en-zh")
        
        # 应该只保留最多50条记录
        records = self.history_manager.get_recent_records(100)
        self.assertLessEqual(len(records), 50)


if __name__ == '__main__':
    unittest.main()