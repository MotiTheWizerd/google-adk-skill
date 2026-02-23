from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm


fireworks_model = LiteLlm(
    model="openai/accounts/fireworks/models/gpt-oss-20b",
    api_base="https://api.fireworks.ai/inference/v1",
)


def add_numbers(a: float, b: float) -> dict:
    """Adds two numbers together.

    Args:
        a: The first number.
        b: The second number.

    Returns:
        dict: The result of the addition.
    """
    result = a + b
    return {"operation": "addition", "a": a, "b": b, "result": result}


def subtract_numbers(a: float, b: float) -> dict:
    """Subtracts the second number from the first.

    Args:
        a: The number to subtract from.
        b: The number to subtract.

    Returns:
        dict: The result of the subtraction.
    """
    result = a - b
    return {"operation": "subtraction", "a": a, "b": b, "result": result}


def multiply_numbers(a: float, b: float) -> dict:
    """Multiplies two numbers together.

    Args:
        a: The first number.
        b: The second number.

    Returns:
        dict: The result of the multiplication.
    """
    result = a * b
    return {"operation": "multiplication", "a": a, "b": b, "result": result}


addition_agent = Agent(
    name="addition_agent",
    model=fireworks_model,
    description="Adds two numbers together. Use for any addition or sum request.",
    instruction="You are a math assistant for addition. Use the add_numbers tool to compute the sum.",
    tools=[add_numbers],
)

subtraction_agent = Agent(
    name="subtraction_agent",
    model=fireworks_model,
    description="Subtracts one number from another. Use for any subtraction or difference request.",
    instruction="You are a math assistant for subtraction. Use the subtract_numbers tool to compute the difference.",
    tools=[subtract_numbers],
)

multiplication_agent = Agent(
    name="multiplication_agent",
    model=fireworks_model,
    description="Multiplies two numbers together. Use for any multiplication or product request.",
    instruction="You are a math assistant for multiplication. Use the multiply_numbers tool to compute the product.",
    tools=[multiply_numbers],
)

root_agent = Agent(
    name="math_team",
    model=fireworks_model,
    description="A math team that routes to specialized agents for arithmetic operations.",
    instruction=(
        "You are a math team router. Based on the user's request:\n"
        "- For addition (e.g. 3+3), delegate to addition_agent.\n"
        "- For subtraction (e.g. 2-2), delegate to subtraction_agent.\n"
        "- For multiplication (e.g. 10*10), delegate to multiplication_agent.\n"
        "For general conversation, respond directly."
    ),
    sub_agents=[addition_agent, subtraction_agent, multiplication_agent],
)
