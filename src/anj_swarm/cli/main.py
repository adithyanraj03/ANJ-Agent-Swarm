import typer
from rich.console import Console
from .commands import run, models, logs

app = typer.Typer(name="anj-swarm", help="ANJ Agent Swarm CLI")
console = Console()

app.add_typer(run.app, name="run")
app.add_typer(models.app, name="models")
app.add_typer(logs.app, name="logs")

@app.command(name="init")
def init_cmd():
    """First-time setup (downloads models, configures GPU)"""
    console.print("[bold green]Initializing ANJ Swarm...[/bold green]")
    import asyncio
    from anj_swarm.gpu.config import GPUConfig
    from anj_swarm.models.downloader import ModelDownloader
    
    async def _download_all():
        config = GPUConfig.rtx5090_default()
        downloader = ModelDownloader()
        for slot_name, slot in config.slots.items():
            console.print(f"[cyan]Downloading {slot.filename} for {slot_name}...[/cyan]")
            path = await downloader.download(slot.repo_id, slot.filename)
            if path:
                console.print(f"[bold green]✓ Downloaded to: {path}[/bold green]")
            else:
                console.print(f"[bold red]✗ Failed to download {slot.filename}[/bold red]")
                
    asyncio.run(_download_all())
    console.print("\n[bold green]Setup Complete! You are ready to run the swarm.[/bold green]")

@app.command(name="gpu")
def gpu_cmd():
    """Real-time GPU dashboard (TUI)"""
    console.print("[bold blue]Launching GPU Monitor...[/bold blue]")

@app.command(name="dashboard")
def dashboard_cmd():
    """Launch web dashboard"""
    console.print("[bold blue]Launching Dashboard on http://localhost:8420...[/bold blue]")
    import uvicorn
    uvicorn.run("anj_swarm.dashboard.app:app", host="0.0.0.0", port=8420, reload=True)

@app.command(name="benchmark")
def benchmark_cmd():
    """Run standard benchmark suite"""
    console.print("[bold yellow]Running Benchmarks...[/bold yellow]")

if __name__ == "__main__":
    app()
