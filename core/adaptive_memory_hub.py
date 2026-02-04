#!/usr/bin/env python3
"""Adaptive Memory Hub - Uses ChromaDB if available, TinyDB as fallback."""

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

# Try to import ChromaDB, fallback to TinyDB if unavailable
try:
    import chromadb
    from chromadb.config import Settings
    CHROMADB_AVAILABLE = True
    logger.info("✅ ChromaDB available")
except ImportError:
    CHROMADB_AVAILABLE = False
    logger.info("⚠️ ChromaDB not available, will use TinyDB fallback")
    
    # Implement TinyDB fallback
    try:
        from tinydb import TinyDB, Query
    except ImportError:
        # Pure JSON fallback if neither is available
        class Query:
            def __init__(self):
                pass
        
        class TinyDB:
            def __init__(self, filename):
                self.filename = Path(filename)
                self.filename.parent.mkdir(parents=True, exist_ok=True)
                if not self.filename.exists():
                    self.filename.write_text('[]', encoding='utf-8')
        
            def all(self):
                try:
                    content = self.filename.read_text(encoding='utf-8')
                    if not content.strip():
                        return []
                    return json.loads(content)
                except:
                    return []
        
            def insert(self, record):
                records = self.all()
                record['id'] = record.get('id', str(uuid.uuid4()))
                records.append(record)
                self.filename.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
                return record['id']
        
            def search(self, query):
                return self.all()

# Import large model interface for embeddings
try:
    from ..large_models_interface import embed_text_with_large_model
except ImportError:
    # Fallback function if large models interface is not available
    import random
    async def embed_text_with_large_model(text: str) -> List[float]:
        return [random.random() for _ in range(1536)]


@dataclass
class MemoryEntry:
    """Represents a memory entry."""
    id: str
    content: str
    timestamp: datetime
    memory_type: str  # episodic, semantic, procedural, declarative
    metadata: Dict[str, Any]


class AdaptiveMemoryHub:
    """Memory hub that uses ChromaDB if available, TinyDB as fallback."""
    
    def __init__(self):
        if CHROMADB_AVAILABLE:
            self.use_chromadb = True
            # Initialize ChromaDB client
            self.client = chromadb.Client(Settings(anonymized_telemetry=False))
            
            # Create collections for different memory types
            self.collections = {}
            memory_types = ['episodic', 'semantic', 'procedural', 'declarative']
            
            for mem_type in memory_types:
                try:
                    self.collections[mem_type] = self.client.get_collection(mem_type)
                except:
                    self.collections[mem_type] = self.client.create_collection(mem_type)
            
            logger.info("🧠 Adaptive Memory Hub initialized with ChromaDB")
        else:
            self.use_chromadb = False
            # Use TinyDB as fallback
            db_dir = Path('./data/tinydb')
            db_dir.mkdir(parents=True, exist_ok=True)
            
            # Create DB instances for different memory types
            self.dbs = {}
            memory_types = ['episodic', 'semantic', 'procedural', 'declarative']
            
            for mem_type in memory_types:
                db_path = db_dir / f'{mem_type}.json'
                self.dbs[mem_type] = TinyDB(db_path)
            
            logger.info("🧠 Adaptive Memory Hub initialized with TinyDB fallback")
    
    async def store_memory(self, memory_type: str, content: str, metadata: Dict[str, Any] = None) -> str:
        """Store a memory with adaptive backend selection."""
        memory_id = f"mem_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
        
        # Prepare metadata
        full_metadata = metadata or {}
        full_metadata['timestamp'] = datetime.now().isoformat()
        full_metadata['memory_type'] = memory_type
        
        # Generate embedding using large model if available, otherwise use default
        try:
            embedding = await embed_text_with_large_model(content)
            logger.info(f"Using large model embedding for memory: {memory_id}")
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
        
        if self.use_chromadb:
            # Use ChromaDB
            full_metadata['id'] = memory_id
            # Ensure the memory_type exists as a collection
            if memory_type not in self.collections:
                self.collections[memory_type] = self.client.create_collection(memory_type)
            self.collections[memory_type].add(
                documents=[content],
                metadatas=[full_metadata],
                ids=[memory_id],
                embeddings=[embedding]
            )
        else:
            # Use TinyDB fallback
            full_metadata['id'] = memory_id
            full_metadata['content'] = content
            full_metadata['embedding'] = embedding
            self.dbs[memory_type].insert(full_metadata)
        
        logger.info(f"💾 Memory stored: {memory_id} ({memory_type})")
        return memory_id
    
    async def retrieve_memories(self, memory_type: str, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Retrieve memories with adaptive backend selection."""
        if self.use_chromadb:
            # Use ChromaDB with semantic search
            try:
                # Generate embedding for query using large model
                query_embedding = await embed_text_with_large_model(query)
                logger.info(f"Using large model embedding for query: {query[:50]}...")
            except Exception as e:
                logger.warning(f"Large model embedding failed for query, using default: {e}")
                # Fallback for query embedding
                import hashlib
                hash_obj = hashlib.md5(query.encode())
                hex_dig = hash_obj.hexdigest()
                query_embedding = [float(ord(c) / 255.0) for c in hex_dig[:1536]]
                while len(query_embedding) < 1536:
                    query_embedding.extend(query_embedding)
                query_embedding = query_embedding[:1536]
            
            # Query with embedding
            results = self.collections[memory_type].query(
                query_embeddings=[query_embedding],
                n_results=limit
            )
            
            memories = []
            for i in range(len(results['documents'])):
                if results['documents'] and results['documents'][i]:  # Check if document exists
                    memory = {
                        'id': results['ids'][i] if results['ids'] else '',
                        'content': results['documents'][i] if results['documents'] else '',
                        'metadata': results['metadatas'][i] if results['metadatas'] else {},
                        'distance': results['distances'][i] if results['distances'] else 0
                    }
                    memories.append(memory)
        else:
            # Use TinyDB fallback with simple retrieval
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
        if self.use_chromadb:
            results = self.collections[memory_type].get()
            
            memories = []
            for i in range(len(results['documents'])):
                memory = {
                    'id': results['ids'][i],
                    'content': results['documents'][i],
                    'metadata': results['metadatas'][i]
                }
                memories.append(memory)
        else:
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
        
        memory_types = self.collections.keys() if self.use_chromadb else self.dbs.keys()
        
        for memory_type in memory_types:
            try:
                memories = await self.retrieve_memories(memory_type, query, limit//len(memory_types))
                for memory in memories:
                    memory['search_type'] = 'semantic' if self.use_chromadb else 'basic'
                    memory['memory_type'] = memory_type
                all_memories.extend(memories)
            except Exception as e:
                logger.error(f"Error searching {memory_type}: {e}")
        
        # Sort by relevance (distance) and return top results
        if self.use_chromadb:
            all_memories.sort(key=lambda x: x.get('distance', float('inf')))
        return all_memories[:limit]
    
    async def close(self):
        """Close the memory hub."""
        logger.info("🔌 Memory Hub closing...")
        # ChromaDB doesn't require explicit closing
        # TinyDB doesn't require explicit closing