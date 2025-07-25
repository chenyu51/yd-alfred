# 开发指南

## 项目结构

```
alfred-youdao-translator/
├── .gitignore                 # Git忽略文件
├── main_*.py                  # 各种入口脚本版本
├── src/                       # 源代码模块
├── config/                    # 配置文件目录
├── tests/                     # 单元测试
├── dist/                      # 构建产物（被gitignore）
├── build/                     # 构建临时目录（被gitignore）
└── docs/                      # 文档文件
```

## 开发环境设置

### 1. 克隆项目
```bash
git clone <repository-url>
cd alfred-youdao-translator
```

### 2. 安装依赖
```bash
pip3 install -r requirements.txt
```

### 3. 配置API密钥
```bash
cp config/config.json.template config/config.json
# 编辑 config/config.json 添加你的API密钥
```

### 4. 运行测试
```bash
python3 -m pytest tests/
```

## 构建和打包

### 构建workflow
```bash
./build.sh
```

### 测试不同版本
```bash
# 测试独立版本
python3 main_standalone.py "hello"

# 测试修复版本
python3 main_fixed.py "测试"

# 测试调试版本
python3 main_debug.py "test"
```

## 版本说明

- `main.py` - 完整功能版本
- `main_standalone.py` - 独立版本，无模块依赖
- `main_fixed.py` - 修复版本，处理参数传递问题
- `main_compat.py` - 兼容版本，最大兼容性
- `main_test.py` - 测试版本，简化功能
- `main_debug.py` - 调试版本，显示详细信息

## 代码规范

### Python代码风格
- 使用4个空格缩进
- 遵循PEP 8规范
- 使用类型提示
- 添加文档字符串

### 提交规范
- feat: 新功能
- fix: 修复bug
- docs: 文档更新
- style: 代码格式调整
- refactor: 代码重构
- test: 测试相关
- chore: 构建过程或辅助工具的变动

## 调试技巧

### 1. 使用调试版本
```bash
python3 main_debug.py "{query}"
```

### 2. 查看Alfred日志
- 打开Console.app
- 搜索"Alfred"
- 查看相关错误信息

### 3. 测试API连接
```bash
python3 debug.py test
```

### 4. 检查配置
```bash
python3 debug.py debug
```

## 常见问题

### 模块导入错误
- 确保使用独立版本 `main_standalone.py`
- 或者修复Python路径问题

### 参数传递问题
- 使用修复版本 `main_fixed.py`
- 检查Alfred Script Filter配置

### API调用失败
- 检查网络连接
- 验证API密钥配置
- 查看API调用限制

## 发布流程

1. 更新版本号
2. 运行测试
3. 构建workflow
4. 测试安装包
5. 创建发布说明
6. 发布到GitHub

## 贡献指南

1. Fork项目
2. 创建功能分支
3. 提交更改
4. 创建Pull Request
5. 等待代码审查