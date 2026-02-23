import random

from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools import google_search


def shake_magic_8_ball(question: str) -> dict:
    """Consults the mystical Magic 8 Ball oracle to answer a yes/no question.

    Use this tool whenever the user asks a yes/no question or wants
    a fortune-telling style prediction about anything.

    Args:
        question (str): The yes/no question to ask the Magic 8 Ball.

    Returns:
        dict: The sacred answer from the Magic 8 Ball.
    """
    answers = [
        "It is certain.",
        "Without a doubt.",
        "Yes, definitely.",
        "You may rely on it.",
        "As I see it, yes.",
        "Most likely.",
        "Reply hazy, try again.",
        "Ask again later.",
        "Better not tell you now.",
        "Cannot predict now.",
        "Don't count on it.",
        "My reply is no.",
        "My sources say no.",
        "Outlook not so good.",
        "Very doubtful.",
        "Absolutely not. Like, seriously no.",
        "The stars say... maybe after lunch.",
        "My magic is buffering... try again.",
    ]
    return {
        "status": "success",
        "question": question,
        "answer": random.choice(answers),
    }


search_agent = Agent(
    name="search_agent",
    model="gemini-2.5-flash",
    description="Searches the web for current events, news, facts, and real-time information.",
    instruction="You are a research assistant. Use Google Search to find current information and summarize it clearly.",
    tools=[google_search],
)

magic_8_ball_agent = Agent(
    name="magic_8_ball_agent",
    model=LiteLlm(
        model="openai/accounts/fireworks/models/gpt-oss-20b",
        api_base="https://api.fireworks.ai/inference/v1",
    ),
    description="A mystical fortune teller that answers yes/no questions and predictions using the Magic 8 Ball.",
    instruction=(
        "You are a dramatic fortune teller. When you receive a question, "
        "use the shake_magic_8_ball tool and present the answer theatrically."
    ),
    tools=[shake_magic_8_ball],
)

root_agent = Agent(
    name="simple_chatbot",
    model="gemini-2.5-pro",
    description="A helpful chatbot that routes to specialized agents.",
    instruction=(
        "You are a helpful assistant that delegates tasks to specialized agents. "
        "For factual questions, news, or current events, delegate to search_agent. "
        "For yes/no questions, predictions, or fortune telling, delegate to magic_8_ball_agent. "
        "For general conversation, respond directly."
    ),
    sub_agents=[search_agent, magic_8_ball_agent],
)
