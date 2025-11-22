import os
import google.generativeai as genai
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type, RetryError
from google.api_core import exceptions

load_dotenv()

class LLMClient:
    def __init__(self, api_key=None, model_name="gemini-1.5-flash"):
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("API Key not found. Please provide it or set GOOGLE_API_KEY in .env")
        
        genai.configure(api_key=self.api_key)
        self.model_name = model_name
        self.model = genai.GenerativeModel(self.model_name)

    @retry(
        retry=retry_if_exception_type(exceptions.ResourceExhausted),
        stop=stop_after_attempt(3), # Reduced to 3 to fail faster if it's persistent
        wait=wait_exponential(multiplier=2, min=4, max=20)
    )
    def _generate_content_with_retry(self, prompt, temperature):
        return self.model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=temperature
            )
        )

    def generate_text(self, prompt, temperature=0.7):
        try:
            response = self._generate_content_with_retry(prompt, temperature)
            return response.text
        except RetryError:
            return "Error: The API is currently overloaded or you have exceeded your quota. Please try again in a few minutes."
        except exceptions.ResourceExhausted:
            return "Error: Quota exceeded. Please check your API plan."
        except Exception as e:
            return f"Error generating content: {str(e)}"

    def set_model(self, model_name):
        self.model_name = model_name
        self.model = genai.GenerativeModel(self.model_name)
