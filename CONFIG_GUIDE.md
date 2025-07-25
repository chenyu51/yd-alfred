# API密钥配置指南

## 🔑 获取有道翻译API密钥

### 1. 注册有道智云账号
1. 访问 [有道智云](https://ai.youdao.com/)
2. 点击"注册"创建账号
3. 完成邮箱验证

### 2. 创建翻译应用
1. 登录后进入控制台
2. 点击"创建应用"
3. 填写应用信息：
   - 应用名称：Alfred Translator（或任意名称）
   - 应用类型：API
   - 接入方式：API接入
4. 选择服务：文本翻译
5. 提交申请

### 3. 获取密钥信息
创建成功后，你会得到：
- **应用ID (App Key)**：类似 `1a2b3c4d5e6f7g8h`
- **应用密钥 (App Secret)**：类似 `AbCdEfGhIjKlMnOpQrStUvWxYz123456`

## ⚙️ 配置workflow

### 方法1：使用配置助手（推荐）
```bash
# 在workflow目录中运行
python3 setup_config.py
```

按提示输入你的App Key和App Secret即可。

### 方法2：手动编辑配置文件
1. 找到workflow目录中的 `config/config.json.template`
2. 复制为 `config/config.json`
3. 编辑文件内容：

```json
{
  "app_key": "你的应用ID",
  "app_secret": "你的应用密钥",
  "api_url": "https://openapi.youdao.com/api",
  "timeout": 5,
  "max_history": 10
}
```

### 方法3：通过Alfred检查配置
在Alfred中输入 `yd config` 可以检查当前配置状态。

## 🧪 测试配置

### 1. 使用配置助手测试
配置助手会自动测试API连接。

### 2. 手动测试
```bash
# 在workflow目录中运行
python3 main_fixed.py "hello"
```

如果配置正确，应该返回翻译结果。

### 3. 在Alfred中测试
输入 `yd hello`，应该显示翻译结果"你好"。

## ❌ 常见问题

### 1. "需要配置API密钥"
- 确认已正确配置config.json文件
- 检查App Key和App Secret是否正确
- 确认不是模板中的占位符文本

### 2. "API密钥无效"
- 检查有道智云控制台中应用状态
- 确认密钥复制时没有多余空格
- 重新生成密钥并更新配置

### 3. "账户已经欠费"
- 登录有道智云查看账户余额
- 有道翻译API有免费额度，超出后需要充值

### 4. "访问频率受限"
- 有道API有调用频率限制
- 等待一段时间后重试
- 考虑升级API套餐

## 💰 费用说明

有道翻译API提供：
- **免费额度**：每月一定量的免费翻译次数
- **按量付费**：超出免费额度后按次数收费
- **套餐包**：可购买更优惠的翻译包

具体费用请查看 [有道智云定价](https://ai.youdao.com/product-fanyi-text.s)

## 🔒 安全提示

- 不要将API密钥分享给他人
- 不要在公开代码中包含密钥
- 定期检查API使用情况
- 如有泄露，及时重新生成密钥

## 📞 获取帮助

如果遇到问题：
1. 查看 [有道智云文档](https://ai.youdao.com/docs/doc-trans-api.s)
2. 检查 TROUBLESHOOTING.md 文件
3. 运行 `python3 debug.py test` 进行诊断