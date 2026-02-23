import asyncio
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

from google.adk.runners import Runner
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.sessions import InMemorySessionService
from google.genai import types

from .config import APP_NAME, USER_ID
from .agent import root_agent
from .tools.tts import speak_text
from .ui import (
    console,
    print_header,
    print_tool_call,
    print_tool_result,
    print_thinking,
    print_answer,
)


async def process_events(runner, session_id, content, run_config):
    thinking_by_agent = {}
    answer_chunks = []
    shown_calls = set()
    seen_event_ids = set()

    async for event in runner.run_async(
        user_id=USER_ID,
        session_id=session_id,
        new_message=content,
        run_config=run_config,
    ):
        # Function calls (non-partial only)
        calls = event.get_function_calls()
        if calls and not event.partial:
            for call in calls:
                key = f"{event.author}->{call.name}"
                if key not in shown_calls:
                    shown_calls.add(key)
                    print_tool_call(event.author, call.name, call.args)

        # Function responses (non-partial only)
        responses = event.get_function_responses()
        if responses and not event.partial:
            for resp in responses:
                print_tool_result(resp.name, resp.response)

        # Dedup by event id
        if event.id in seen_event_ids:
            continue
        seen_event_ids.add(event.id)

        # Collect text from parts
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    if getattr(part, "thought", None):
                        agent = event.author or "unknown"
                        thinking_by_agent.setdefault(agent, []).append(part.text)
                    elif not part.function_call and not part.function_response:
                        if event.partial:
                            answer_chunks.append(part.text)

    print_thinking(thinking_by_agent)
    print_answer(answer_chunks)

    # TTS: speak the final answer
    full_answer = "".join(answer_chunks).strip()
    if full_answer:
        await speak_text(full_answer)

    console.print()


async def main():
    session_service = InMemorySessionService()
    run_config = RunConfig(streaming_mode=StreamingMode.SSE)

    runner = Runner(
        agent=root_agent,
        app_name=APP_NAME,
        session_service=session_service,
    )

    session = await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
    )

    print_header()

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

        await process_events(runner, session.id, content, run_config)


if __name__ == "__main__":
    asyncio.run(main())
