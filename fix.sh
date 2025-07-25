#!/bin/bash
# Alfred Youdao Translator 快速修复脚本

set -e

echo "🔧 Alfred Youdao Translator 快速修复"
echo "=================================="

# 检查Python
PYTHON_PATH=$(which python3)
echo "✅ Python路径: $PYTHON_PATH"

# 检查Python版本
PYTHON_VERSION=$($PYTHON_PATH --version)
echo "✅ Python版本: $PYTHON_VERSION"

# 检查当前目录
CURRENT_DIR=$(pwd)
echo "✅ 当前目录: $CURRENT_DIR"

# 安装依赖
echo ""
echo "📦 安装Python依赖..."
if $PYTHON_PATH -m pip install requests; then
    echo "✅ requests模块安装成功"
else
    echo "⚠️  尝试使用--break-system-packages安装..."
    $PYTHON_PATH -m pip install --break-system-packages requests
fi

# 测试模块导入
echo ""
echo "🧪 测试模块导入..."
if $PYTHON_PATH -c "import requests; print('requests: OK')"; then
    echo "✅ requests模块导入成功"
else
    echo "❌ requests模块导入失败"
    exit 1
fi

# 测试基本功能
echo ""
echo "🧪 测试基本功能..."
if $PYTHON_PATH debug.py test > /dev/null 2>&1; then
    echo "✅ 基本功能测试通过"
else
    echo "❌ 基本功能测试失败"
    echo "详细信息："
    $PYTHON_PATH debug.py test
fi

# 测试翻译功能
echo ""
echo "🧪 测试翻译功能..."
if $PYTHON_PATH main_simple.py "hello" > /dev/null 2>&1; then
    echo "✅ 翻译功能测试通过"
else
    echo "❌ 翻译功能测试失败"
    echo "详细信息："
    $PYTHON_PATH main_simple.py "hello"
fi

# 显示Alfred配置建议
echo ""
echo "⚙️  Alfred配置建议："
echo "1. 打开Alfred Preferences > Workflows"
echo "2. 找到'Youdao Translator'workflow"
echo "3. 双击Script Filter组件"
echo "4. 确认Script内容为："
echo "   $PYTHON_PATH main_simple.py \"{query}\""

# 创建配置文件
echo ""
echo "📝 创建Alfred配置文件..."
cat > alfred_config.txt << EOF
Alfred Script Filter 配置:
Script: $PYTHON_PATH main_simple.py "{query}"
Keyword: yd
Title: 有道翻译
Subtitle: 输入文本进行中英文翻译

如果仍有问题，请查看 TROUBLESHOOTING.md 文件
EOF

echo "✅ 配置信息已保存到 alfred_config.txt"

echo ""
echo "🎉 修复完成！"
echo "现在可以在Alfred中输入 'yd hello' 测试翻译功能"