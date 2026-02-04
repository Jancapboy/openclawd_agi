#!/usr/bin/env python3
"""Toolchain Manager for OpenClawd AGI v2.0."""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any, Callable, Union
from dataclasses import dataclass
import uuid
import logging
import subprocess
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ToolDefinition:
    """Definition of a tool."""
    name: str
    description: str
    category: str  # browser, ocr, exec, filesystem, api, etc.
    parameters: Dict[str, Any]
    implementation: Callable
    enabled: bool = True
    version: str = "1.0.0"

@dataclass
class ToolExecutionResult:
    """Result of a tool execution."""
    tool_name: str
    success: bool
    result: Any
    error: Optional[str] = None
    execution_time_ms: float = 0.0
    timestamp: datetime = None

class ToolChain:
    """A sequence of tools to be executed in a specific order."""
    
    def __init__(self, name: str, description: str = ""):
        self.id = f"tc_{uuid.uuid4().hex[:8]}"
        self.name = name
        self.description = description
        self.steps = []
        self.created_at = datetime.now()
        self.last_executed = None
        logger.info(f"🔗 ToolChain created: {name}")
    
    def add_step(self, tool_name: str, params: Dict[str, Any] = None, condition: Callable = None):
        """Add a step to the toolchain."""
        step = {
            'tool_name': tool_name,
            'params': params or {},
            'condition': condition,
            'step_id': f"step_{uuid.uuid4().hex[:8]}"
        }
        self.steps.append(step)
        logger.info(f"✅ Added step to {self.name}: {tool_name}")
    
    def insert_step(self, index: int, tool_name: str, params: Dict[str, Any] = None, condition: Callable = None):
        """Insert a step at a specific position."""
        step = {
            'tool_name': tool_name,
            'params': params or {},
            'condition': condition,
            'step_id': f"step_{uuid.uuid4().hex[:8]}"
        }
        self.steps.insert(index, step)
        logger.info(f"✅ Inserted step to {self.name} at {index}: {tool_name}")

