# 🔒 安全配置指南

## 🎯 安全原则

本项目严格遵循以下安全原则：
- ❌ **绝不在代码中硬编码API密钥**
- ✅ **所有敏感信息通过配置文件管理**
- ✅ **使用明显的占位符标识需要配置的项目**
- ✅ **配置文件不提交到版本控制**

## 🔧 安全配置方法

### 方法1：Alfred界面配置（推荐）
1. 打开Alfred Preferences (⌘,)
2. 进入Workflows标签
3. 选择"Youdao Translator"
4. 点击右上角配置按钮⚙️
5. 输入真实的API密钥
6. 保存配置

### 方法2：配置文件方式
1. 复制配置模板：
   ```bash
   cp config/config.json.template config/config.json
   ```
2. 编辑配置文件：
   ```bash
   nano config/config.json
   ```
3. 替换占位符为真实的API密钥

### 方法3：环境变量方式
```bash
export app_key="你的真实App Key"
export app_secret="你的真实App Secret"
```

## 🛡️ 安全检查

### 运行安全检查脚本
```bash
python3 security_check.py
```

### 检查项目
- ✅ 代码中无硬编码密钥
- ✅ 配置文件使用占位符
- ✅ 测试文件使用安全的测试数据
- ✅ .gitignore正确配置

## 📋 配置文件说明

### config.json.template（模板文件）
```json
{
  "app_key": "请在此处输入您的有道翻译App Key",
  "app_secret": "请在此处输入您的有道翻译App Secret",
  "api_url": "https://openapi.youdao.com/api",
  "timeout": 5,
  "max_history": 10
}
```

### config.json（实际配置）
- 此文件包含真实的API密钥
- 已在.gitignore中排除
- 不会被提交到版本控制

## 🚨 安全警告

### 绝对不要做的事情：
- ❌ 在代码中写入真实的API密钥
- ❌ 提交包含真实密钥的配置文件
- ❌ 在公开场所分享配置文件
- ❌ 在截图中暴露API密钥

### 应该做的事情：
- ✅ 定期更换API密钥
- ✅ 监控API使用情况
- ✅ 使用最小权限原则
- ✅ 定期运行安全检查

## 🔍 密钥泄露应对

如果怀疑API密钥泄露：

1. **立即更换密钥**
   - 登录有道智云控制台
   - 重新生成App Key和App Secret
   - 更新本地配置

2. **检查使用记录**
   - 查看API调用日志
   - 确认是否有异常使用

3. **更新配置**
   - 使用新密钥更新配置
   - 测试功能是否正常

## 📞 获取API密钥

1. 访问[有道智云](https://ai.youdao.com/)
2. 注册并登录账号
3. 创建翻译应用
4. 获取App Key和App Secret
5. 按照上述方法安全配置

## 🔄 定期维护

建议定期执行：
- 运行`python3 security_check.py`检查安全性
- 更新API密钥（建议每6个月）
- 检查.gitignore配置
- 审查配置文件权限

---

**记住：安全是每个人的责任！** 🛡️