import os
from openai import OpenAI
import google.generativeai as genai
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

class LLMProvider:
    def __init__(self):
        self.openrouter_key = os.getenv('OPENROUTER_API_KEY')
        if not self.openrouter_key:
            raise ValueError("OPENROUTER_API_KEY not found in .env file")
        
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=self.openrouter_key,
            timeout=60.0
        )
        
        self.model_list = [
            "openai/gpt-4o",
            "google/gemini-pro-1.5"
            ]
        self.idx = 0

    def call_llm(self, prompt, system_prompt="", max_tokens=2000, temperature=0.4):
        attempts = 0
        max_attempts = len(self.model_list)
        
        while attempts < max_attempts:
            current_model = self.model_list[self.idx]
            try:
                response = self.client.chat.completions.create(
                    model=current_model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=max_tokens,
                    temperature=temperature
                )
                return response.choices[0].message.content.strip()
            
            except Exception as e:
                print(f"model error {current_model}: {e}")
                self.idx = (self.idx + 1) % len(self.model_list)
                attempts += 1
        
        raise Exception("All models failed")
