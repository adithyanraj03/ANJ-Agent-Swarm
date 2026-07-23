import typer
from rich.console import Console

app = typer.Typer(help="Manage models")
console = Console()

@app.command("list")
def list_models():
    """List all configured models."""
    console.print("[bold cyan]Configured Models:[/bold cyan]")
    console.print("- DeepSeek-R1-Distill-Qwen-32B-GGUF (Planner)")
    console.print("- gemma-4-12B-it-qat-q4_0-gguf (Coder)")

@app.command("pull")
def pull_models():
    """Download default model stack."""
    console.print("[bold yellow]Pulling models from HuggingFace...[/bold yellow]")
