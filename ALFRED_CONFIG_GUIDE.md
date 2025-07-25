# Alfred界面配置指南

## 🎯 在Alfred界面直接配置API密钥

### 1. 安装workflow
双击 `Youdao-Translator-v1.0.1.alfredworkflow` 文件安装

### 2. 打开配置界面
1. 打开Alfred Preferences（快捷键：⌘,）
2. 点击 "Workflows" 标签
3. 在左侧列表中找到 "Youdao Translator"
4. 点击右上角的配置按钮 **[⚙️]**

### 3. 输入API密钥
在弹出的配置界面中：
- **App Key**: 输入你的有道翻译应用ID
- **App Secret**: 输入你的有道翻译应用密钥

### 4. 保存配置
点击 "Save" 保存配置

### 5. 测试功能
在Alfred中输入：
- `yd hello` → 应该显示 "你好"
- `yd 测试` → 应该显示 "test"
- `yd config` → 检查配置状态

## 🔑 获取API密钥

1. 访问 [有道智云](https://ai.youdao.com/)
2. 注册账号并登录
3. 创建翻译应用
4. 获取App Key和App Secret

## ❓ 常见问题

### Q: 找不到配置按钮？
A: 确保选中了"Youdao Translator"workflow，配置按钮在右上角

### Q: 配置后仍提示需要配置？
A: 检查App Key和App Secret是否正确输入，没有多余空格

### Q: 翻译没有反应？
A: 
1. 检查网络连接
2. 确认API密钥有效
3. 检查有道智云账户余额

## 🎉 优势

- ✅ 无需编辑配置文件
- ✅ 界面友好，操作简单
- ✅ 配置即时生效
- ✅ 支持配置验证