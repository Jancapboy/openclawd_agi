#!/usr/bin/env python3
"""完整系统演示 - 展示1+3+1+大模型架构."""

import asyncio
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.'))

# 导入所有组件
from core.memory_hub import EnhancedMemoryHub
from core.cot_engine import EnhancedCoTEngine
from core.agent_framework import EnhancedAgentFramework
from core.toolchain_manager import ToolChainManager, register_builtin_tools
from feeding_framework import FeedingFramework
from large_models_interface import get_available_models_info


async def demo_complete_system():
    """演示完整系统."""
    print("🚀 OpenClawd AGI v2.0 + 大模型集成 演示")
    print("=" * 60)
    
    print("\n🧠 1. 初始化记忆库 (openclawd)")
    memory_hub = EnhancedMemoryHub()
    print("   ✅ 记忆库初始化完成 (集成ChromaDB + 大模型嵌入)")
    
    print("\n🧩 2. 初始化思维链引擎 (AI思维链)")
    cot_engine = EnhancedCoTEngine(memory_hub)
    print("   ✅ 思维链引擎初始化完成 (集成大模型推理)")
    
    print("\n🤖 3. 初始化AI代理框架 (AI Agent)")
    agent_framework = EnhancedAgentFramework(memory_hub, cot_engine)
    print("   ✅ AI代理框架初始化完成")
    
    print("\n🔧 4. 初始化工具链管理器 (工具链)")
    toolchain_manager = ToolChainManager()
    register_builtin_tools(toolchain_manager)
    print("   ✅ 工具链管理器初始化完成 (浏览器, OCR, 执行, 文件系统)")
    
    print("\n📚 5. 初始化智能投喂框架 (智能投喂框架)")
    feeding_framework = FeedingFramework(memory_hub, cot_engine)
    print("   ✅ 智能投喂框架初始化完成 (集成大模型分析)")
    
    print("\n☁️  6. 初始化大模型接口")
    models_info = await get_available_models_info()
    print(f"   ✅ 大模型接口初始化完成")
    print(f"   📋 可用模型: {models_info['available_models']}")
    
    print("\n" + "=" * 60)
    print("🏗️  完整1+3+1+大模型架构已就绪:")
    print("   - 1: openclawd (记忆库) ✅")
    print("   - 3: AI思维链 + AI Agent + 工具链 ✅")
    print("   - +1: 智能投喂框架 ✅")
    print("   - +大模型: 多提供商集成 ✅")
    print("=" * 60)
    
    print("\n🎯 系统能力演示:")
    
    # 演示记忆存储
    print("\n   💾 测试记忆存储...")
    mem_id = await memory_hub.store_memory(
        memory_type='declarative',
        content='这是OpenClawd AGI v2.0系统的演示记忆',
        metadata={'demo': True, 'system': 'agi_v2.0'}
    )
    print(f"   ✅ 记忆存储ID: {mem_id}")
    
    # 演示思维链推理
    print("\n   🧠 测试思维链推理...")
    problem = "什么是人工智能？请简要解释。"
    cot_result = await cot_engine.build_chain_of_thought(
        problem=problem,
        max_steps=3,
        reasoning_style="analytical"
    )
    print(f"   ✅ 思维链完成，节点数: {len(cot_result.nodes)}")
    print(f"   📝 最终答案: {cot_result.final_answer[:100]}...")
    
    # 演示工具链执行
    print("\n   🔧 测试工具链执行...")
    toolchain = toolchain_manager.create_toolchain(
        name="demo_toolchain",
        description="演示工具链"
    )
    toolchain.add_step("exec", {"command": "echo 'Hello from AGI system!'"})
    results = await toolchain_manager.execute_toolchain("demo_toolchain")
    print(f"   ✅ 工具链执行完成，结果数: {len(results)}")
    
    # 演示书籍处理 (使用示例文件)
    print("\n   📚 测试书籍处理...")
    sample_book = "./sample_books/ideal_state.txt"
    if os.path.exists(sample_book):
        success = await feeding_framework.process_book(sample_book)
        print(f"   ✅ 书籍处理: {'成功' if success else '失败'}")
    else:
        print(f"   ℹ️  示例书籍不存在，创建一个...")
        os.makedirs("./sample_books", exist_ok=True)
        with open(sample_book, "w", encoding="utf-8") as f:
            f.write("《理想国》是古希腊哲学家柏拉图的著名作品。\n它探讨了正义、理想国家和哲学王等概念。")
        success = await feeding_framework.process_book(sample_book)
        print(f"   ✅ 书籍处理: {'成功' if success else '失败'}")
    
    print("\n🎉 系统演示完成!")
    print("\n💡 现在您可以:")
    print("   - 运行 'python main.py' 启动交互式系统")
    print("   - 使用 'books <file>' 处理PDF/TXT书籍")
    print("   - 使用 'dir <directory>' 批量处理书籍")
    print("   - 直接提问，系统将使用完整架构回答")
    print("   - 配置大模型API密钥以获得更强大的能力")


if __name__ == "__main__":
    asyncio.run(demo_complete_system())