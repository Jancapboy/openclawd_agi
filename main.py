#!/usr/bin/env python3
"""OpenClawd AGI v2.0 - The 1+3 Pattern Implementation with Feeding Framework."""

import asyncio
import sys
import os
from datetime import datetime
from typing import Dict, List, Any
import logging

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core'))

from core.adaptive_memory_hub import AdaptiveMemoryHub
from core.cot_engine import EnhancedCoTEngine
from core.agent_framework import AgentFramework, AIAgent
from core.toolchain_manager import ToolChainManager, register_builtin_tools, create_example_toolchains
from feeding_framework import FeedingFramework

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OpenClawdAGIV2:
    """
    OpenClawd AGI v2.0 implementing the 1+3 pattern:
    - 1: openclawd (memory库)
    - 3: AI思维链 + AI Agent + 工具链
    + 智能投喂框架
    """
    
    def __init__(self):
        self.memory_hub = None
        self.cot_engine = None
        self.agent_framework = None
        self.toolchain_manager = None
        self.feeding_framework = None  # 新增：智能投喂框架
        
        # Components status tracking
        self.components_initialized = {
            'memory_hub': False,
            'cot_engine': False,
            'agent_framework': False,
            'toolchain_manager': False,
            'feeding_framework': False  # 新增：投喂框架状态
        }
        
        logger.info("🚀 Initializing OpenClawd AGI v2.0 (1+3 Pattern + Feeding Framework)")
    
    async def initialize(self):
        """Initialize all components of the 1+3 system."""
        print("🚀 Initializing OpenClawd AGI v2.0 (1+3 Pattern + Feeding Framework)")
        print("   Components: openclawd(memory库) + AI思维链 + AI Agent + 工具链 + 智能投喂框架")
        
        # 1. Initialize Memory Hub (openclawd)
        print("\n🧠 Initializing Memory Hub (openclawd memory库)...")
        try:
            self.memory_hub = AdaptiveMemoryHub()
            self.components_initialized['memory_hub'] = True
            print("   ✅ Memory Hub initialized")
        except Exception as e:
            logger.error(f"❌ Memory Hub initialization failed: {e}")
            raise
        
        # 2. Initialize Chain of Thought Engine (AI思维链)
        print("\n🧩 Initializing Chain of Thought Engine (AI思维链)...")
        try:
            self.cot_engine = EnhancedCoTEngine(self.memory_hub)
            self.components_initialized['cot_engine'] = True
            print("   ✅ Chain of Thought Engine initialized")
        except Exception as e:
            logger.error(f"❌ CoT Engine initialization failed: {e}")
            raise
        
        # 3. Initialize Agent Framework (AI Agent)
        print("\n🤖 Initializing Agent Framework (AI Agent)...")
        try:
            self.agent_framework = AgentFramework()
            self.components_initialized['agent_framework'] = True
            print("   ✅ Agent Framework initialized")
        except Exception as e:
            logger.error(f"❌ Agent Framework initialization failed: {e}")
            raise
        
        # 4. Initialize ToolChain Manager (工具链)
        print("\n⚙️  Initializing ToolChain Manager (工具链)...")
        try:
            self.toolchain_manager = ToolChainManager()
            register_builtin_tools(self.toolchain_manager)
            await create_example_toolchains(self.toolchain_manager)
            self.components_initialized['toolchain_manager'] = True
            print("   ✅ ToolChain Manager initialized")
        except Exception as e:
            logger.error(f"❌ ToolChain Manager initialization failed: {e}")
            raise
        
        # 5. Initialize Feeding Framework (智能投喂框架) - 新增
        print("\n🌱 Initializing Feeding Framework (智能投喂框架)...")
        try:
            self.feeding_framework = FeedingFramework(self.memory_hub, self.cot_engine)
            self.components_initialized['feeding_framework'] = True
            print("   ✅ Feeding Framework initialized")
        except Exception as e:
            logger.error(f"❌ Feeding Framework initialization failed: {e}")
            raise
        
        # Create initial system memory
        await self._create_initial_memory()
        
        print(f"\n✅ OpenClawd AGI v2.0 initialized successfully!")
        print(f"   All 5 components of enhanced 1+3+1 pattern are active:")
        print(f"   - openclawd (memory库): {'✅' if self.components_initialized['memory_hub'] else '❌'}")
        print(f"   - AI思维链: {'✅' if self.components_initialized['cot_engine'] else '❌'}")
        print(f"   - AI Agent: {'✅' if self.components_initialized['agent_framework'] else '❌'}")
        print(f"   - 工具链: {'✅' if self.components_initialized['toolchain_manager'] else '❌'}")
        print(f"   - 智能投喂框架: {'✅' if self.components_initialized['feeding_framework'] else '❌'}")
    
    async def _create_initial_memory(self):
        """Create initial system memory entry."""
        initial_memory = f"""
OpenClawd AGI v2.0 System Initialized
Timestamp: {datetime.now().isoformat()}
Components Status:
- Memory Hub: Active
- CoT Engine: Active  
- Agent Framework: Active
- ToolChain Manager: Active
- Feeding Framework: Active

Pattern: 1+3+1 (openclawd + AI思维链 + AI Agent + 工具链 + 智能投喂框架)
Architecture: Integrated cognitive system with persistent memory and book processing capability
"""
        
        await self.memory_hub.store_memory(
            memory_type='episodic',
            content=initial_memory,
            metadata={
                'system_component': 'core_init',
                'version': '2.0.0',
                'pattern': '1+3+1'
            }
        )
        logger.info("💾 Initial system memory created")
    
    async def process_query_with_full_system(self, query: str) -> Dict[str, Any]:
        """Process a query using the full 1+3+1 system."""
        logger.info(f"🎯 Processing query with full 1+3+1 system: {query[:50]}...")
        
        # Step 1: Use Chain of Thought to analyze the query
        print(f"\n🧠 Step 1: Chain of Thought Analysis")
        cot_result = await self.cot_engine.build_chain_of_thought(
            problem=query,
            max_steps=5,
            reasoning_style="analytical"
        )
        print(f"   ✅ CoT completed with {len(cot_result.nodes)} steps")
        
        # Step 2: Determine required capabilities and tools
        print(f"\n🔧 Step 2: Determining Required Capabilities and Tools")
        required_caps = await self._analyze_query_requirements(query)
        print(f"   Required capabilities: {required_caps}")
        
        # Step 3: Create and assign agent task
        print(f"\n🤖 Step 3: Creating and Assigning Agent Task")
        task_id = await self.agent_framework.execute_task_async(
            name=f"Query Processing: {query[:30]}...",
            description=f"Process user query: {query}",
            priority=5,
            required_capabilities=required_caps
        )
        print(f"   ✅ Task created: {task_id}")
        
        # Step 4: Select appropriate toolchain
        print(f"\n⚙️  Step 4: Selecting and Executing Toolchain")
        toolchain_result = await self._execute_appropriate_toolchain(query)
        print(f"   ✅ ToolChain executed with {len(toolchain_result)} steps")
        
        # Step 5: Synthesize results and store in memory
        print(f"\n🧠 Step 5: Synthesizing Results and Storing in Memory")
        final_result = await self._synthesize_results(query, cot_result, task_id, toolchain_result)
        print(f"   ✅ Results synthesized and stored")
        
        return final_result
    
    async def _analyze_query_requirements(self, query: str) -> List[str]:
        """Analyze query to determine required capabilities."""
        query_lower = query.lower()
        
        capabilities = []
        
        # Determine capabilities based on query content
        if any(word in query_lower for word in ['analyze', 'think', 'reason', 'explain']):
            capabilities.append('reasoning')
        
        if any(word in query_lower for word in ['web', 'browse', 'navigate', 'search', 'url']):
            capabilities.append('browser_automation')
        
        if any(word in query_lower for word in ['image', 'ocr', 'recognize', 'text', 'scan']):
            capabilities.append('ocr_processing')
        
        if any(word in query_lower for word in ['file', 'read', 'write', 'save', 'storage']):
            capabilities.append('filesystem_operations')
        
        if any(word in query_lower for word in ['execute', 'run', 'command', 'shell', 'script']):
            capabilities.append('command_execution')
        
        if any(word in query_lower for word in ['social', 'tiktok', 'instagram', 'youtube', 'media']):
            capabilities.append('social_media_analysis')
        
        if any(word in query_lower for word in ['financial', 'report', 'erp', 'data', 'metrics']):
            capabilities.append('business_analysis')
        
        # Default capabilities
        if not capabilities:
            capabilities.extend(['reasoning', 'information_processing'])
        
        return capabilities or ['general_purpose']
    
    async def _execute_appropriate_toolchain(self, query: str) -> List[Any]:
        """Select and execute the most appropriate toolchain for the query."""
        query_lower = query.lower()
        
        # Determine which toolchain to use based on query
        if any(word in query_lower for word in ['social', 'tiktok', 'instagram', 'youtube', 'media']):
            toolchain_name = "complete_analysis"  # Use complete analysis for social media
        elif any(word in query_lower for word in ['image', 'ocr', 'recognize', 'text', 'scan']):
            toolchain_name = "ocr_processing"
        elif any(word in query_lower for word in ['web', 'browse', 'navigate', 'search']):
            toolchain_name = "web_scraping_basic"
        else:
            toolchain_name = "complete_analysis"  # Default to complete analysis
        
        # Prepare context for the toolchain
        context = {
            "target_url": "https://example.com",  # Would be determined from query
            "query": query,
            "timestamp": datetime.now().isoformat()
        }
        
        # Execute the selected toolchain
        result = await self.toolchain_manager.execute_toolchain(toolchain_name, context)
        return result
    
    async def _synthesize_results(self, query: str, cot_result, task_id: str, toolchain_result: List[Any]) -> Dict[str, Any]:
        """Synthesize results from all system components."""
        # Get the agent task result
        agent_result = await self.agent_framework.get_task_result(task_id, timeout=10)
        
        # Extract key information from each component
        cot_summary = f"Processed {len(cot_result.nodes)} reasoning steps, final answer: {cot_result.final_answer[:100] if cot_result.final_answer else 'None'}"
        
        toolchain_summary = f"Executed {len(toolchain_result)} toolchain steps"
        
        agent_summary = f"Agent task completed with result: {str(agent_result)[:100] if agent_result else 'No result'}"
        
        # Create synthesis
        synthesis = f"""
Query: {query}
CoT Analysis: {cot_summary}
ToolChain Execution: {toolchain_summary}
Agent Processing: {agent_summary}

Integrated Response: Based on the combined analysis from the 1+3+1 system components, 
we have processed your request using memory-augmented reasoning, specialized agents, 
coordinated tool execution, and knowledge from processed books.
"""
        
        # Store the synthesis in memory
        await self.memory_hub.store_memory(
            memory_type='semantic',
            content=synthesis,
            metadata={
                'query': query,
                'component_results': {
                    'cot_nodes': len(cot_result.nodes),
                    'toolchain_steps': len(toolchain_result),
                    'agent_result_present': agent_result is not None
                },
                'timestamp': datetime.now().isoformat()
            }
        )
        
        # Return structured result
        result = {
            'query': query,
            'cot_analysis': {
                'node_count': len(cot_result.nodes),
                'final_answer': cot_result.final_answer,
                'confidence': cot_result.nodes[-1].confidence if cot_result.nodes else 0.0
            },
            'toolchain_execution': {
                'step_count': len(toolchain_result),
                'results': [r.result if r.success else r.error for r in toolchain_result]
            },
            'agent_processing': {
                'task_id': task_id,
                'result': agent_result
            },
            'synthesis': synthesis,
            'timestamp': datetime.now().isoformat()
        }
        
        return result
    
    async def create_specialized_agents(self):
        """Create specialized agents for different domains."""
        print(f"\n🤖 Creating specialized agents...")
        
        try:
            # Social Media Analysis Agent
            social_agent = await self.agent_framework.create_specialized_agent(
                name="SocialMediaAnalyzer",
                role="Social media content and analytics specialist",
                capabilities=["social_media_analysis", "data_processing", "report_generation"]
            )
            
            # Business Intelligence Agent  
            business_agent = await self.agent_framework.create_specialized_agent(
                name="BusinessIntelligence",
                role="Business data analysis and reporting specialist",
                capabilities=["business_analysis", "financial_metrics", "report_generation"]
            )
            
            # Book Processing Agent - 新增
            book_agent = await self.agent_framework.create_specialized_agent(
                name="BookProcessingAgent",
                role="Book processing and knowledge extraction specialist",
                capabilities=["book_processing", "knowledge_extraction", "concept_analysis"]
            )
            
            # Technical Support Agent
            tech_agent = await self.agent_framework.create_specialized_agent(
                name="TechnicalSupport",
                role="Technical problem solving specialist",
                capabilities=["troubleshooting", "diagnostics", "solution_generation"]
            )
            
            print(f"   ✅ Created 4 specialized agents")
            print(f"   - {social_agent.name}: {social_agent.role}")
            print(f"   - {business_agent.name}: {business_agent.role}")  
            print(f"   - {book_agent.name}: {book_agent.role}")  # 新增
            print(f"   - {tech_agent.name}: {tech_agent.role}")
        except Exception as e:
            print(f"⚠️ Agent creation failed: {e}")
            print("   Continuing without specialized agents...")
    
    async def process_books(self, file_path: str):
        """处理书籍文件 - 新增功能"""
        print(f"\n📚 开始处理书籍: {file_path}")
        
        if not self.feeding_framework:
            print("❌ 智能投喂框架未初始化")
            return False
        
        success = await self.feeding_framework.process_book(file_path)
        return success
    
    async def process_book_directory(self, directory_path: str):
        """处理书籍目录 - 新增功能"""
        print(f"\n📚 开始处理书籍目录: {directory_path}")
        
        if not self.feeding_framework:
            print("❌ 智能投喂框架未初始化")
            return None
        
        result = await self.feeding_framework.process_directory(directory_path)
        return result
    
    async def run_interactive_session(self):
        """Run an interactive session with the 1+3+1 system."""
        print(f"\n" + "="*80)
        print(f"🤖 OpenClawd AGI v2.0 Interactive Session")
        print(f"   Pattern: 1+3+1 (openclawd + AI思维链 + AI Agent + 工具链 + 智能投喂框架)")
        print(f"   Commands: 'quit', 'exit', 'books <path>', 'dir <path>'")
        print(f"="*80)
        
        # Create specialized agents if framework is available
        if self.agent_framework:
            await self.create_specialized_agents()
        
        while True:
            try:
                query = input(f"\n💬 Enter your query (or 'books <path>' to process books): ").strip()
                
                if query.lower() in ['quit', 'exit', 'q']:
                    print("👋 Thank you for using OpenClawd AGI v2.0!")
                    break
                
                # 处理书籍命令
                if query.lower().startswith('books '):
                    file_path = query[6:].strip()  # 移除 'books ' 前缀
                    await self.process_books(file_path)
                    continue
                
                # 处理目录命令
                if query.lower().startswith('dir '):
                    dir_path = query[4:].strip()  # 移除 'dir ' 前缀
                    result = await self.process_book_directory(dir_path)
                    if result:
                        print(f"Directory processing result: {result['results']}")
                    continue
                
                if not query:
                    print("⚠️ Please enter a valid query")
                    continue
                
                print(f"\n🔄 Processing with full 1+3+1 system...")
                
                # Process with full system
                result = await self.process_query_with_full_system(query)
                
                # Display results
                print(f"\n🎯 Results from 1+3+1 System:")
                print(f"   Query: {result['query'][:50]}...")
                print(f"   CoT Steps: {result['cot_analysis']['node_count']}")
                print(f"   Final Answer: {result['cot_analysis']['final_answer'][:100] if result['cot_analysis']['final_answer'] else 'N/A'}")
                print(f"   ToolChain Steps: {result['toolchain_execution']['step_count']}")
                print(f"   Synthesis: {result['synthesis'][:200]}...")
                
                print(f"\n" + "-"*50)
                
            except KeyboardInterrupt:
                print(f"\n\n👋 Session interrupted by user. Goodbye!")
                break
            except Exception as e:
                logger.error(f"❌ Error processing query: {e}")
                print(f"❌ Error: {str(e)}")
    
    async def close(self):
        """Close all system components."""
        print(f"\n🔌 Closing OpenClawd AGI v2.0...")
        
        # Close agent framework
        if self.agent_framework:
            await self.agent_framework.shutdown()
        
        # Close memory hub
        if self.memory_hub:
            await self.memory_hub.close()
        
        print(f"✅ OpenClawd AGI v2.0 closed safely")


async def main():
    """Main function to run OpenClawd AGI v2.0."""
    agi = OpenClawdAGIV2()
    
    try:
        # Initialize the 1+3+1 system
        await agi.initialize()
        
        # Run interactive session
        await agi.run_interactive_session()
        
    except Exception as e:
        logger.error(f"❌ System error: {e}")
        print(f"❌ System error: {e}")
    finally:
        # Ensure cleanup
        await agi.close()


if __name__ == "__main__":
    asyncio.run(main())