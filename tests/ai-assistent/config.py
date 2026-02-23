from google.adk.models.lite_llm import LiteLlm

APP_NAME = "ai-assistent"
USER_ID = "user"

# Fireworks gpt-oss-20b -- our go-to model
fireworks_model = LiteLlm(
    model="openai/accounts/fireworks/models/gpt-oss-20b",
    api_base="https://api.fireworks.ai/inference/v1",
)
