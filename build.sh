#!/bin/bash

# Alfred Youdao Translator Workflow 打包脚本

set -e

WORKFLOW_NAME="Youdao Translator"
VERSION=$(cat VERSION)
BUILD_DIR="build"
DIST_DIR="dist"

echo "🚀 开始打包 Alfred Youdao Translator Workflow..."

# 清理构建目录
echo "🧹 清理构建目录..."
rm -rf "$BUILD_DIR" "$DIST_DIR"
mkdir -p "$BUILD_DIR" "$DIST_DIR"

# 复制必要文件到构建目录
echo "📦 复制文件..."
cp -r src/ "$BUILD_DIR/"
cp main.py "$BUILD_DIR/"
cp main_simple.py "$BUILD_DIR/"
cp main_universal.py "$BUILD_DIR/"
cp main_compat.py "$BUILD_DIR/"
cp main_standalone.py "$BUILD_DIR/"
cp main_test.py "$BUILD_DIR/"
cp main_debug.py "$BUILD_DIR/"
cp main_fixed.py "$BUILD_DIR/"
cp main_alfred_config.py "$BUILD_DIR/"
cp main_enhanced.py "$BUILD_DIR/"
cp setup_config.py "$BUILD_DIR/"
cp debug.py "$BUILD_DIR/"
cp http_client.py "$BUILD_DIR/"
cp security_check.py "$BUILD_DIR/"
cp info.plist "$BUILD_DIR/"
cp requirements.txt "$BUILD_DIR/"
cp README.md "$BUILD_DIR/"
cp INSTALL.md "$BUILD_DIR/"
cp .gitignore "$BUILD_DIR/"
cp DEVELOPMENT.md "$BUILD_DIR/"
cp QUICK_FIX.md "$BUILD_DIR/"
cp SECURITY.md "$BUILD_DIR/"

# 复制配置模板
mkdir -p "$BUILD_DIR/config"
cp config/config.json.template "$BUILD_DIR/config/"

# 创建图标占位符
if [ ! -f icon.png ]; then
    echo "⚠️  警告: 未找到 icon.png，创建占位符..."
    # 这里应该有一个实际的图标文件
    touch "$BUILD_DIR/icon.png"
fi

# 检查 Python 依赖
echo "🔍 检查 Python 依赖..."
if ! python3 -c "import requests" 2>/dev/null; then
    echo "⚠️  警告: requests 模块未安装，用户需要手动安装"
fi

# 运行测试
echo "🧪 运行测试..."
if python3 test_workflow.py > /dev/null 2>&1; then
    echo "✅ 基本功能测试通过"
else
    echo "⚠️  警告: 测试未完全通过，可能需要配置 API 密钥"
fi

# 运行安全检查
echo "🔒 运行安全检查..."
if python3 security_check.py | grep -q "✅ 安全检查通过"; then
    echo "✅ 安全检查通过"
else
    echo "❌ 安全检查失败，请检查代码中是否包含硬编码的API密钥"
    exit 1
fi

# 创建 workflow 包
echo "📦 创建 workflow 包..."
cd "$BUILD_DIR"
zip -r "../$DIST_DIR/Youdao-Translator-v$VERSION.alfredworkflow" . -x "*.pyc" "*__pycache__*" "*.DS_Store"
cd ..

# 创建源码包
echo "📦 创建源码包..."
zip -r "$DIST_DIR/Youdao-Translator-v$VERSION-source.zip" . \
    -x "$BUILD_DIR/*" "$DIST_DIR/*" "*.pyc" "*__pycache__*" "*.DS_Store" ".git/*"

# 生成校验和
echo "🔐 生成校验和..."
cd "$DIST_DIR"
shasum -a 256 *.alfredworkflow *.zip > checksums.txt
cd ..

# 显示构建结果
echo ""
echo "✅ 构建完成！"
echo ""
echo "📁 构建产物："
ls -la "$DIST_DIR/"
echo ""
echo "📋 安装说明："
echo "1. 双击 .alfredworkflow 文件安装"
echo "2. 配置API密钥: python3 setup_config.py"
echo "3. 安装 Python 依赖: pip3 install requests"
echo "4. 开始使用: 在Alfred中输入 'yd hello' 测试翻译"
echo ""
echo "🔗 更多信息请查看 README.md 和 INSTALL.md"
