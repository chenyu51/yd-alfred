# Alfred 5.x 兼容性指南

## 兼容性问题解决方案

如果你遇到"The selected Workflow is incompatible with this version of Alfred"错误，请按以下步骤操作：

### 方案1：使用兼容版本（推荐）

1. **下载最新的workflow包**
   - 确保使用最新版本的 `Youdao-Translator-v1.0.0.alfredworkflow`

2. **手动安装**
   - 解压 `.alfredworkflow` 文件（重命名为 `.zip` 后解压）
   - 将解压后的文件夹复制到Alfred workflows目录
   - 路径通常为：`~/Library/Application Support/Alfred/Alfred.alfredpreferences/workflows/`

### 方案2：修改配置

如果仍有问题，请手动修改workflow配置：

1. **打开Alfred Preferences**
   - 进入 Workflows 标签
   - 找到 "Youdao Translator" workflow

2. **修改Script Filter**
   - 双击Script Filter组件
   - 将Script内容修改为以下之一：

   **选项A（推荐 - 独立版本）**：
   ```bash
   python3 main_standalone.py "{query}"
   ```

   **选项B（兼容版本）**：
   ```bash
   python3 main_compat.py "{query}"
   ```

   **选项C（使用完整路径）**：
   ```bash
   /usr/bin/python3 main_standalone.py "{query}"
   ```

   **选项D（Homebrew Python）**：
   ```bash
   /opt/homebrew/bin/python3 main_standalone.py "{query}"
   ```

### 方案3：使用不同的入口脚本

workflow包含多个入口脚本，按兼容性排序：

1. **main_standalone.py** - 独立版本，无模块依赖，最高兼容性
2. **main_compat.py** - 兼容版本，功能简化
3. **main_simple.py** - 简化版本，基础功能
4. **main_universal.py** - 通用版本，完整功能
5. **main.py** - 完整版本，最新特性

### 方案4：检查Python环境

1. **确认Python版本**
   ```bash
   python3 --version
   ```
   需要Python 3.6或更高版本

2. **安装依赖**
   ```bash
   pip3 install requests
   # 或者
   pip3 install --break-system-packages requests
   ```

3. **测试功能**
   ```bash
   cd /path/to/workflow
   python3 main_compat.py "hello"
   ```

### 方案5：创建新的workflow

如果以上方法都不行，可以手动创建workflow：

1. **在Alfred中创建新的Blank Workflow**

2. **添加Script Filter**
   - Keyword: `yd`
   - Script: `python3 main_compat.py "{query}"`
   - 确保"with space"选项已勾选

3. **添加Copy to Clipboard输出**
   - 连接Script Filter到Copy to Clipboard
   - Text: `{query}`

4. **复制文件**
   - 将所有源文件复制到新workflow目录

### 常见问题

**Q: 为什么会出现兼容性问题？**
A: Alfred 5.x对workflow格式有更严格的要求，某些配置可能不兼容。

**Q: 哪个入口脚本最稳定？**
A: `main_standalone.py` 是独立版本，所有代码在一个文件中，无模块依赖，最稳定。

**Q: 如何确认workflow正常工作？**
A: 在Alfred中输入 `yd hello`，应该显示翻译结果"你好"。

**Q: Python路径问题怎么解决？**
A: 运行 `which python3` 查看正确路径，然后在Alfred中更新Script内容。

### 调试步骤

1. **基础测试**
   ```bash
   python3 main_standalone.py "hello"
   ```

2. **检查依赖**
   ```bash
   python3 -c "import requests; print('OK')"
   ```

3. **查看Alfred日志**
   - 打开Console.app
   - 搜索"Alfred"查看错误信息

### 获取帮助

如果问题仍然存在，请提供：
1. Alfred版本号
2. macOS版本
3. Python版本：`python3 --version`
4. 错误截图
5. Console.app中的错误日志

## 版本历史

- v1.0.1: 修复Alfred 5.x兼容性问题
- v1.0.0: 初始版本

---

**注意**: 如果你使用的是Alfred 4.x或更早版本，请使用 `main.py` 作为入口脚本以获得完整功能。