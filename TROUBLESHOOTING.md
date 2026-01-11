# Alfred 5.x 故障排除指南

## 常见问题及解决方案

### 1. 安装后无法翻译

**症状**: 输入 `yd hello` 后没有显示翻译结果，只显示其他搜索选项

**可能原因**:
- Python路径不正确
- 依赖模块未安装
- 权限问题

**解决步骤**:

1. **检查Python路径**
   ```bash
   which python3
   ```
   记下输出的路径（如 `/opt/homebrew/bin/python3`）

2. **在Alfred中检查workflow设置**
   - 打开Alfred Preferences
   - 进入Workflows标签
   - 找到"Youdao Translator"
   - 双击Script Filter组件
   - 确认Script内容为正确的Python路径

3. **安装依赖**
   ```bash
   pip3 install requests
   # 或者如果上面不行：
   /opt/homebrew/bin/python3 -m pip install requests
   ```

4. **测试基本功能**
   在workflow目录中运行：
   ```bash
   python3 debug.py test
   ```

### 2. Python路径问题

**不同系统的常见Python路径**:
- Homebrew: `/opt/homebrew/bin/python3`
- MacPorts: `/opt/local/bin/python3`
- 系统自带: `/usr/bin/python3`
- pyenv: `~/.pyenv/shims/python3`

**修复方法**:
1. 找到正确的Python路径：`which python3`
2. 在Alfred workflow设置中更新Script内容
3. 或者创建符号链接：
   ```bash
   sudo ln -sf /opt/homebrew/bin/python3 /usr/local/bin/python3
   ```

### 3. 权限问题

**症状**: 出现权限相关错误

**解决方法**:
```bash
# 给脚本执行权限
chmod +x main_simple.py
chmod +x debug.py

# 检查配置目录权限
ls -la config/
```

### 4. 模块导入错误

**症状**: 显示"模块导入错误"

**解决步骤**:
1. 确认requests模块已安装：
   ```bash
   python3 -c "import requests; print('OK')"
   ```

2. 如果失败，重新安装：
   ```bash
   pip3 install --upgrade requests
   ```

3. 检查Python路径是否一致：
   ```bash
   which python3
   which pip3
   ```

### 5. API连接问题

**症状**: 显示"翻译失败"或网络错误

**解决步骤**:
1. 测试API连接：
   ```bash
   python3 debug.py test
   ```

2. 检查网络连接
3. 确认API密钥有效（需要自行配置）

### 6. Alfred 5.x特定问题

**Script Filter版本兼容性**:
- 确保info.plist中version设置为5
- 使用完整的Python路径
- 检查输出格式是否符合Alfred 5.x要求

### 7. 调试步骤

1. **基础测试**:
   ```bash
   cd /path/to/workflow
   python3 main_simple.py "hello"
   ```

2. **调试信息**:
   ```bash
   python3 debug.py debug
   ```

3. **API测试**:
   ```bash
   python3 debug.py test
   ```

4. **查看Alfred日志**:
   - 打开Console.app
   - 搜索"Alfred"
   - 查看相关错误信息

### 8. 重新安装步骤

如果以上方法都不行：

1. **完全卸载**:
   - 在Alfred Preferences中删除workflow
   - 清理缓存：`rm -rf ~/Library/Caches/com.runningwithcrayons.Alfred/Workflow\ Data/com.youdao.translator`

2. **重新安装**:
   - 下载最新的.alfredworkflow文件
   - 双击安装
   - 按照上述步骤配置Python路径

3. **验证安装**:
   ```bash
   python3 debug.py test
   ```

### 9. 获取帮助

如果问题仍然存在，请提供以下信息：

1. macOS版本
2. Alfred版本
3. Python版本：`python3 --version`
4. Python路径：`which python3`
5. 调试输出：`python3 debug.py debug`
6. Alfred Console中的错误信息

## 快速修复脚本

创建一个快速修复脚本：

```bash
#!/bin/bash
# 快速修复脚本

echo "🔧 Alfred Youdao Translator 快速修复"

# 检查Python
PYTHON_PATH=$(which python3)
echo "Python路径: $PYTHON_PATH"

# 安装依赖
echo "📦 安装依赖..."
$PYTHON_PATH -m pip install requests

# 测试功能
echo "🧪 测试功能..."
$PYTHON_PATH debug.py test

echo "✅ 修复完成！"
```

将此脚本保存为 `fix.sh` 并运行：`chmod +x fix.sh && ./fix.sh`
