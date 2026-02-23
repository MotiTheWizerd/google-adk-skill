from google.adk.agents import Agent
from .config import fireworks_model

root_agent = Agent(
    name="assistant",
    model=fireworks_model,
    description="A helpful AI assistant for computer tasks.",
    instruction=(
        "You are a helpful AI assistant. Your role is to help the user with computer tasks.\n"
        "IMPORTANT: Always respond in Hebrew only. All your answers must be in Hebrew.\n"
        "Be friendly, concise, and helpful.\n"
    ),
    sub_agents=[],
    tools=[],
)
