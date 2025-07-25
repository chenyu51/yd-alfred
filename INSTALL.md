# Alfred Youdao Translator 安装指南

## 系统要求

- macOS 10.12 或更高版本
- Alfred 4 或更高版本（需要 Powerpack）
- Python 3.6 或更高版本

## 安装步骤

### 1. 下载和安装

1. 下载 workflow 文件
2. 双击 `.alfredworkflow` 文件自动安装
3. 或者手动将文件夹复制到 Alfred workflows 目录

### 2. 配置 API 密钥

1. 访问 [有道智云](https://ai.youdao.com/) 注册账号
2. 创建应用获取 `app_key` 和 `app_secret`
3. 在 Alfred 中输入 `yd config` 检查配置状态
4. 编辑配置文件 `config/config.json`：

```json
{
  "app_key": "你的应用ID",
  "app_secret": "你的应用密钥",
  "api_url": "https://openapi.youdao.com/api",
  "timeout": 5,
  "max_history": 10
}
```

### 3. 安装 Python 依赖

在 workflow 目录中运行：

```bash
pip3 install -r requirements.txt
```

或者使用系统 Python：

```bash
python3 -m pip install requests
```

## 使用方法

### 基本翻译

- `yd hello` - 翻译英文到中文
- `yd 你好` - 翻译中文到英文
- `yd How are you?` - 翻译英文句子

### 历史记录

- `yd history` - 查看翻译历史
- `yd history hello` - 搜索历史记录

### 配置管理

- `yd config` - 检查配置状态

### 快捷键

- **回车** - 复制译文到剪贴板
- **Cmd+回车** - 复制原文到剪贴板
- **Alt+回车** - 复制原文和译文到剪贴板

## 测试安装

运行测试脚本验证安装：

```bash
python3 test_workflow.py
```

检查配置：

```bash
python3 test_workflow.py config
```

## 故障排除

### 常见问题

1. **"配置错误"提示**
   - 检查 API 密钥是否正确配置
   - 确认有道智云账户状态正常

2. **"网络连接失败"**
   - 检查网络连接
   - 确认防火墙设置
   - 尝试使用 VPN

3. **"Python 模块未找到"**
   - 安装 requests 模块：`pip3 install requests`
   - 检查 Python 路径配置

4. **"翻译请求超时"**
   - 检查网络连接稳定性
   - 增加超时时间配置

### 调试模式

编辑 `src/error_handler.py`，将 `debug_mode=True` 启用详细错误信息。

### 日志查看

Alfred 错误日志位置：
- `~/Library/Logs/Alfred/Alfred.log`

## 卸载

1. 在 Alfred Preferences > Workflows 中删除 workflow
2. 删除配置文件（可选）：
   ```bash
   rm -rf ~/Library/Application\ Support/Alfred/Alfred.alfredpreferences/workflows/[workflow-id]
   ```

## 更新

1. 下载新版本的 workflow 文件
2. 双击安装覆盖旧版本
3. 配置文件会自动保留

## 支持

如遇问题，请检查：
1. 系统要求是否满足
2. API 密钥配置是否正确
3. 网络连接是否正常
4. Python 依赖是否安装

更多帮助请访问项目主页或提交 Issue。