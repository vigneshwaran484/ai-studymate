"""Check that the Groq API key works. Run: python test_llm.py"""

import os
import sys

from dotenv import load_dotenv
from groq import Groq, GroqError

DEFAULT_MODEL = "openai/gpt-oss-20b"


def main():
    load_dotenv()  # copies the values in .env into environment variables

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        sys.exit("GROQ_API_KEY is empty. Add it to the .env file first.")

    client = Groq(api_key=api_key)
    model = os.getenv("GROQ_MODEL") or DEFAULT_MODEL

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "user", "content": "In one sentence, what is photosynthesis?"}
            ],
        )
    except GroqError as error:
        sys.exit(f"Groq request failed: {error}")

    print(f"Model: {model}")
    print(f"Reply: {response.choices[0].message.content}")


if __name__ == "__main__":
    main()
