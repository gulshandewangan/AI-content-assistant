import streamlit as st
import os
from src.llm_client import LLMClient
from src.agents import IdeaGenerator, ContentWriter, ContentEditor
from src.utils import calculate_readability, estimate_uniqueness

# Page Config
st.set_page_config(page_title="AI Content Studio", layout="wide")

# Title and Description
st.title("✨ AI-Powered Content Studio")
st.markdown("Generate, refine, and analyze content for your blog or social media.")

# Sidebar - Settings
with st.sidebar:
    st.header("⚙️ Settings")
    
    api_key = st.text_input("Google API Key", type="password", help="Enter your Gemini API Key")
    if not api_key:
        api_key = os.getenv("GOOGLE_API_KEY")
        if api_key:
            st.success("API Key loaded from environment")
        else:
            st.warning("Please enter your API Key to proceed.")

    model_name = st.selectbox(
        "Select Model",
        ["gemini-1.5-flash", "gemini-2.5-flash", "gemini-1.5-pro"],
        index=0
    )
    
    tone = st.selectbox("Tone", ["Informative", "Professional", "Creative", "Casual", "Humorous"])
    length = st.selectbox("Length", ["Short (Social Media)", "Medium (Blog Post)", "Long (In-depth Article)"])

# Initialize Session State
if "ideas" not in st.session_state:
    st.session_state.ideas = ""
if "selected_idea" not in st.session_state:
    st.session_state.selected_idea = ""
if "draft" not in st.session_state:
    st.session_state.draft = ""
if "final_content" not in st.session_state:
    st.session_state.final_content = ""

# Main App Logic
if api_key:
    try:
        llm_client = LLMClient(api_key=api_key, model_name=model_name)
        idea_gen = IdeaGenerator(llm_client)
        writer = ContentWriter(llm_client)
        editor = ContentEditor(llm_client)

        # Step 1: Idea Generation
        st.header("1. Topic & Ideas")
        topic = st.text_input("Enter a topic:", placeholder="e.g., The Future of Remote Work")
        
        if st.button("Generate Ideas"):
            with st.spinner("Brainstorming..."):
                st.session_state.ideas = idea_gen.generate_ideas(topic)
        
        if st.session_state.ideas:
            st.subheader("Generated Ideas:")
            st.markdown(st.session_state.ideas)
            
            st.session_state.selected_idea = st.text_area("Copy & Paste your favorite idea/outline here:", value=st.session_state.selected_idea)

        # Step 2: Drafting
        if st.session_state.selected_idea:
            st.header("2. Drafting")
            if st.button("Write Draft"):
                with st.spinner("Writing content..."):
                    st.session_state.draft = writer.write_draft(topic, st.session_state.selected_idea, tone, length)
            
            if st.session_state.draft:
                st.subheader("First Draft:")
                st.markdown(st.session_state.draft)

        # Step 3: Editing & Analysis
        if st.session_state.draft:
            st.header("3. Refinement & Analysis")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("Polish & Edit"):
                    with st.spinner("Polishing..."):
                        st.session_state.final_content = editor.edit_content(st.session_state.draft)
            
            if st.session_state.final_content:
                st.subheader("Final Polished Content:")
                st.markdown(st.session_state.final_content)
                
                # Metrics
                st.divider()
                st.header("📊 Content Metrics")
                
                readability_score, readability_level = calculate_readability(st.session_state.final_content)
                uniqueness_score, uniqueness_label = estimate_uniqueness(st.session_state.final_content, llm_client)
                
                m1, m2 = st.columns(2)
                m1.metric("Readability Score", f"{readability_score} ({readability_level})")
                m2.metric("Uniqueness Score", f"{uniqueness_score}/100", delta=uniqueness_label)

    except Exception as e:
        st.error(f"Error initializing LLM Client: {e}")

else:
    st.info("Please provide a Google API Key to start.")
