from google import genai
from ai.genai_client import client
models = client.models.list()

print("Available Models:\n")

for model in models:
    print(model.name)
