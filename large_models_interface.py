#!/usr/bin/env python3
"""大模型接口集成 - 支持多种大模型提供商."""

import asyncio
import os
from typing import Dict, List, Optional, Any
from abc import ABC, abstractmethod
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LargeModelInterface(ABC):
    """大模型接口抽象基类."""
    
    @abstractmethod
    async def generate_text(self, prompt: str, max_tokens: int = 1024, temperature: float = 0.7) -> str:
        """生成文本."""
        pass
    
    @abstractmethod
    async def embed_text(self, text: str) -> List[float]:
        """生成文本嵌入."""
        pass


class OpenAILargeModel(LargeModelInterface):
    """OpenAI大模型接口."""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            logger.warning("⚠️ 未设置OpenAI API密钥，将使用模拟模式")
        self.model = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
        
        try:
            import openai
            self.openai = openai
            self.openai.api_key = self.api_key
        except ImportError:
            logger.error("❌ 未安装openai库，请运行: pip install openai")
            self.openai = None
    
    async def generate_text(self, prompt: str, max_tokens: int = 1024, temperature: float = 0.7) -> str:
        """使用OpenAI模型生成文本."""
        if not self.api_key or not self.openai:
            return self._simulate_response(prompt)
        
        try:
            response = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: self.openai.ChatCompletion.create(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=max_tokens,
                    temperature=temperature
                )
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"❌ OpenAI API调用失败: {e}")
            return self._simulate_response(prompt)
    
    async def embed_text(self, text: str) -> List[float]:
        """使用OpenAI生成文本嵌入."""
        if not self.api_key or not self.openai:
            # 返回随机嵌入作为模拟
            import random
            return [random.random() for _ in range(1536)]
        
        try:
            response = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: self.openai.Embedding.create(
                    input=text,
                    model="text-embedding-ada-002"
                )
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"❌ OpenAI Embedding API调用失败: {e}")
            import random
            return [random.random() for _ in range(1536)]
    
    def _simulate_response(self, prompt: str) -> str:
        """模拟响应."""
        return f"[模拟OpenAI响应] 对于提示: '{prompt[:50]}...'，这是模拟的AI生成内容。在实际部署中，这将由真实的OpenAI模型生成。"


class QwenLargeModel(LargeModelInterface):
    """通义千问大模型接口."""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "qwen-max"):
        self.api_key = api_key or os.getenv("QWEN_API_KEY")
        self.model = model
        if not self.api_key:
            logger.warning("⚠️ 未设置Qwen API密钥，将使用模拟模式")
        
        try:
            import dashscope
            self.dashscope = dashscope
        except ImportError:
            logger.error("❌ 未安装dashscope库，请运行: pip install dashscope")
            self.dashscope = None
    
    async def generate_text(self, prompt: str, max_tokens: int = 1024, temperature: float = 0.7) -> str:
        """使用Qwen模型生成文本."""
        if not self.api_key or not self.dashscope:
            return self._simulate_response(prompt)
        
        try:
            import dashscope
            dashscope.api_key = self.api_key
            
            response = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: dashscope.Generation.call(
                    model=self.model,
                    prompt=prompt,
                    max_tokens=max_tokens,
                    temperature=temperature
                )
            )
            
            if response.status_code == 200:
                return response.output.text
            else:
                logger.error(f"❌ Qwen API调用失败: {response.code} - {response.message}")
                return self._simulate_response(prompt)
        except Exception as e:
            logger.error(f"❌ Qwen API调用异常: {e}")
            return self._simulate_response(prompt)
    
    async def embed_text(self, text: str) -> List[float]:
        """使用Qwen生成文本嵌入."""
        # Qwen目前Embedding API可能不同，这里使用模拟
        import random
        return [random.random() for _ in range(1536)]
    
    def _simulate_response(self, prompt: str) -> str:
        """模拟响应."""
        return f"[模拟Qwen响应] 对于提示: '{prompt[:50]}...'，这是模拟的通义千问生成内容。在实际部署中，这将由真实的Qwen模型生成。"


