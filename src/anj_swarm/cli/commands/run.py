# pyrefly: ignore [missing-import]
import typer
import asyncio
import os
import uuid
from rich.console import Console
from anj_swarm.core.graph import SwarmGraph
from anj_swarm.core.swarm import Swarm
from anj_swarm.agents.planner import PlannerAgent
from anj_swarm.agents.coder import CoderAgent
from anj_swarm.agents.critic import CriticAgent
from anj_swarm.gpu.backends.llamacpp_backend import LlamaCPPBackend
from anj_swarm.observability.event_logger import EventLogger, SwarmEvent
from datetime import datetime

app = typer.Typer(help="Run a swarm on a task")
console = Console()

class LoggedPlannerAgent(PlannerAgent):
    def __init__(self, backend, logger, session_id):
        super().__init__()
        self.backend = backend
        self.logger = logger
        self.session_id = session_id
        self.system_prompt = """You are an elite Software Architect and Systems Designer. 
Your task is to analyze the user's request and output a highly detailed, comprehensive Software Architecture Document. 
You MUST include:
1. High-level architecture overview.
2. Core algorithms and data structures.
3. Database schemas or state management details.
4. Step-by-step implementation instructions with pseudo-code or examples.
Your output must be comprehensive enough that a coder can seamlessly implement the entire solution without ambiguity."""
        
        
    async def process(self, state: dict, context) -> dict:
        self.logger.log(SwarmEvent(
            timestamp=datetime.now().isoformat(),
            session_id=self.session_id,
            event_type="agent_start",
            agent_id="planner_1",
            agent_role="planner",
            model_slot="planner",
            data={"task": state.get("task", "")}
        ))
        
        task_str = state.get('task', '')
        prompt = f"<|im_start|>system\n{self.system_prompt}<|im_end|>\n<|im_start|>user\n{task_str}<|im_end|>\n<|im_start|>assistant\n"
        
        if self.backend and getattr(self.backend, 'llm', None):
            plan_text = await self.backend.generate(prompt, max_tokens=2048)
        else:
            await asyncio.sleep(1)
            plan_text = "1. Analyze task\n2. Write code\n3. Test execution"
            
        # Parse into a simple list for the state
        plan = plan_text.strip().split('\n')
        
        self.logger.log(SwarmEvent(
            timestamp=datetime.now().isoformat(),
            session_id=self.session_id,
            event_type="agent_complete",
            agent_id="planner_1",
            agent_role="planner",
            model_slot="planner",
            data={"plan": plan}
        ))
        return {"plan": plan}

class LoggedCoderAgent(CoderAgent):
    def __init__(self, backend, logger, session_id):
        super().__init__()
        self.backend = backend
        self.logger = logger
        self.session_id = session_id
        self.system_prompt = """You are an elite Lead Developer. 
Your task is to implement the exact software architecture plan provided.
You MUST write the complete, fully-functional code for the entire project in a single response.
DO NOT stop halfway through. DO NOT ask questions. DO NOT leave placeholders. 
Provide all necessary code, handling imports, logic, algorithms, and execution blocks."""
        
    async def process(self, state: dict, context) -> dict:
        self.logger.log(SwarmEvent(
            timestamp=datetime.now().isoformat(),
            session_id=self.session_id,
            event_type="agent_start",
            agent_id="coder_1",
            agent_role="coder",
            model_slot="coder",
            data={"task": state.get("task", "")}
        ))
        
        task_str = state.get('task', '')
        plan_str = "\n".join(state.get('plan', [])) if isinstance(state.get('plan'), list) else str(state.get('plan', ''))
        
        # Gemma-2 uses a completely different prompt template than DeepSeek/Qwen
        prompt = f"<start_of_turn>user\n{self.system_prompt}\n\nYou MUST follow this plan exactly:\n\nTask: {task_str}\n\nPlan:\n{plan_str}<end_of_turn>\n<start_of_turn>model\n"
        
        if self.backend and getattr(self.backend, 'llm', None):
            code = await self.backend.generate(prompt, max_tokens=2048)
        else:
            await asyncio.sleep(2)
            code = "def placeholder():\n    print('Hello world!')\n# Simulated backend"
            
        self.logger.log(SwarmEvent(
            timestamp=datetime.now().isoformat(),
            session_id=self.session_id,
            event_type="agent_complete",
            agent_id="coder_1",
            agent_role="coder",
            model_slot="coder",
            data={"code": code}
        ))
        return {"code": code}

