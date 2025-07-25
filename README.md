# Alfred Youdao Translator

🚀 快速中英文翻译的 Alfred Workflow，使用有道翻译 API 实现智能翻译。

## ✨ 功能特性

- 🔄 **智能语言检测** - 自动识别中英文并进行互译
- 📚 **翻译历史** - 本地保存翻译记录，支持搜索
- ⚡ **快速响应** - 优化的网络请求和缓存机制
- 🛡️ **错误处理** - 完善的错误提示和重试机制
- ⌨️ **快捷操作** - 支持多种复制方式
- 🎯 **精准翻译** - 基于有道翻译 API 的专业翻译服务

## 🚀 快速开始

### 安装要求

- macOS 10.12+
- Alfred 4+ (需要 Powerpack)
- Python 3.6+

### 安装步骤

1. **获取 API 密钥**
   - 访问 [有道智云](https://ai.youdao.com/) 注册账号
   - 创建应用获取 `app_key` 和 `app_secret`

2. **安装 Workflow**
   - 下载并双击 `.alfredworkflow` 文件
   - 或手动复制到 Alfred workflows 目录

3. **配置 API 密钥**（两种方式任选其一）
   
   **方式A：Alfred界面配置（推荐）**
   - 打开Alfred Preferences > Workflows
   - 找到"Youdao Translator"workflow
   - 点击右上角的配置按钮 [⚙️]
   - 在弹出的配置界面中输入：
     - App Key: 你的应用ID
     - App Secret: 你的应用密钥
   
   **方式B：配置文件方式**
   ```bash
   # 在 workflow 目录中编辑 config/config.json
   {
     "app_key": "你的应用ID",
     "app_secret": "你的应用密钥"
   }
   ```

4. **安装依赖**
   ```bash
   pip3 install -r requirements.txt
   ```

## 📖 使用指南

### 基本翻译

| 命令 | 说明 | 示例 |
|------|------|------|
| `yd <文本>` | 翻译文本 | `yd hello` → 你好 |
| `yd <中文>` | 翻译中文 | `yd 你好` → hello |

### 历史记录

| 命令 | 说明 |
|------|------|
| `yd history` | 查看翻译历史 |
| `yd history <关键词>` | 搜索历史记录 |

### 系统命令

| 命令 | 说明 |
|------|------|
| `yd config` | 检查配置状态 |

### 快捷键

- **回车** - 复制译文到剪贴板
- **⌘ + 回车** - 复制原文到剪贴板  
- **⌥ + 回车** - 复制原文和译文

## 🏗️ 项目结构

```
alfred-youdao-translator/
├── main.py                    # Alfred Script Filter 入口
├── info.plist                 # Alfred workflow 配置
├── src/                       # 源代码目录
│   ├── models.py              # 数据模型
│   ├── interfaces.py          # 接口定义
│   ├── config_manager.py      # 配置管理
│   ├── youdao_client.py       # 有道 API 客户端
│   ├── translation_service.py # 翻译服务
│   ├── history_manager.py     # 历史记录管理
│   ├── error_handler.py       # 错误处理
│   └── input_validator.py     # 输入验证
├── config/                    # 配置目录
│   ├── config.json           # 用户配置文件
│   └── history.json          # 翻译历史
├── tests/                     # 测试目录
└── requirements.txt           # Python 依赖
```

## 🧪 测试

运行测试脚本验证功能：

```bash
# 运行功能测试
python3 test_workflow.py

# 检查配置
python3 test_workflow.py config

# 运行单元测试
python3 -m pytest tests/
```

## 🔧 开发状态

- ✅ **项目结构** - 完整的模块化架构
- ✅ **配置管理** - 支持 API 密钥配置和验证
- ✅ **API 客户端** - 有道翻译 API 集成，支持重试
- ✅ **翻译服务** - 智能语言检测和翻译
- ✅ **历史管理** - 本地历史记录存储和搜索
- ✅ **Alfred 集成** - 完整的 Script Filter 实现
- ✅ **错误处理** - 统一的错误处理和用户提示
- ✅ **输入验证** - 完善的输入验证和边界处理
- ✅ **Workflow 配置** - Alfred workflow 配置文件
- ✅ **测试覆盖** - 单元测试和集成测试
- ✅ **文档** - 完整的用户文档和开发文档

## 🐛 故障排除

### 常见问题

1. **配置错误**
   - 检查 API 密钥配置
   - 确认有道智云账户状态

2. **网络问题**
   - 检查网络连接
   - 尝试使用 VPN

3. **Python 环境**
   - 确认 Python 3.6+ 已安装
   - 安装必要依赖：`pip3 install requests`

### 调试模式

编辑 `src/error_handler.py` 启用调试模式获取详细错误信息。

## 📄 许可证

MIT License - 详见 LICENSE 文件

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📞 支持

- 项目主页：[GitHub Repository]
- 问题反馈：[GitHub Issues]
- 有道翻译 API：[有道智云](https://ai.youdao.com/)

---

⭐ 如果这个项目对你有帮助，请给个 Star！