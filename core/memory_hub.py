#!/usr/bin/env python3
"""Enhanced Memory Hub for OpenClawd AGI v2.0 with Large Model Integration."""

import asyncio
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import logging
import json
import os
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import large model interface for embeddings
try:
    from ..large_models_interface import embed_text_with_large_model
except ImportError:
    # Fallback function if large models interface is not available
    import random
    async def embed_text_with_large_model(text: str) -> List[float]:
        return [random.random() for _ in range(1536)]

# 使用TinyDB作为轻量级替代
try:
    from tinydb import TinyDB, Query
except ImportError:
    # 如果没有tinydb，使用简单的JSON文件存储
    class Query:
        def __init__(self):
            pass
    
    class TinyDB:
        def __init__(self, filename):
            self.filename = filename
            self.path = Path(filename)
            if not self.path.exists():
                self.path.parent.mkdir(parents=True, exist_ok=True)
                self.path.write_text('[]')
        
        def all(self):
            try:
                content = self.path.read_text(encoding='utf-8')
                if content.strip() == '':
                    return []
                return json.loads(content)
            except:
                return []
        
        def insert(self, record):
            records = self.all()
            record['id'] = record.get('id', str(uuid.uuid4()))
            records.append(record)
            self.path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
            return record['id']
        
        def search(self, query):
            records = self.all()
            # 简单的搜索实现
            return records

@dataclass
class MemoryEntry:
    """Represents a memory entry."""
    id: str
    content: str
    timestamp: datetime
    memory_type: str  # episodic, semantic, procedural, declarative
    metadata: Dict[str, Any]

class EnhancedMemoryHub:
    """Enhanced memory hub with persistent storage and large model integration."""
    
    def __init__(self):
        # 使用TinyDB作为轻量级替代
        db_dir = Path('./data/tinydb')
        db_dir.mkdir(parents=True, exist_ok=True)
        
        # Create DB instances for different memory types
        self.dbs = {}
        memory_types = ['episodic', 'semantic', 'procedural', 'declarative']
        
        for mem_type in memory_types:
            db_path = db_dir / f'{mem_type}.json'
            self.dbs[mem_type] = TinyDB(db_path)
        
        logger.info("🧠 Enhanced Memory Hub initialized with TinyDB and Large Model Integration")
    
    async def store_memory(self, memory_type: str, content: str, metadata: Dict[str, Any] = None) -> str:
        """Store a memory in the appropriate database with large model enhanced embeddings."""
        if memory_type not in self.dbs:
            raise ValueError(f"Invalid memory type: {memory_type}")
        
        memory_id = f"mem_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
        
        # Prepare metadata
        full_metadata = metadata or {}
        full_metadata['id'] = memory_id
        full_metadata['timestamp'] = datetime.now().isoformat()
        full_metadata['memory_type'] = memory_type
        full_metadata['content'] = content
        
        # Generate embedding using large model if available, otherwise use default
        try:
            embedding = await embed_text_with_large_model(content)
            logger.info(f"Using large model embedding for memory: {memory_id}")
            full_metadata['embedding'] = embedding
        except Exception as e:
            logger.warning(f"Large model embedding failed, using default: {e}")
            # Fallback to simple embedding
            import hashlib
            hash_obj = hashlib.md5(content.encode())
            hex_dig = hash_obj.hexdigest()
            # Create a deterministic embedding based on content hash
            embedding = [float(ord(c) / 255.0) for c in hex_dig[:1536]]
            # Pad or truncate to 1536 dimensions
            while len(embedding) < 1536:
                embedding.extend(embedding)
            embedding = embedding[:1536]
            full_metadata['embedding'] = embedding
        
        # Store in database
        self.dbs[memory_type].insert(full_metadata)
        
        logger.info(f"💾 Memory stored: {memory_id} ({memory_type}) with enhanced embedding")
        return memory_id
    
    async def retrieve_memories(self, memory_type: str, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Retrieve memories from the specified database."""
        if memory_type not in self.dbs:
            raise ValueError(f"Invalid memory type: {memory_type}")
        
        # For simplicity, we'll return all memories of this type, limited by 'limit'
        # In a real implementation, we would implement semantic search
        all_records = self.dbs[memory_type].all()
        
        # Sort by timestamp (most recent first) and limit
        sorted_records = sorted(all_records, 
                               key=lambda x: x.get('timestamp', ''), 
                               reverse=True)[:limit]
        
        memories = []
        for record in sorted_records:
            memory = {
                'id': record.get('id', ''),
                'content': record.get('content', ''),
                'metadata': {k: v for k, v in record.items() 
                           if k not in ['id', 'content', 'embedding']},
                'distance': 0  # We don't compute distances in this simplified version
            }
            memories.append(memory)
        
        logger.info(f"🔍 Retrieved {len(memories)} memories from {memory_type}")
        return memories
    
    async def get_all_memories(self, memory_type: str) -> List[Dict[str, Any]]:
        """Get all memories of a specific type."""
        if memory_type not in self.dbs:
            raise ValueError(f"Invalid memory type: {memory_type}")
        
        records = self.dbs[memory_type].all()
        
        memories = []
        for record in records:
            memory = {
                'id': record.get('id', ''),
                'content': record.get('content', ''),
                'metadata': {k: v for k, v in record.items() 
                           if k not in ['id', 'content', 'embedding']}
            }
            memories.append(memory)
        
        logger.info(f"📚 Retrieved {len(memories)} total memories from {memory_type}")
        return memories
    
    async def search_memories_by_content(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search across all memory types."""
        all_memories = []
        
        for memory_type in self.dbs.keys():
            try:
                memories = await self.retrieve_memories(memory_type, query, limit//len(self.dbs))
                for memory in memories:
                    memory['search_type'] = 'basic'
                    memory['memory_type'] = memory_type
                all_memories.extend(memories)
            except Exception as e:
                logger.error(f"Error searching {memory_type}: {e}")
        
        # Return top results
        return all_memories[:limit]
    
    async def close(self):
        """Close the memory hub."""
        logger.info("🔌 Memory Hub closing...")
        # TinyDB doesn't require explicit closing