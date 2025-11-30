from langchain.prompts import PromptTemplate
from .llm_client import LLMClient

class Agent:
    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

class IdeaGenerator(Agent):
    def generate_ideas(self, topic, count=3):
        template = """
        You are a creative content strategist. 
        Generate {count} engaging blog post or social media content ideas based on the topic: '{topic}'.
        For each idea, provide a catchy title and a brief 1-sentence summary.
        Format the output as a numbered list.
        """
        prompt = PromptTemplate(
            input_variables=["count", "topic"],
            template=template
        )
        formatted_prompt = prompt.format(count=count, topic=topic)
        return self.llm.generate_text(formatted_prompt)

class ContentWriter(Agent):
    def write_draft(self, title, outline, tone="Informative", length="Short"):
        template = """
        You are an expert content writer.
        Write a {length} blog post/article with the title: '{title}'.
        
        Tone: {tone}
        
        Outline/Context:
        {outline}
        
        Ensure the content is engaging, well-structured with headings, and easy to read.
        """
        prompt = PromptTemplate(
            input_variables=["length", "title", "tone", "outline"],
            template=template
        )
        formatted_prompt = prompt.format(length=length, title=title, tone=tone, outline=outline)
        return self.llm.generate_text(formatted_prompt)

class ContentEditor(Agent):
    def edit_content(self, draft, focus="Clarity"):
        template = """
        You are a professional editor.
        Review the following draft and improve it for {focus}.
        Fix any grammatical errors, improve flow, and ensure the tone is consistent.
        
        Draft:
        {draft}
        
        Return the polished version of the content.
        """
        prompt = PromptTemplate(
            input_variables=["focus", "draft"],
            template=template
        )
        formatted_prompt = prompt.format(focus=focus, draft=draft)
        return self.llm.generate_text(formatted_prompt)
