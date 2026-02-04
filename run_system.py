#!/usr/bin/env python3
"""独立启动脚本 - 修复导入问题."""

import sys
import os
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 修复相对导入问题
os.chdir(project_root)

print("🚀 OpenClawd AGI v2.0 - 修复版启动器")
print("=" * 50)

try:
    # 现在尝试导入主模块
    import main
    print("✅ 主模块导入成功")
    
    # 运行主程序
    if hasattr(main, 'main'):
        main.main()
    else:
        # 如果没有main函数，尝试直接运行交互循环
        print("正在启动交互式系统...")
        from main import OpenClawdAGIV2
        agi_system = OpenClawdAGIV2()
        import asyncio
        asyncio.run(agi_system.run_interactive_session())
        
except ImportError as e:
    print(f"❌ 导入错误: {e}")
    print("\n正在尝试最小化启动...")
    
    # 尝试最小化版本
    try:
        from large_models_interface import get_available_models_info
        import asyncio
        
        async def minimal_demo():
            print("\n🧠 测试大模型接口...")
            info = await get_available_models_info()
            print(f"   可用模型: {info['available_models']}")
            
            from large_models_interface import generate_text_with_large_model
            response = await generate_text_with_large_model("你好，请简单介绍一下自己。", max_tokens=100)
            print(f"   模拟响应: {response[:100]}...")
        
        asyncio.run(minimal_demo())
        
        print("\n✅ 系统核心功能可用")
        print("💡 要使用完整功能，请确保所有依赖都已正确安装")
        
    except Exception as e2:
        print(f"最小化启动也失败: {e2}")
        print("\n系统需要安装依赖后才能完全运行")
        print("请运行: pip install -r requirements.txt")
        
except Exception as e:
    print(f"❌ 运行错误: {e}")
    import traceback
    traceback.print_exc()