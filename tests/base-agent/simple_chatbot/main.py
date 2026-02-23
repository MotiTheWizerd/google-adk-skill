import asyncio
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

from google.adk.runners import Runner
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.sessions import InMemorySessionService
from google.genai import types
from .agent import root_agent


async def main():
    session_service = InMemorySessionService()
    run_config = RunConfig(streaming_mode=StreamingMode.SSE)
    runner = Runner(
        agent=root_agent,
        app_name="simple_chatbot",
        session_service=session_service,
    )

    session = await session_service.create_session(
        app_name="simple_chatbot",
        user_id="user",
    )

    print("Simple Chatbot (type 'exit' to quit)")
    print("-" * 40)

    while True:
        user_input = input("\nask: ")
        if user_input.strip().lower() == "exit":
            print("Goodbye!")
            break

        content = types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_input)],
        )

        print()
        async for event in runner.run_async(
            user_id="user",
            session_id=session.id,
            new_message=content,
            run_config=run_config,
        ):
            if event.partial and event.content and event.content.parts:
                if any(part.text for part in event.content.parts):
                    if not any(part.function_call for part in event.content.parts):
                        text = "".join(p.text or "" for p in event.content.parts)
                        print(text, end="", flush=True)
        print()


if __name__ == "__main__":
    asyncio.run(main())