class ToolChainManager:
    """Manages tools and toolchains."""
    
    def __init__(self):
        self.tools: Dict[str, ToolDefinition] = {}
        self.toolchains: Dict[str, ToolChain] = {}
        self.execution_history: List[ToolExecutionResult] = []
        logger.info("⚙️ ToolChain Manager initialized")
    
    def register_tool(self, name: str, description: str, category: str, 
                     implementation: Callable, parameters: Dict[str, Any] = None,
                     enabled: bool = True) -> ToolDefinition:
        """Register a new tool."""
        tool_def = ToolDefinition(
            name=name,
            description=description,
            category=category,
            parameters=parameters or {},
            implementation=implementation,
            enabled=enabled
        )
        
        self.tools[name] = tool_def
        logger.info(f"🔧 Tool registered: {name} ({category})")
        return tool_def
    
    def create_toolchain(self, name: str, description: str = "") -> ToolChain:
        """Create a new toolchain."""
        toolchain = ToolChain(name, description)
        self.toolchains[name] = toolchain
        logger.info(f"🔗 ToolChain created: {name}")
        return toolchain
    
    async def execute_tool(self, tool_name: str, params: Dict[str, Any] = None) -> ToolExecutionResult:
        """Execute a single tool."""
        start_time = datetime.now()
        
        if tool_name not in self.tools:
            error_msg = f"Tool not found: {tool_name}"
            logger.error(error_msg)
            return ToolExecutionResult(
                tool_name=tool_name,
                success=False,
                result=None,
                error=error_msg,
                execution_time_ms=0.0,
                timestamp=start_time
            )
        
        tool = self.tools[tool_name]
        
        if not tool.enabled:
            error_msg = f"Tool disabled: {tool_name}"
            logger.error(error_msg)
            return ToolExecutionResult(
                tool_name=tool_name,
                success=False,
                result=None,
                error=error_msg,
                execution_time_ms=0.0,
                timestamp=start_time
            )
        
        try:
            # Execute the tool
            result = await tool.implementation(params or {})
            
            execution_time = (datetime.now() - start_time).total_seconds() * 1000  # Convert to ms
            
            execution_result = ToolExecutionResult(
                tool_name=tool_name,
                success=True,
                result=result,
                execution_time_ms=execution_time,
                timestamp=start_time
            )
            
            self.execution_history.append(execution_result)
            logger.info(f"✅ Tool executed: {tool_name} ({execution_time:.2f}ms)")
            
            return execution_result
            
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds() * 1000
            error_msg = str(e)
            
            execution_result = ToolExecutionResult(
                tool_name=tool_name,
                success=False,
                result=None,
                error=error_msg,
                execution_time_ms=execution_time,
                timestamp=start_time
            )
            
            self.execution_history.append(execution_result)
            logger.error(f"❌ Tool execution failed: {tool_name} - {error_msg}")
            
            return execution_result
    
    async def execute_toolchain(self, toolchain_name: str, context: Dict[str, Any] = None) -> List[ToolExecutionResult]:
        """Execute a toolchain."""
        if toolchain_name not in self.toolchains:
            logger.error(f"ToolChain not found: {toolchain_name}")
            return []
        
        toolchain = self.toolchains[toolchain_name]
        toolchain.last_executed = datetime.now()
        
        results = []
        execution_context = context or {}
        
        logger.info(f"🚀 Executing ToolChain: {toolchain_name} ({len(toolchain.steps)} steps)")
        
        for step in toolchain.steps:
            tool_name = step['tool_name']
            params = step['params'].copy()  # Copy to avoid modifying original
            
            # Apply context to parameters if needed
            for key, value in execution_context.items():
                if f"{{{{{key}}}}}" in str(params):
                    # Simple template replacement
                    import re
                    param_str = json.dumps(params)
                    param_str = re.sub(r'\{\{' + key + r'\}\}', str(value), param_str)
                    params = json.loads(param_str)
            
            # Check condition if provided
            condition = step['condition']
            if condition and not condition(execution_context):
                logger.info(f"⏭️ Skipping step due to condition: {tool_name}")
                continue
            
            # Execute the tool
            result = await self.execute_tool(tool_name, params)
            results.append(result)
            
            # Update context with result if successful
            if result.success:
                execution_context[f"result_{step['step_id']}"] = result.result
                execution_context['last_result'] = result.result
        
        logger.info(f"✅ ToolChain completed: {toolchain_name}")
        return results
    
    def get_tool_info(self, tool_name: str) -> Optional[ToolDefinition]:
        """Get information about a tool."""
        return self.tools.get(tool_name)
    
    def get_toolchain_info(self, toolchain_name: str) -> Optional[ToolChain]:
        """Get information about a toolchain."""
        return self.toolchains.get(toolchain_name)
    
    def list_tools(self) -> List[str]:
        """List all registered tools."""
        return list(self.tools.keys())
    
    def list_toolchains(self) -> List[str]:
        """List all registered toolchains."""
        return list(self.toolchains.keys())
    
    def get_execution_history(self, limit: int = 50) -> List[ToolExecutionResult]:
        """Get recent execution history."""
        return self.execution_history[-limit:]

# Built-in tools
async def browser_tool(params: Dict[str, Any]) -> Dict[str, Any]:
    """Example browser automation tool."""
    action = params.get('action', 'navigate')
    url = params.get('url', '')
    
    # This would integrate with OpenClaw's browser tool
    result = {
        'action': action,
        'url': url,
        'status': 'simulated_browser_action',
        'timestamp': datetime.now().isoformat()
    }
    
    # Simulate some processing time
    await asyncio.sleep(0.1)
    
    return result

async def ocr_tool(params: Dict[str, Any]) -> Dict[str, Any]:
    """Example OCR tool."""
    image_path = params.get('image_path', '')
    language = params.get('language', 'eng')
    
    # This would integrate with OpenClaw's exec tool to call tesseract
    result = {
        'image_path': image_path,
        'language': language,
        'recognized_text': 'SIMULATED_OCR_RESULT',
        'timestamp': datetime.now().isoformat()
    }
    
    # Simulate some processing time
    await asyncio.sleep(0.2)
    
    return result

async def exec_tool(params: Dict[str, Any]) -> Dict[str, Any]:
    """Example execution tool."""
    command = params.get('command', '')
    
    try:
        # This would integrate with OpenClaw's exec tool
        result = {
            'command': command,
            'output': 'SIMULATED_COMMAND_OUTPUT',
            'return_code': 0,
            'timestamp': datetime.now().isoformat()
        }
        
        # Simulate some processing time
        await asyncio.sleep(0.1)
        
        return result
    except Exception as e:
        return {
            'command': command,
            'error': str(e),
            'return_code': 1,
            'timestamp': datetime.now().isoformat()
        }

