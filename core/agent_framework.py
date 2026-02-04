#!/usr/bin/env python3
"""AI Agent Framework for OpenClawd AGI v2.0."""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
import uuid
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class AgentState:
    """Current state of an AI agent."""
    id: str
    name: str
    role: str
    capabilities: List[str]
    status: str  # idle, working, paused, error
    last_activity: datetime
    current_task: Optional[str] = None
    memory_context: Dict[str, Any] = None

@dataclass
class AgentTask:
    """A task to be executed by an agent."""
    id: str
    name: str
    description: str
    priority: int  # 1-10 scale
    assigned_agent: str
    status: str  # pending, in_progress, completed, failed
    created_at: datetime
    deadline: Optional[datetime] = None
    result: Optional[Any] = None
    metadata: Dict[str, Any] = None

class AIAgent:
    """Base class for AI Agents."""
    
    def __init__(self, name: str, role: str, capabilities: List[str]):
        self.id = f"agent_{uuid.uuid4().hex[:8]}"
        self.name = name
        self.role = role
        self.capabilities = capabilities
        self.state = AgentState(
            id=self.id,
            name=name,
            role=role,
            capabilities=capabilities,
            status="idle",
            last_activity=datetime.now()
        )
        self.task_queue = asyncio.Queue()
        self.active_tasks = {}
        self.tools = {}
        
        logger.info(f"🤖 AI Agent created: {name} ({role})")
    
    async def add_tool(self, name: str, func: Callable, description: str = ""):
        """Add a tool to the agent's toolkit."""
        self.tools[name] = {
            'function': func,
            'description': description
        }
        logger.info(f"🔧 Tool added to {self.name}: {name}")
    
    async def execute_task(self, task: AgentTask) -> Any:
        """Execute a task using the agent's capabilities."""
        logger.info(f"🏃‍♂️ Agent {self.name} executing task: {task.name}")
        
        self.state.status = "working"
        self.state.current_task = task.name
        self.state.last_activity = datetime.now()
        
        try:
            # Update task status
            task.status = "in_progress"
            
            # Execute the task based on its nature
            result = await self._execute_task_logic(task)
            
            # Update task with result
            task.result = result
            task.status = "completed"
            
            logger.info(f"✅ Task completed: {task.name}")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Task failed: {task.name} - {str(e)}")
            task.status = "failed"
            task.result = {"error": str(e)}
            raise
        
        finally:
            self.state.status = "idle"
            self.state.current_task = None
            self.state.last_activity = datetime.now()
    
    async def _execute_task_logic(self, task: AgentTask) -> Any:
        """Internal method to execute the specific task logic."""
        # This method should be overridden by subclasses
        # For now, we'll implement a basic decision mechanism
        task_description_lower = task.description.lower()
        
        # Example: route to appropriate capability
        if any(cap in task_description_lower for cap in self.capabilities):
            # Simulate task execution
            await asyncio.sleep(0.5)  # Simulate some processing time
            
            return {
                "status": "success",
                "agent": self.name,
                "task": task.name,
                "result": f"Executed {task.name} using {', '.join(self.capabilities)}",
                "timestamp": datetime.now().isoformat()
            }
        else:
            # Try to use available tools
            if self.tools:
                # Use first available tool as example
                tool_name = list(self.tools.keys())[0]
                tool_func = self.tools[tool_name]['function']
                
                # Execute tool
                result = await tool_func(task.description)
                
                return {
                    "status": "success",
                    "agent": self.name,
                    "task": task.name,
                    "used_tool": tool_name,
                    "result": result,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                raise ValueError(f"No suitable capability or tool found for task: {task.name}")
    
    async def process_task_queue(self):
        """Process tasks from the queue."""
        while True:
            try:
                task = await self.task_queue.get()
                await self.execute_task(task)
                self.task_queue.task_done()
            except asyncio.CancelledError:
                logger.info(f"🛑 Agent {self.name} task processor cancelled")
                break
            except Exception as e:
                logger.error(f"❌ Error processing task queue for {self.name}: {str(e)}")
    
    async def assign_task(self, task: AgentTask):
        """Assign a task to this agent."""
        await self.task_queue.put(task)
        logger.info(f"📋 Task assigned to {self.name}: {task.name}")

class AgentFramework:
    """Central framework for managing AI agents."""
    
    def __init__(self):
        self.agents = {}
        self.tasks = {}
        self.task_scheduler = None
        logger.info("🏭 AI Agent Framework initialized")
    
    async def register_agent(self, agent: AIAgent):
        """Register a new agent with the framework."""
        self.agents[agent.id] = agent
        logger.info(f"✅ Agent registered: {agent.name}")
        
        # Start the agent's task processor
        agent.processor_task = asyncio.create_task(agent.process_task_queue())
    
    async def create_task(self, name: str, description: str, priority: int = 5, 
                         required_capabilities: List[str] = None, deadline: datetime = None) -> AgentTask:
        """Create a new task."""
        task_id = f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
        
        task = AgentTask(
            id=task_id,
            name=name,
            description=description,
            priority=priority,
            assigned_agent="",
            status="pending",
            created_at=datetime.now(),
            deadline=deadline,
            metadata={
                "required_capabilities": required_capabilities or [],
                "assigned_at": None
            }
        )
        
        self.tasks[task_id] = task
        logger.info(f"📋 Task created: {name}")
        
        return task
    
    async def assign_task_to_best_agent(self, task_id: str) -> bool:
        """Assign a task to the most suitable agent."""
        task = self.tasks.get(task_id)
        if not task:
            logger.error(f"❌ Task not found: {task_id}")
            return False
        
        # Find the best agent for this task
        best_agent = await self._find_best_agent_for_task(task)
        if not best_agent:
            logger.warning(f"⚠️ No suitable agent found for task: {task.name}")
            return False
        
        # Assign the task
        task.assigned_agent = best_agent.id
        task.metadata["assigned_at"] = datetime.now().isoformat()
        
        await best_agent.assign_task(task)
        logger.info(f"🎯 Task assigned: {task.name} -> {best_agent.name}")
        
        return True
    
    async def _find_best_agent_for_task(self, task: AgentTask) -> Optional[AIAgent]:
        """Find the most suitable agent for a given task."""
        required_caps = set(task.metadata.get("required_capabilities", []))
        
        # Score agents based on capability match
        scored_agents = []
        for agent in self.agents.values():
            if agent.state.status != "idle":
                continue  # Only consider idle agents
            
            agent_caps = set(agent.capabilities)
            common_caps = agent_caps.intersection(required_caps)
            
            # Score based on capability overlap
            score = len(common_caps) / len(required_caps) if required_caps else 1.0
            score *= 0.7  # Capability match weight
            
            # Add additional scoring factors (simplified)
            score += 0.3  # General availability bonus
            
            scored_agents.append((agent, score))
        
        # Return the highest-scoring agent
        if scored_agents:
            best_agent, _ = max(scored_agents, key=lambda x: x[1])
            return best_agent
        
        return None
    
    async def execute_task_async(self, name: str, description: str, priority: int = 5,
                                required_capabilities: List[str] = None) -> str:
        """Create and execute a task asynchronously."""
        # Create task
        task = await self.create_task(
            name=name,
            description=description,
            priority=priority,
            required_capabilities=required_capabilities
        )
        
        # Assign to best agent
        success = await self.assign_task_to_best_agent(task.id)
        
        if not success:
            logger.error(f"❌ Could not assign task: {name}")
            return f"Failed to assign task: {name}"
        
        return task.id
    
    async def get_task_result(self, task_id: str, timeout: int = 30) -> Optional[Any]:
        """Get the result of a task, waiting if necessary."""
        task = self.tasks.get(task_id)
        if not task:
            return None
        
        # Wait for task completion with timeout
        start_time = datetime.now()
        while task.status == "pending" or task.status == "in_progress":
            if (datetime.now() - start_time).seconds > timeout:
                logger.warning(f"⏰ Task timeout: {task.name}")
                return {"error": "Task timed out", "status": "timeout"}
            
            await asyncio.sleep(0.5)  # Poll every 0.5 seconds
        
        return task.result
    
    async def create_specialized_agent(self, name: str, role: str, capabilities: List[str]) -> AIAgent:
        """Create and register a specialized agent."""
        agent = AIAgent(name, role, capabilities)
        await self.register_agent(agent)
        return agent
    
    async def shutdown(self):
        """Shutdown the agent framework."""
        # Cancel all agent processors
        for agent in self.agents.values():
            if hasattr(agent, 'processor_task'):
                agent.processor_task.cancel()
        
        logger.info("🔌 AI Agent Framework shutdown complete")