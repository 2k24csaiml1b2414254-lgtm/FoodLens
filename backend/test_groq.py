import os

from dotenv import load_dotenv
from groq import Groq


load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found")


client = Groq(api_key=api_key)


response = client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[
        {
            "role": "user",
            "content": "Reply with exactly: FoodLens AI is working"
        }
    ],
    temperature=0
)


print()
print("========== GROQ TEST ==========")
print()

print(response.choices[0].message.content)

print()
print("===============================")