async def filesystem_tool(params: Dict[str, Any]) -> Dict[str, Any]:
    """Example filesystem tool."""
    action = params.get('action', 'read')
    path = params.get('path', '')
    
    result = {
        'action': action,
        'path': path,
        'result': f'SIMULATED_FILESYSTEM_{action.upper()}_RESULT',
        'timestamp': datetime.now().isoformat()
    }
    
    # Simulate some processing time
    await asyncio.sleep(0.05)
    
    return result

# Register built-in tools
def register_builtin_tools(manager: ToolChainManager):
    """Register built-in tools with the manager."""
    manager.register_tool(
        name="browser",
        description="Browser automation tool for navigation and interaction",
        category="browser",
        implementation=browser_tool,
        parameters={
            "action": {"type": "string", "required": True, "description": "Action to perform"},
            "url": {"type": "string", "required": False, "description": "URL to navigate to"}
        }
    )
    
    manager.register_tool(
        name="ocr",
        description="OCR tool for text recognition from images",
        category="ocr",
        implementation=ocr_tool,
        parameters={
            "image_path": {"type": "string", "required": True, "description": "Path to image file"},
            "language": {"type": "string", "required": False, "default": "eng", "description": "Language for OCR"}
        }
    )
    
    manager.register_tool(
        name="exec",
        description="Execution tool for running shell commands",
        category="exec",
        implementation=exec_tool,
        parameters={
            "command": {"type": "string", "required": True, "description": "Command to execute"}
        }
    )
    
    manager.register_tool(
        name="filesystem",
        description="Filesystem operations tool",
        category="filesystem",
        implementation=filesystem_tool,
        parameters={
            "action": {"type": "string", "required": True, "description": "File operation to perform"},
            "path": {"type": "string", "required": True, "description": "File path"}
        }
    )

# Example usage
async def create_example_toolchains(manager: ToolChainManager):
    """Create example toolchains for demonstration."""
    
    # Example 1: Basic web scraping chain
    scrape_chain = manager.create_toolchain(
        name="web_scraping_basic",
        description="Basic web scraping with navigation and data extraction"
    )
    scrape_chain.add_step("browser", {"action": "navigate", "url": "{{target_url}}"})
    scrape_chain.add_step("browser", {"action": "screenshot"})
    
    # Example 2: OCR processing chain
    ocr_chain = manager.create_toolchain(
        name="ocr_processing",
        description="Image processing with OCR recognition"
    )
    ocr_chain.add_step("exec", {"command": "find_image_command"})
    ocr_chain.add_step("ocr", {"image_path": "{{image_path}}", "language": "eng"})
    
    # Example 3: Complete analysis chain
    analysis_chain = manager.create_toolchain(
        name="complete_analysis",
        description="Complete analysis involving browser automation, OCR, and data processing"
    )
    analysis_chain.add_step("browser", {"action": "navigate", "url": "{{target_url}}"})
    analysis_chain.add_step("browser", {"action": "screenshot"})
    analysis_chain.add_step("ocr", {"image_path": "screenshot.png", "language": "eng"})
    analysis_chain.add_step("exec", {"command": "process_data_command"})
    
    logger.info("📚 Example toolchains created")

# Demonstration function
async def demonstrate_toolchain_manager():
    """Demonstrate the toolchain manager capabilities."""
    manager = ToolChainManager()
    
    # Register built-in tools
    register_builtin_tools(manager)
    
    # Create example toolchains
    await create_example_toolchains(manager)
    
    # List available tools and toolchains
    print(f"🔧 Available tools: {manager.list_tools()}")
    print(f"🔗 Available toolchains: {manager.list_toolchains()}")
    
    # Execute a single tool
    result = await manager.execute_tool("browser", {"action": "navigate", "url": "https://example.com"})
    print(f"Browser tool result: {result.success}")
    
    # Execute a toolchain
    context = {"target_url": "https://example.com"}
    chain_results = await manager.execute_toolchain("web_scraping_basic", context)
    print(f"ToolChain execution results: {len(chain_results)} steps executed")
    
    return manager

if __name__ == "__main__":
    asyncio.run(demonstrate_toolchain_manager())