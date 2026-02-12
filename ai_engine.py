import openai
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get API key from environment variable
API_KEY = os.getenv("OPENAI_API_KEY")
if not API_KEY:
    raise ValueError("OPENAI_API_KEY not found in environment variables. Please create a .env file with your API key.")

CLIENT = openai.Client(api_key=API_KEY)

class AIEngine:
    def __init__(self):
        self.history = [
            {"role": "system", "content": "You are a helpful DevOps assistant integrated into a terminal. You help fix commands and explain errors."}
        ]

    def chat(self, user_input):
        """Standard chat with the AI"""
        self.history.append({"role": "user", "content": user_input})
        
        try:
            response = CLIENT.chat.completions.create(
                model="gpt-3.5-turbo", # Or "llama3" if using Ollama
                messages=self.history,
                max_tokens=200
            )
            reply = response.choices[0].message.content
            self.history.append({"role": "assistant", "content": reply})
            return reply
        except Exception as e:
            return f"AI Error: {str(e)}"

    def suggest_fix(self, error_log, current_command):
        """Analyzes an error and suggests a fix"""
        prompt = f"""
        The user ran: '{current_command}'
        The terminal output error was:
        {error_log}
        
        Suggest a single, corrected shell command to fix this. Do not explain, just give the command.
        """
        
        try:
            response = CLIENT.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=50
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"echo 'AI Error: {str(e)}'"