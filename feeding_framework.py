#!/usr/bin/env python3
"""智能投喂框架 - 用于处理PDF和TXT格式书籍并构建知识体系，集成大模型."""

import asyncio
import os
import re
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from pathlib import Path
import aiofiles
from dataclasses import dataclass
import uuid

# 导入现有的AGI 2.0组件
import sys
import logging
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.'))

from core.adaptive_memory_hub import AdaptiveMemoryHub
from core.cot_engine import EnhancedCoTEngine

# 导入大模型接口
from large_models_interface import generate_text_with_large_model


@dataclass
class BookInfo:
    """书籍信息数据类."""
    title: str
    author: str
    file_path: str
    file_type: str  # 'pdf' or 'txt'
    page_count: Optional[int] = None
    word_count: Optional[int] = None
    upload_date: datetime = None


@dataclass
class KnowledgeChunk:
    """知识块数据类."""
    id: str
    content: str
    book_title: str
    book_author: str
    source_page: Optional[int] = None
    chunk_index: int = 0
    concepts: List[str] = None
    themes: List[str] = None
    relations: List[str] = None
    embedding: Optional[List[float]] = None


class FeedingFramework:
    """智能投喂框架 - 处理PDF和TXT书籍并构建知识体系，集成大模型."""
    
    def __init__(self, memory_hub: AdaptiveMemoryHub, cot_engine: EnhancedCoTEngine):
        self.memory_hub = memory_hub
        self.cot_engine = cot_engine
        self.supported_formats = ['.pdf', '.txt']
        
        print("🌱 智能投喂框架初始化完成 (集成大模型)")
        print("📚 支持格式: PDF, TXT")
        print("🧠 集成记忆库、思维链引擎和大模型")
    
    async def process_book(self, file_path: str) -> bool:
        """处理单本书籍."""
        file_path = Path(file_path)
        
        if not file_path.exists():
            print(f"❌ 文件不存在: {file_path}")
            return False
        
        file_ext = file_path.suffix.lower()
        if file_ext not in self.supported_formats:
            print(f"❌ 不支持的文件格式: {file_ext}")
            return False
        
        print(f"📖 开始处理书籍: {file_path.name}")
        
        try:
            # 提取书籍信息
            book_info = await self._extract_book_info(file_path)
            
            # 提取文本内容
            text_content = await self._extract_text_content(file_path, file_ext)
            
            # 分割文本为知识块
            chunks = await self._split_into_chunks(text_content, book_info)
            
            # 处理每个知识块
            for i, chunk in enumerate(chunks):
                print(f"  🔄 处理知识块 {i+1}/{len(chunks)}")
                await self._process_chunk_with_large_model(chunk)
            
            print(f"✅ 书籍处理完成: {book_info.title}")
            return True
            
        except Exception as e:
            print(f"❌ 处理书籍时出错: {str(e)}")
            return False
    
    async def _extract_book_info(self, file_path: Path) -> BookInfo:
        """提取书籍信息."""
        file_ext = file_path.suffix.lower()
        
        # 默认信息
        title = file_path.stem
        author = "Unknown"
        page_count = None
        
        try:
            if file_ext == '.pdf':
                # 尝试导入PDF处理库
                try:
                    import PyPDF2
                    with open(file_path, 'rb') as file:
                        pdf_reader = PyPDF2.PdfReader(file)
                        page_count = len(pdf_reader.pages)
                        
                        # 尝试获取标题和作者
                        metadata = pdf_reader.metadata
                        if metadata:
                            if metadata.title:
                                title = str(metadata.title)
                            if metadata.author:
                                author = str(metadata.author)
                except ImportError:
                    print("⚠️ PyPDF2未安装，跳过PDF元数据提取")
            elif file_ext == '.txt':
                # TXT文件没有元数据，使用文件名作为标题
                title = file_path.stem
        except Exception as e:
            print(f"⚠️ 获取书籍元数据时出错: {e}")
        
        return BookInfo(
            title=title,
            author=author,
            file_path=str(file_path),
            file_type=file_ext[1:],  # 移除点号
            page_count=page_count,
            upload_date=datetime.now()
        )
    
    async def _extract_text_content(self, file_path: Path, file_ext: str) -> str:
        """提取文件文本内容."""
        if file_ext == '.pdf':
            return await self._extract_pdf_text(file_path)
        elif file_ext == '.txt':
            return await self._extract_txt_text(file_path)
        else:
            raise ValueError(f"不支持的文件格式: {file_ext}")
    
    async def _extract_pdf_text(self, file_path: Path) -> str:
        """提取PDF文本."""
        try:
            # 尝试导入PDF处理库
            try:
                import PyPDF2
                text = ""
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    
                    for page_num in range(len(pdf_reader.pages)):
                        page = pdf_reader.pages[page_num]
                        text += page.extract_text() + "\n"
                return text
            except ImportError:
                print("⚠️ PyPDF2未安装，尝试使用pdfplumber...")
                try:
                    import pdfplumber
                    text = ""
                    with pdfplumber.open(file_path) as pdf:
                        for page in pdf.pages:
                            page_text = page.extract_text()
                            if page_text:
                                text += page_text + "\n"
                    return text
                except ImportError:
                    print("⚠️ pdfplumber也未安装，尝试使用pymupdf...")
                    try:
                        import fitz  # PyMuPDF
                        doc = fitz.open(file_path)
                        text = ""
                        for page_num in range(doc.page_count):
                            page = doc.load_page(page_num)
                            text += page.get_text() + "\n"
                        doc.close()
                        return text
                    except ImportError:
                        raise ImportError("需要安装 PyPDF2, pdfplumber 或 PyMuPDF 中的一个来处理PDF文件")
        except Exception as e:
            print(f"❌ 提取PDF文本失败: {e}")
            raise
    
    async def _extract_txt_text(self, file_path: Path) -> str:
        """提取TXT文本."""
        try:
            async with aiofiles.open(file_path, 'r', encoding='utf-8') as file:
                content = await file.read()
                return content
        except UnicodeDecodeError:
            # 尝试其他编码
            try:
                async with aiofiles.open(file_path, 'r', encoding='gbk') as file:
                    content = await file.read()
                    return content
            except:
                async with aiofiles.open(file_path, 'r', encoding='latin-1') as file:
                    content = await file.read()
                    return content
        except Exception as e:
            print(f"❌ 提取TXT文本失败: {e}")
            raise
    
    async def _split_into_chunks(self, text: str, book_info: BookInfo) -> List[KnowledgeChunk]:
        """将文本分割为知识块."""
        # 移除多余的空白字符
        text = re.sub(r'\s+', ' ', text)
        
        # 定义分割规则
        max_chunk_size = 1000  # 每个知识块最大字符数
        overlap = 100  # 重叠字符数
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + max_chunk_size
            
            # 如果接近末尾，则取剩余全部
            if end >= len(text):
                end = len(text)
            else:
                # 找到合适的分割点（句子边界）
                while end > start + max_chunk_size - overlap and end < len(text) and text[end] not in '.!?。！？\n':
                    end += 1
                if end >= len(text):
                    end = len(text)
                else:
                    end += 1  # 包含标点符号
            
            chunk_text = text[start:end].strip()
            
            if len(chunk_text) > 50:  # 忽略过短的块
                chunk = KnowledgeChunk(
                    id=f"chunk_{book_info.title}_{len(chunks)}_{uuid.uuid4().hex[:8]}",
                    content=chunk_text,
                    book_title=book_info.title,
                    book_author=book_info.author,
                    chunk_index=len(chunks)
                )
                
                chunks.append(chunk)
            
            start = end - overlap if end < len(text) else end
        
        print(f"   分割为 {len(chunks)} 个知识块")
        return chunks
    
    async def _process_chunk_with_large_model(self, chunk: KnowledgeChunk):
        """使用大模型处理单个知识块 - 提取概念、主题、关系."""
        # 使用大模型分析知识块
        analysis_prompt = f"""
        请仔细分析以下文本段落，并精确提取：
        1. 主要概念（3-7个最重要的关键词或术语）
        2. 核心主题（1-3个主要讨论的主题）
        3. 重要关系（2-4个概念之间的关键关系或连接）
        
        文本段落：
        {chunk.content[:2000]}  # 限制长度避免过大
        
        请严格按照以下JSON格式输出：
        {{
          "concepts": ["概念1", "概念2", "概念3"],
          "themes": ["主题1", "主题2"],
          "relations": ["关系1", "关系2"]
        }}
        
        注意：只输出JSON，不要其他文字。
        """
        
        try:
            # 使用大模型进行分析
            analysis_result = await generate_text_with_large_model(
                analysis_prompt,
                max_tokens=1024,
                temperature=0.3
            )
            
            # 解析大模型的输出
            parsed_data = self._parse_large_model_output(analysis_result)
            
            # 更新知识块
            chunk.concepts = parsed_data.get('concepts', [])
            chunk.themes = parsed_data.get('themes', [])
            chunk.relations = parsed_data.get('relations', [])
            
            # 存储到记忆库
            await self._store_chunk_in_memory(chunk)
            
            print(f"    - 提取概念: {len(chunk.concepts)}, 主题: {len(chunk.themes)}, 关系: {len(chunk.relations)}")
            
        except Exception as e:
            print(f"⚠️ 大模型处理知识块时出错: {e}")
            # 出错时使用基础处理方法
            await self._process_chunk_basic(chunk)
    
    def _parse_large_model_output(self, output: str) -> Dict[str, List[str]]:
        """解析大模型的输出."""
        import json
        import re
        
        # 尝试直接解析JSON
        try:
            # 查找JSON部分
            json_match = re.search(r'\{.*\}', output, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                data = json.loads(json_str)
                
                # 确保字段存在且为列表
                return {
                    'concepts': data.get('concepts', []),
                    'themes': data.get('themes', []),
                    'relations': data.get('relations', [])
                }
        except:
            pass
        
        # 如果JSON解析失败，尝试其他解析方法
        concepts = re.findall(r'"([^"]*)"', output) or []
        themes = []
        relations = []
        
        return {
            'concepts': concepts[:7],  # 限制数量
            'themes': themes,
            'relations': relations
        }
    
    async def _process_chunk_basic(self, chunk: KnowledgeChunk):
        """基础处理方法（当大模型不可用时的备用方法）."""
        # 使用思维链引擎分析知识块
        analysis_problem = f"""
        请分析以下文本段落并提取：
        1. 主要概念（3-5个关键词）
        2. 主要主题（1-2个核心主题）
        3. 概念间的关系（2-3个重要关系）
        
        文本段落：
        {chunk.content[:800]}  # 限制长度
        """
        
        try:
            # 构建思维链进行分析
            cot_result = await self.cot_engine.build_chain_of_thought(
                problem=analysis_problem,
                max_steps=3,
                reasoning_style="analytical"
            )
            
            # 从思维链结果中提取信息
            analysis_text = cot_result.final_answer if cot_result.final_answer else ""
            
            # 简单解析分析结果
            concepts = self._extract_entities(analysis_text, ["概念", "concept", "key term"])
            themes = self._extract_entities(analysis_text, ["主题", "theme", "subject", "topic"])
            relations = self._extract_entities(analysis_text, ["关系", "relation", "connection"])
            
            # 更新知识块
            chunk.concepts = concepts if concepts else []
            chunk.themes = themes if themes else []
            chunk.relations = relations if relations else []
            
        except Exception as e:
            print(f"⚠️ 基础处理知识块时出错: {e}")
        
        # 存储到记忆库
        await self._store_chunk_in_memory(chunk)
    
    def _extract_entities(self, text: str, keywords: List[str]) -> List[str]:
        """从文本中提取实体（简化版本）- 使用正则表达式和关键词匹配."""
        entities = []
        
        # 尝试查找特定模式
        for keyword in keywords:
            # 查找关键词后面的冒号或等号分隔的内容
            pattern = rf"{keyword}[：:\s=]+([^\n.!?。！？;；]+)"
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                # 提取可能的关键词（连续的单词或中文词汇）
                words = re.findall(r'[\w\u4e00-\u9fff]+', match)
                entities.extend(words[:5])  # 取前5个词
        
        # 也可以尝试通用的名词提取（简化的启发式方法）
        # 查找可能的术语或名词（连续的大写字母开头的词或中文词汇）
        general_entities = re.findall(r'\b[A-Z][a-z]+\b|[\u4e00-\u9fff]{2,}', text)
        entities.extend(general_entities)
        
        # 去重并返回
        unique_entities = list(set(entities))
        return unique_entities[:5]  # 最多返回5个
    
    async def _store_chunk_in_memory(self, chunk: KnowledgeChunk):
        """将知识块存储到记忆库."""
        # 构建记忆内容
        memory_content = f"""
        书籍: {chunk.book_title} 作者: {chunk.book_author}
        知识块 #{chunk.chunk_index + 1}:
        {chunk.content}
        
        提取的概念: {', '.join(chunk.concepts or [])}
        主题: {', '.join(chunk.themes or [])}
        关系: {', '.join(chunk.relations or [])}
        """
        
        await self.memory_hub.store_memory(
            memory_type='semantic',
            content=memory_content,
            metadata={
                'book_title': chunk.book_title,
                'book_author': chunk.book_author,
                'chunk_index': chunk.chunk_index,
                'concepts': chunk.concepts,
                'themes': chunk.themes,
                'relations': chunk.relations,
                'source_file': chunk.file_path,
                'chunk_id': chunk.id,
                'processed_by': 'feeding_framework_with_large_model'
            }
        )
    
    async def process_directory(self, directory_path: str) -> Dict[str, Any]:
        """处理目录中的所有书籍文件."""
        directory = Path(directory_path)
        if not directory.exists():
            print(f"❌ 目录不存在: {directory_path}")
            return {"success": False, "message": "目录不存在"}
        
        files = []
        for ext in self.supported_formats:
            files.extend(list(directory.glob(f"*{ext}")))
            files.extend(list(directory.glob(f"*{ext.upper()}")))
        
        if not files:
            print(f"❌ 目录中没有找到支持的文件: {directory_path}")
            return {"success": False, "message": "目录中没有找到支持的文件"}
        
        print(f"📚 找到 {len(files)} 个待处理文件")
        
        results = {
            "processed": 0,
            "successful": 0,
            "failed": 0,
            "details": []
        }
        
        for file_path in files:
            print(f"📖 处理文件: {file_path.name}")
            success = await self.process_book(str(file_path))
            
            results["processed"] += 1
            if success:
                results["successful"] += 1
            else:
                results["failed"] += 1
            
            results["details"].append({
                "file": str(file_path),
                "success": success
            })
        
        print(f"✅ 目录处理完成: {results['successful']} 成功, {results['failed']} 失败")
        return {"success": True, "results": results}


# 示例使用函数
async def demo_feeding_framework():
    """演示智能投喂框架."""
    print("🧪 开始演示智能投喂框架（集成大模型）")
    
    # 创建内存库和思维链引擎实例
    memory_hub = EnhancedMemoryHub()
    cot_engine = EnhancedCoTEngine(memory_hub)
    
    # 初始化投喂框架
    feeding_framework = FeedingFramework(memory_hub, cot_engine)
    
    print("🌱 智能投喂框架已准备好处理书籍")
    print("📚 可以处理PDF和TXT格式的书籍")
    print("🧠 会使用大模型自动提取概念、主题和关系")
    print("🧠 并结合思维链引擎进行深度分析")
    print("💾 将结构化知识存储到增强记忆库中")
    
    return feeding_framework


if __name__ == "__main__":
    # 运行演示
    framework = asyncio.run(demo_feeding_framework())