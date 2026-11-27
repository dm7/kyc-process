"""Day 1: your first LLM API call.

Run:  python day01_first_call.py
Needs ANTHROPIC_API_KEY in a .env file (see .env.example).
"""
import os
import time

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
MODEL = os.getenv("MODEL", "claude-haiku-5-5")

client = Anthropic()  # reads ANTHROPIC_API_KEY from the environment

start = time.perf_counter()
response = client.messages.create(
    model=MODEL,
    max_tokens=300,
    system="You are a concise banking-domain assistant. Answer in 3 bullet points.",
    messages=[
        {"role": "user", "content": "What is KYC and why do banks need it?"}
    ],
)
elapsed = time.perf_counter() - start

print(response.content[0].text)
print("\n--- What happened under the hood ---")
print(f"Model:          {response.model}")
print(f"Input tokens:   {response.usage.input_tokens}")
print(f"Output tokens:  {response.usage.output_tokens}")
print(f"Stop reason:    {response.stop_reason}")
print(f"Latency:        {elapsed:.2f}s")
