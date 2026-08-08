import os
from dotenv import load_dotenv
import google.generativeai as genai


# Load .env
load_dotenv()

API_KEY = os.getenv("GOOGLE_API_KEY")

if not API_KEY:
    print("ERROR: GOOGLE_API_KEY not found.")
    print("Create a .env file and add:")
    print("GOOGLE_API_KEY=your_api_key")
    exit()


genai.configure(api_key=API_KEY)


print("=" * 60)
print("ORBIT-X - AVAILABLE GEMINI MODELS")
print("=" * 60)


try:

    for model in genai.list_models():

        print()
        print("MODEL:", model.name)

        print(
            "GENERATE CONTENT:",
            "generateContent" in model.supported_generation_methods
        )

        print(
            "EMBED CONTENT:",
            "embedContent" in model.supported_generation_methods
        )

        print("-" * 60)

except Exception as e:

    print("Unable to retrieve models.")
    print("Error:", e)