class ClaudeLargeModel(LargeModelInterface):
    """Anthropic Claude大模型接口."""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("CLAUDE_API_KEY")
        if not self.api_key:
            logger.warning("⚠️ 未设置Claude API密钥，将使用模拟模式")
        self.model = os.getenv("CLAUDE_MODEL", "claude-3-opus-20240229")
        
        try:
            import anthropic
            self.anthropic = anthropic
        except ImportError:
            logger.error("❌ 未安装anthropic库，请运行: pip install anthropic")
            self.anthropic = None
    
    async def generate_text(self, prompt: str, max_tokens: int = 1024, temperature: float = 0.7) -> str:
        """使用Claude模型生成文本."""
        if not self.api_key or not self.anthropic:
            return self._simulate_response(prompt)
        
        try:
            client = self.anthropic.AsyncAnthropic(api_key=self.api_key)
            response = await client.completions.create(
                model=self.model,
                prompt=f"{self.anthropic.HUMAN_PROMPT} {prompt}{self.anthropic.AI_PROMPT}",
                max_tokens_to_sample=max_tokens,
                temperature=temperature
            )
            return response.completion
        except Exception as e:
            logger.error(f"❌ Claude API调用失败: {e}")
            return self._simulate_response(prompt)
    
    async def embed_text(self, text: str) -> List[float]:
        """Claude目前不支持Embedding，返回模拟值."""
        import random
        return [random.random() for _ in range(1536)]
    
    def _simulate_response(self, prompt: str) -> str:
        """模拟响应."""
        return f"[模拟Claude响应] 对于提示: '{prompt[:50]}...'，这是模拟的Claude生成内容。在实际部署中，这将由真实的Claude模型生成。"


class MultiModelCoordinator:
    """多模型协调器 - 管理多个大模型并根据需要选择."""
    
    def __init__(self):
        self.models: Dict[str, LargeModelInterface] = {}
        self._initialize_models()
    
    def _initialize_models(self):
        """初始化各种大模型接口."""
        # 根据环境变量决定加载哪些模型
        if os.getenv("USE_OPENAI", "").lower() in ["1", "true", "yes"]:
            self.models["openai"] = OpenAILargeModel()
        
        if os.getenv("USE_QWEN", "").lower() in ["1", "true", "yes"]:
            self.models["qwen"] = QwenLargeModel()
        
        if os.getenv("USE_CLAUDE", "").lower() in ["1", "true", "yes"]:
            self.models["claude"] = ClaudeLargeModel()
        
        # 如果没有任何模型被明确启用，至少加载一个模拟模型
        if not self.models:
            logger.info("ℹ️ 未配置任何大模型，将使用模拟模式")
            self.models["simulated"] = OpenAILargeModel()  # 使用模拟模式
    
    async def generate_with_best_model(self, prompt: str, max_tokens: int = 1024, temperature: float = 0.7) -> str:
        """使用最佳可用模型生成文本."""
        if not self.models:
            return f"[无可用模型] 对于提示: '{prompt[:50]}...'，没有配置任何大模型。"
        
        # 简单策略：使用第一个可用的模型
        # 在实际应用中，可以根据模型能力、成本、延迟等因素选择最佳模型
        first_model = next(iter(self.models.values()))
        return await first_model.generate_text(prompt, max_tokens, temperature)
    
    async def embed_with_best_model(self, text: str) -> List[float]:
        """使用最佳可用模型生成嵌入."""
        if not self.models:
            import random
            return [random.random() for _ in range(1536)]
        
        # 使用第一个支持嵌入的模型
        for model in self.models.values():
            try:
                return await model.embed_text(text)
            except:
                continue
        
        # 如果都不支持，返回随机嵌入
        import random
        return [random.random() for _ in range(1536)]
    
    def get_available_models(self) -> List[str]:
        """获取可用模型列表."""
        return list(self.models.keys())


# 全局实例
large_model_coordinator = MultiModelCoordinator()


# 为现有系统提供便捷的集成函数
async def generate_text_with_large_model(prompt: str, max_tokens: int = 1024, temperature: float = 0.7) -> str:
    """使用大模型生成文本的便捷函数."""
    return await large_model_coordinator.generate_with_best_model(prompt, max_tokens, temperature)


async def embed_text_with_large_model(text: str) -> List[float]:
    """使用大模型生成嵌入的便捷函数."""
    return await large_model_coordinator.embed_with_best_model(text)


async def get_available_models_info() -> Dict[str, Any]:
    """获取可用模型信息."""
    return {
        "available_models": large_model_coordinator.get_available_models(),
        "coordinator_status": "initialized",
        "total_models": len(large_model_coordinator.models)
    }


if __name__ == "__main__":
    # 测试大模型接口
    async def test_models():
        print("🧪 测试大模型接口...")
        
        # 测试文本生成
        response = await generate_text_with_large_model("你好，请简单介绍一下自己。", max_tokens=200)
        print(f"🤖 模型响应: {response[:100]}...")
        
        # 测试嵌入生成
        embedding = await embed_text_with_large_model("这是一个测试文本")
        print(f"📊 嵌入维度: {len(embedding)}")
        
        # 获取模型信息
        info = await get_available_models_info()
        print(f"📋 可用模型: {info}")
    
    # 运行测试
    asyncio.run(test_models())