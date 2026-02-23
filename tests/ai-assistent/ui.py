from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console()


def print_header():
    console.print(Panel(
        "[bold cyan]AI Assistant[/bold cyan]",
        subtitle="type 'exit' to quit",
    ))


def print_tool_call(agent: str, name: str, args: dict):
    console.print(
        f"  [dim cyan]{agent}[/dim cyan] [yellow]->[/yellow] "
        f"[bold yellow]{name}[/bold yellow]([dim]{args}[/dim])"
    )


def print_tool_result(name: str, response: dict):
    console.print(
        f"  [dim cyan]{name}[/dim cyan] [green]->[/green] "
        f"[bold green]{response}[/bold green]"
    )


def print_thinking(thinking_by_agent: dict):
    if not thinking_by_agent:
        return
    console.print()
    for agent, chunks in thinking_by_agent.items():
        text = "".join(chunks).strip()
        if text:
            console.print(Panel(
                Text(text, style="dim italic"),
                title=f"[dim magenta]{agent} thinking[/dim magenta]",
                border_style="dim magenta",
                padding=(0, 1),
            ))


def print_answer(answer_chunks: list):
    if not answer_chunks:
        return
    text = "".join(answer_chunks).strip()
    if text:
        console.print()
        console.print(Panel(
            Text(text, style="bold white"),
            title="[bold green]answer[/bold green]",
            border_style="green",
            padding=(0, 1),
        ))