class LoggedVerifierAgent(CriticAgent):
    def __init__(self, backend, logger, session_id):
        super().__init__()
        self.backend = backend
        self.logger = logger
        self.session_id = session_id
        self.system_prompt = """You are an elite Senior Staff Engineer.
Your task is to review the code generated by the Lead Developer against the original Software Architecture Plan.
You MUST verify:
1. Does the code perfectly implement the requested architecture?
2. Are there any critical bugs, security flaws, or edge cases missed?
3. Is the code production-ready?

Output a comprehensive code review. Highlight any flaws and explain how you would fix them."""
        
    async def process(self, state: dict, context) -> dict:
        self.logger.log(SwarmEvent(
            timestamp=datetime.now().isoformat(),
            session_id=self.session_id,
            event_type="agent_start",
            agent_id="verifier_1",
            agent_role="critic",
            model_slot="planner",
            data={"task": state.get("task", "")}
        ))
        
        plan_str = "\n".join(state.get('plan', [])) if isinstance(state.get('plan'), list) else str(state.get('plan', ''))
        code_str = state.get('code', '')
        
        # We use ChatML since this agent runs on DeepSeek-R1
        prompt = f"<|im_start|>system\n{self.system_prompt}<|im_end|>\n<|im_start|>user\nOriginal Plan:\n{plan_str}\n\nGenerated Code:\n{code_str}<|im_end|>\n<|im_start|>assistant\n"
        
        if self.backend and getattr(self.backend, 'llm', None):
            review = await self.backend.generate(prompt, max_tokens=2048)
        else:
            await asyncio.sleep(2)
            review = "The code looks great. Approved."
            
        self.logger.log(SwarmEvent(
            timestamp=datetime.now().isoformat(),
            session_id=self.session_id,
            event_type="agent_complete",
            agent_id="verifier_1",
            agent_role="critic",
            model_slot="planner",
            data={"review": review}
        ))
        return {"review": review}

@app.callback(invoke_without_command=True)
def main(task: str = typer.Argument(None, help="The task for the swarm to complete")):
    if not task:
        console.print("Please provide a task. Usage: anj-swarm run 'Your task here'")
        return
        
    console.print(f"[bold green]Starting swarm for task:[/bold green] {task}")
    
    async def _run():
        session_id = str(uuid.uuid4())
        log_dir = os.path.expanduser("~/.anj_swarm/logs")
        event_logger = EventLogger(log_dir)
        event_logger.start_session(session_id)
        
        console.print(f"[cyan]Session ID:[/cyan] {session_id}")
        
        # Load the massive 32B model for Planner
        planner_backend = LlamaCPPBackend()
        planner_model = os.path.expanduser("~/.anj_swarm/models/DeepSeek-R1-Distill-Qwen-32B-Q4_K_M.gguf")
        test_model = os.path.expanduser("~/.anj_swarm/models/qwen2.5-0.5b-instruct-q4_k_m.gguf")
        
        # Load the Gemma model for Coder
        coder_backend = LlamaCPPBackend()
        coder_model = os.path.expanduser("~/.anj_swarm/models/gemma-2-9b-it-Q4_K_M.gguf")
        
        if os.path.exists(planner_model) and os.path.exists(coder_model):
            console.print("[bold magenta]Loading DeepSeek-R1 32B Base Model (19.8 GB) for Planner...[/bold magenta]")
            await planner_backend.load_model(planner_model, 1.0)
            
            console.print("[bold blue]Loading Gemma-2 9B IT (5.7 GB) for Coder...[/bold blue]")
            await coder_backend.load_model(coder_model, 1.0)
            
        elif os.path.exists(test_model):
            console.print("[dim]Loading Qwen 0.5B for both (fast testing)...[/dim]")
            await planner_backend.load_model(test_model, 1.0)
            await coder_backend.load_model(test_model, 1.0)
        else:
            console.print("[yellow]Models not found, using simulation mode.[/yellow]")
            
        graph = SwarmGraph()
        graph.add_node("planner", LoggedPlannerAgent(planner_backend, event_logger, session_id))
        graph.add_node("coder", LoggedCoderAgent(coder_backend, event_logger, session_id))
        graph.add_node("verifier", LoggedVerifierAgent(planner_backend, event_logger, session_id))
        graph.add_edge("planner", "coder")
        graph.add_edge("coder", "verifier")
        graph.set_entry_point("planner")
        
        swarm = Swarm(graph)
        result = await swarm.run({"task": task})
        
        if getattr(planner_backend, 'llm', None):
            await planner_backend.unload_model()
        if getattr(coder_backend, 'llm', None):
            await coder_backend.unload_model()
            
        console.print("\n[bold magenta]--- PLANNER OUTPUT ---[/bold magenta]")
        if result and "plan" in result:
            plan_output = "\n".join(result["plan"]) if isinstance(result["plan"], list) else str(result["plan"])
            console.print(plan_output)
            
        console.print("\n[bold blue]--- CODER OUTPUT ---[/bold blue]")
        if result and "code" in result:
            console.print(result["code"])
            
        console.print("\n[bold cyan]--- VERIFIER OUTPUT ---[/bold cyan]")
        if result and "review" in result:
            console.print(result["review"])
            
        console.print("\n[bold green]Swarm Execution Complete![/bold green]")
        
    asyncio.run(_run())
