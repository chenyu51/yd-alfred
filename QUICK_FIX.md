# 快速修复指南

## 问题描述
Alfred传递的参数是 `{query}` 而不是实际的查询内容。

## 解决方案

### 方法1：安装修复版本（推荐）
1. 双击安装最新的 `Youdao-Translator-v1.0.1.alfredworkflow`
2. 现在使用的是 `main_fixed.py`，它可以处理参数传递问题

### 方法2：手动修改Alfred配置
1. 打开Alfred Preferences > Workflows
2. 找到"Youdao Translator"workflow
3. 双击Script Filter组件
4. 修改Script内容为以下选项之一：

**选项A（推荐）**：
```bash
python3 main_fixed.py "{query}"
```

**选项B**：
```bash
/opt/homebrew/bin/python3 main_fixed.py "{query}"
```

**选项C**：
```bash
python3 main_test.py "{query}"
```

### 方法3：修改scriptargtype
在Alfred的Script Filter配置中：
1. 确保"Argument"设置为"with space"
2. 或者尝试不同的参数传递方式

### 测试步骤
1. 在Alfred中输入 `yd 测试`
2. 应该显示：`Test` (测试 中文 → 英文)
3. 在Alfred中输入 `yd hello`
4. 应该显示：`你好` (hello 英文 → 中文)

### 如果仍有问题
运行调试版本查看详细信息：
```bash
python3 main_debug.py "测试"
```

或者在Alfred中使用调试版本：
```bash
python3 main_debug.py "{query}"
```

## 各版本说明

- `main_fixed.py` - 修复版本，处理参数传递问题
- `main_test.py` - 测试版本，简单的翻译功能
- `main_debug.py` - 调试版本，显示详细信息
- `main_standalone.py` - 独立版本，完整功能
- `main_compat.py` - 兼容版本，最大兼容性

## 预期效果

输入 `yd 测试` 应该显示：
```
Test
测试 (中文 → 英文)
```

输入 `yd hello` 应该显示：
```
你好
hello (英文 → 中文)
```