import textstat
import random

def calculate_readability(text):
    """
    Calculates the Flesch Reading Ease score.
    Returns a score and a qualitative description.
    """
    try:
        score = textstat.flesch_reading_ease(text)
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
    Estimates uniqueness. 
    Since we don't have a real plagiarism API, we'll use a heuristic 
    or ask the LLM to self-evaluate if it thinks the content is generic.
    For this demo, we will simulate a score based on sentence variation 
    and ask LLM for a 'originality' check if client is provided.
    """
    # Simple heuristic: check for repetition of phrases (mock implementation)
    # In a real app, this would call an API like Copyscape or Turnitin.
    
    if not text:
        return 0, "No content"

    # Mock uniqueness score for demo purposes (randomized for variability in demo)
    # In production, replace with actual API call.
    base_score = 85 + (len(text) % 15) 
    
    if llm_client:
        # Ask LLM to rate the originality/creativity
        prompt = f"Rate the originality and creativity of the following text on a scale of 1-100. Return only the number.\n\nText: {text[:500]}..."
        try:
            rating = llm_client.generate_text(prompt, temperature=0.0)
            if rating.strip().isdigit():
                return int(rating.strip()), "AI Rated"
        except:
            pass
            
    return base_score, "Estimated (No external API)"
