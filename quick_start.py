#!/usr/bin/env python3
"""Quick Start Script for OpenClawd AGI v2.0 - Bypassing virtual environment issues."""

import sys
import os
import asyncio
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

print("🚀 OpenClawd AGI v2.0 Quick Start")
print("=" * 50)

# Check for required packages at system level
required_packages = [
    ('chromadb', 'ChromaDB'),
    ('aiofiles', 'Async file operations'),
    ('dotenv', 'Environment variables'),
]

missing_packages = []
for pkg, desc in required_packages:
    try:
        if pkg == 'dotenv':
            __import__('dotenv')
        else:
            __import__(pkg)
        print(f"✅ {desc} available")
    except ImportError:
        missing_packages.append((pkg, desc))

if missing_packages:
    print("\n⚠️  以下包不可用:")
    for pkg, desc in missing_packages:
        print(f"   - {desc} ({pkg})")
    print("\n   系统将以最小模式运行，部分功能受限")
else:
    print("✅ 所有必需包都可用")

print("\n📚 系统功能说明:")
print("   - 书籍处理: 'books <file_path>' - 处理PDF/TXT书籍")
print("   - 目录处理: 'dir <directory_path>' - 批量处理书籍")
print("   - 退出系统: 'quit' 或 'exit'")
print("   - 帮助信息: 'help' 或 '?'")

print("\n💡 提示:")
print("   - 即使某些包不可用，系统仍可在模拟模式下运行")
print("   - 大模型功能可在配置API密钥后使用")
print("   - 所有功能都在1+3+1架构下运行")

print(f"\n🎯 输入 'python main.py' 启动完整系统")
print(f"   或输入 'python main.py --demo' 运行演示模式")

# Try to run the main system if possible
if len(sys.argv) > 1 and sys.argv[1] == "--demo":
    print("\n🧪 运行快速演示...")
    
    # Try to import and run basic components
    try:
        from large_models_interface import get_available_models_info
        print("\n🧠 测试大模型接口...")
        info = asyncio.run(get_available_models_info())
        print(f"   可用模型: {info['available_models']}")
    except ImportError as e:
        print(f"\n⚠️  大模型接口不可用: {e}")
    
    try:
        from core.memory_hub import EnhancedMemoryHub
        print("🧠 测试记忆库...")
        memory_hub = EnhancedMemoryHub()
        print("   记忆库初始化成功")
    except Exception as e:
        print(f"   记忆库初始化失败: {e}")
    
    print("\n✅ 快速演示完成")
    print("   要启动完整系统，请运行: python main.py")

print("\n" + "=" * 50)