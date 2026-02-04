#!/usr/bin/env python3
"""测试大模型集成."""

import asyncio
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.'))

from large_models_interface import (
    generate_text_with_large_model,
    embed_text_with_large_model,
    get_available_models_info
)

async def test_large_models():
    """测试大模型功能."""
    print("🧪 测试大模型集成...")
    
    # 获取可用模型信息
    print("\n📋 获取可用模型信息...")
    info = await get_available_models_info()
    print(f"   可用模型: {info}")
    
    if not info['available_models']:
        print("\n⚠️  没有配置任何大模型，系统将使用模拟模式")
        print("   要使用真实大模型，请设置相应的API密钥:")
        print("   - OPENAI_API_KEY")
        print("   - QWEN_API_KEY") 
        print("   - CLAUDE_API_KEY")
        print("   并在 .env 文件中启用对应的 USE_* 变量")
    
    # 测试文本生成
    print("\n🤖 测试文本生成...")
    prompt = "请用一句话介绍什么是人工智能。"
    response = await generate_text_with_large_model(prompt, max_tokens=100)
    print(f"   输入: {prompt}")
    print(f"   输出: {response[:100]}...")
    
    # 测试嵌入生成
    print("\n📊 测试嵌入生成...")
    text = "人工智能是计算机科学的一个分支"
    embedding = await embed_text_with_large_model(text)
    print(f"   文本: {text}")
    print(f"   嵌入维度: {len(embedding)}")
    print(f"   前5个值: {embedding[:5]}")
    
    print("\n✅ 大模型集成测试完成")
    
    return True

if __name__ == "__main__":
    asyncio.run(test_large_models())