import asyncio
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

from google.adk.runners import Runner
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.sessions import InMemorySessionService
from google.genai import types
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from .agent import root_agent

console = Console()


async def main():
    session_service = InMemorySessionService()
    run_config = RunConfig(streaming_mode=StreamingMode.SSE)
    runner = Runner(
        agent=root_agent,
        app_name="math_team",
        session_service=session_service,
    )

    session = await session_service.create_session(
        app_name="math_team",
        user_id="user",
    )

    console.print(Panel("[bold cyan]Math Team Agent[/bold cyan]", subtitle="type 'exit' to quit"))

    while True:
        console.print()
        user_input = console.input("[bold green]ask:[/bold green] ")
        if user_input.strip().lower() == "exit":
            console.print("[dim]Goodbye![/dim]")
            break

        content = types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_input)],
        )

        thinking_by_agent = {}  # {agent_name: [chunks]}
        answer_chunks = []
        shown_calls = set()
        seen_thinking_ids = set()

        async for event in runner.run_async(
            user_id="user",
            session_id=session.id,
            new_message=content,
            run_config=run_config,
        ):
            # Function calls
            calls = event.get_function_calls()
            if calls and not event.partial:
                for call in calls:
                    key = f"{event.author}->{call.name}"
                    if key not in shown_calls:
                        shown_calls.add(key)
                        console.print(f"  [dim cyan]{event.author}[/dim cyan] [yellow]->[/yellow] [bold yellow]{call.name}[/bold yellow]([dim]{call.args}[/dim])")

            # Function responses
            responses = event.get_function_responses()
            if responses and not event.partial:
                for resp in responses:
                    console.print(f"  [dim cyan]{resp.name}[/dim cyan] [green]->[/green] [bold green]{resp.response}[/bold green]")

            # Skip events we already processed (dedup by event id)
            if event.id in seen_thinking_ids:
                continue
            seen_thinking_ids.add(event.id)

            # Collect text from parts
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        if getattr(part, 'thought', None):
                            agent = event.author or "unknown"
                            thinking_by_agent.setdefault(agent, []).append(part.text)
                        elif not part.function_call and not part.function_response:
                            if event.partial:
                                answer_chunks.append(part.text)

        # Display thinking block (grouped by agent)
        if thinking_by_agent:
            console.print()
            for agent, chunks in thinking_by_agent.items():
                thinking_text = "".join(chunks).strip()
                if thinking_text:
                    console.print(Panel(
                        Text(thinking_text, style="dim italic"),
                        title=f"[dim magenta]{agent} thinking[/dim magenta]",
                        border_style="dim magenta",
                        padding=(0, 1),
                    ))

        # Display final answer
        if answer_chunks:
            answer_text = "".join(answer_chunks)
            console.print()
            console.print(Panel(
                Text(answer_text.strip(), style="bold white"),
                title="[bold green]answer[/bold green]",
                border_style="green",
                padding=(0, 1),
            ))

        console.print()


if __name__ == "__main__":
    asyncio.run(main())
