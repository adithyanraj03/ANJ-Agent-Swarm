import typer
from rich.console import Console

app = typer.Typer(help="View and manage session logs")
console = Console()

@app.callback(invoke_without_command=True)
def main():
    console.print("[bold blue]Listing recent sessions:[/bold blue]")
    console.print("1. 2026-07-23_14-30-00_abc123 - Build REST API")
