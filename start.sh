#!/bin/bash

# OpenClawd AGI v2.0 + 智能投喂框架 启动脚本

echo "🚀 启动 OpenClawd AGI v2.0 + 智能投喂框架"
echo "架构: 1+3+1 (openclawd + AI思维链 + AI Agent + 工具链 + 智能投喂框架)"
echo ""

# 检查Python版本
PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2)
echo "Python版本: $PYTHON_VERSION"

# 检查并尝试安装依赖
echo "检查依赖包..."

# 激活虚拟环境
source venv/bin/activate || {
    echo "❌ 无法激活虚拟环境"
    exit 1
}

# 尝试安装主要依赖，如果失败则记录但不停止
echo "正在安装chromadb..."
pip install --upgrade pip >/dev/null 2>&1
if pip install chromadb python-dotenv aiofiles requests beautifulsoup4 lxml pillow --quiet; then
    echo "✅ 主要依赖安装成功"
else
    echo "⚠️ 依赖安装出现问题，检查系统级包..."
fi

# 检查是否已有chromadb
if python -c "import chromadb" 2>/dev/null; then
    echo "✅ ChromaDB可用"
else
    echo "⚠️ ChromaDB不可用，检查系统级安装..."
    # 尝试使用系统级python安装
    if python3 -c "import chromadb" 2>/dev/null; then
        echo "ℹ️ 检测到系统级ChromaDB，创建软链接..."
        # 为虚拟环境添加系统包路径
        SITE_PACKAGES=$(python -c "import site; print(site.getsitepackages()[0])" 2>/dev/null)
        if [ $? -eq 0 ]; then
            mkdir -p venv/lib/python3.10/site-packages
            # 检查系统级包位置
            SYSTEM_CHROMA=$(python3 -c "import chromadb; import chromadb.__version__; print(chromadb.__file__.replace('/__init__.py', ''))" 2>/dev/null)
            if [ ! -z "$SYSTEM_CHROMA" ] && [ -d "$SYSTEM_CHROMA" ]; then
                ln -sf $SYSTEM_CHROMA venv/lib/python3.10/site-packages/chromadb 2>/dev/null || true
            fi
        fi
    fi
fi

# 尝试安装PDF处理库
echo "检查PDF处理库..."
pip install PyPDF2 pdfplumber PyMuPDF --quiet || echo "⚠️ PDF库安装失败，将使用基础模式"

# 尝试安装大模型相关库
echo "检查大模型库..."
pip install openai dashscope anthropic --quiet || echo "⚠️ 大模型库安装失败，将使用模拟模式"

# 创建必要的目录
echo "创建工作目录..."
mkdir -p ./data/chromadb
mkdir -p ./logs

# 启动AGI系统
echo "启动 OpenClawd AGI v2.0 系统..."
python3 main.py "$@"

echo "👋 OpenClawd AGI v2.0 + 智能投喂框架 会话结束."