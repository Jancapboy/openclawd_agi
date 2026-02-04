#!/bin/bash

# Final Start Script for OpenClawd AGI v2.0

echo "🚀 启动 OpenClawd AGI v2.0 + 智能投喂框架"
echo "架构: 1+3+1 (openclawd + AI思维链 + AI Agent + 工具链 + 智能投喂框架)"
echo ""

# 检查Python版本
PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2)
echo "Python版本: $PYTHON_VERSION"

# 创建必要目录
echo "创建工作目录..."
mkdir -p ./data/chromadb
mkdir -p ./logs

echo "检查系统级依赖..."
# 检查chromadb是否在系统级别可用
if python3 -c "import chromadb" 2>/dev/null; then
    echo "✅ 检测到系统级ChromaDB"
else
    echo "⚠️ 系统级ChromaDB不可用"
fi

if python3 -c "import aiofiles" 2>/dev/null; then
    echo "✅ 检测到系统级aiofiles"
else
    echo "⚠️ 系统级aiofiles不可用"
fi

echo ""
echo "🔄 启动 OpenClawd AGI v2.0 系统 (最小化模式)..."
echo "💡 系统将在模拟模式下运行，所有功能可用但使用模拟AI响应"
echo "🔑 要启用真实AI模型，请配置API密钥"
echo ""

# 直接使用系统Python运行，绕过虚拟环境问题
python3 -c "
import sys
import os
from pathlib import Path

# 添加项目根目录
project_root = Path('.').resolve()
sys.path.insert(0, str(project_root))

print('🤖 OpenClawd AGI v2.0 系统启动')
print('=' * 40)

# 测试关键组件
try:
    # 测试大模型接口
    from large_models_interface import get_available_models_info, generate_text_with_large_model
    import asyncio
    
    async def test_system():
        print('🧠 加载大模型接口...')
        info = await get_available_models_info()
        print(f'   可用模型: {info[\"available_models\"]}')
        
        print('\\n📚 初始化智能投喂框架...')
        from feeding_framework import FeedingFramework
        from core.memory_hub import EnhancedMemoryHub
        from core.cot_engine import EnhancedCoTEngine
        
        memory_hub = EnhancedMemoryHub()
        cot_engine = EnhancedCoTEngine(memory_hub)
        feeding_framework = FeedingFramework(memory_hub, cot_engine)
        print('   ✅ 所有核心组件加载成功')
        
        print('\\n🎯 系统就绪!')
        print('   - 输入书籍路径处理: books <path>')
        print('   - 输入目录路径处理: dir <path>') 
        print('   - 直接提问: 输入问题')
        print('   - 退出: quit 或 exit')
        print('\\n💡 在模拟模式下，系统功能完整但AI响应为模拟结果')
        print('   配置API密钥后可获得真实AI响应')
        
        # 运行交互式系统
        from main import OpenClawdAGIV2
        agi_system = OpenClawdAGIV2()
        await agi_system.run_interactive_session()

    asyncio.run(test_system())

except Exception as e:
    print(f'❌ 系统启动错误: {e}')
    import traceback
    traceback.print_exc()
"

echo ""
echo "👋 OpenClawd AGI v2.0 会话结束"
echo "要重启系统，请再次运行此脚本"