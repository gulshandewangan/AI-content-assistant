import os
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type, RetryError
from google.api_core import exceptions

load_dotenv()

class LLMClient:
    def __init__(self, api_key=None, model_name="gemini-2.5-flash"):
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("API Key not found. Please provide it or set GOOGLE_API_KEY in .env")
        
        self.model_name = model_name
        self.llm = ChatGoogleGenerativeAI(
            model=self.model_name,
            google_api_key=self.api_key,
            temperature=0.7
        )

    @retry(
        retry=retry_if_exception_type(exceptions.ResourceExhausted),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=2, min=4, max=20)
    )
    def _generate_content_with_retry(self, prompt, temperature=None):
        # Update temperature if provided, otherwise use default
        if temperature is not None:
            self.llm.temperature = temperature
        
        return self.llm.invoke(prompt)

    def generate_text(self, prompt, temperature=0.7):
        try:
            response = self._generate_content_with_retry(prompt, temperature)
            return response.content
        except RetryError:
            return "Error: The API is currently overloaded or you have exceeded your quota. Please try again in a few minutes."
        except exceptions.ResourceExhausted:
            return "Error: Quota exceeded. Please check your API plan."
        except Exception as e:
            return f"Error generating content: {str(e)}"

    def set_model(self, model_name):
        self.model_name = model_name
        self.llm = ChatGoogleGenerativeAI(
            model=self.model_name,
            google_api_key=self.api_key,
            temperature=self.llm.temperature
        )
