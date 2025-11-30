import textstat
import random

def calculate_readability(text):
    """
    Calculates the Flesch Reading Ease score.
    Returns a score and a qualitative description.
    """
    try:
        score = round(textstat.flesch_reading_ease(text), 1)
        if score > 90:
            level = "Very Easy"
        elif score > 80:
            level = "Easy"
        elif score > 70:
            level = "Fairly Easy"
        elif score > 60:
            level = "Standard"
        elif score > 50:
            level = "Fairly Difficult"
        elif score > 30:
            level = "Difficult"
        else:
            level = "Very Difficult"
        return score, level
    except Exception:
        return 0, "N/A"

def estimate_uniqueness(text, llm_client=None):
    """
    Estimates uniqueness using the LLM as a critic.
    It analyzes the text for clichés, repetition, and 'AI-sounding' patterns.
    """
    if not text:
        return 0, "No content"

    if llm_client:
        # Ask LLM to rate the originality/creativity
        template = """
        Analyze the following text for originality.
        Check for:
        1. Overused clichés and buzzwords.
        2. Repetitive sentence structures.
        3. Generic or "robotic" phrasing.
        
        Rate the text on a scale of 0-100 where:
        - 0-40: Very generic, repetitive, clearly AI-generated.
        - 41-70: Standard quality, some clichés but readable.
        - 71-100: Highly original, unique voice, creative.
        
        Return ONLY the number.
        
        Text:
        {text}
        """
        try:
            # We use the raw generate_text method which might need a formatted prompt string
            # depending on how the client is set up, but passing the string directly works 
            # if the client expects a string.
            # Since we refactored to LangChain, let's use the client's generate_text 
            # which wraps invoke().
            prompt = template.format(text=text[:2000]) # Limit context
            rating_str = llm_client.generate_text(prompt, temperature=0.0)
            
            # Extract number from response (handle potential extra text)
            import re
            match = re.search(r'\d+', rating_str)
            if match:
                score = int(match.group())
                # Clamp score between 0 and 100
                score = max(0, min(100, score))
                
                if score > 70:
                    label = "High Unique"
                elif score > 40:
                    label = "Standard"
                else:
                    label = "Generic/AI"
                    
                return score, label
        except Exception as e:
            print(f"Error in uniqueness check: {e}")
            pass
            
    # Fallback if LLM fails or not provided
    return 50, "Estimated (Fallback)"
