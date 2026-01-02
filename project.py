import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv
from fpdf import FPDF

# Load environment variables
load_dotenv()

# --- PDF Generation Function ---
def create_pdf(text):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    # Handle basic unicode issues via latin-1 encoding
    normalized_text = text.encode('latin-1', 'replace').decode('latin-1')
    
    for line in normalized_text.split('\n'):
        pdf.multi_cell(0, 10, txt=line)
        
    return pdf.output(dest='S').encode('latin-1')


# --- Page Config ---
st.set_page_config(
    page_title="Agentic Blog Planner",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Custom CSS for Aesthetics ---
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #4A90E2;
        text-align: center;
        font-weight: 700;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .stButton>button {
        width: 100%;
        background-color: #4A90E2;
        color: white;
        height: 3rem;
        font-size: 1.1rem;
        border-radius: 8px;
    }
    .stButton>button:hover {
        background-color: #357ABD;
        color: white;
    }
    .output-box {
        background-color: #f9f9f9;
        padding: 20px;
        border-radius: 10px;
        border: 1px solid #ddd;
    }
</style>
""", unsafe_allow_html=True)

# --- Sidebar Configuration ---
with st.sidebar:
    st.header("⚙️ Settings")
    
    # API Key Input
    api_key = st.text_input("Enter Gemini API Key", type="password", help="Get your key from https://aistudio.google.com/")
    
    if not api_key:
        # Check environment variable
        api_key = os.getenv("GEMINI_API_KEY")
        if api_key:
            st.success("API Key loaded from environment")

    # --- Model Debugging ---
    if api_key:
        if st.checkbox("Show Available Models (Debug)"):
            try:
                genai.configure(api_key=api_key)
                models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
                st.write(models)
            except Exception as e:
                st.error(f"Error listing models: {e}")
    
    st.markdown("---")
    st.markdown("### 🤖 Model Selection")
    model_name = st.selectbox(
        "Select Model", 
        ["gemini-2.0-flash-exp", "gemini-1.5-flash", "gemini-1.5-pro", "gemini-pro", "gemini-1.0-pro"],
        index=3
    )

    st.markdown("---")
    st.markdown("### 🧩 Mode")
    mode = st.radio("Select Output Style", ["Standard Blog Plan", "Variant Mode (3 Styles)"])
    
    st.markdown("---")
    safe_mode = st.checkbox("🛡️ Plagiarism-Safe Rewrite Mode")
    if safe_mode:
        st.caption("Ensures extra unique phrasing and avoids common AI clichés.")
    
    st.markdown("---")
    st.info("Built with ❤️ using Streamlit & Gemini")

# --- Session State for History ---
if "history" not in st.session_state:
    st.session_state.history = []

# --- Sidebar History ---
with st.sidebar:
    st.markdown("---")
    st.markdown("### 📜 History")
    if st.session_state.history:
        for item in reversed(st.session_state.history):
            st.text(f"• {item}")
    else:
        st.caption("No history yet.")

# --- Main Interface ---
st.markdown('<div class="main-header">📝 Agentic Blog Content Planner</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Generate high-quality, SEO-friendly blog ideas and structured outlines in seconds.</div>', unsafe_allow_html=True)

# User Input
topic = st.text_input("Enter your blog topic:", placeholder="e.g., The Future of AI in Content Marketing")

# Prompt Templates
SYSTEM_PROMPT = """You are an expert blog content planner, SEO strategist, and content writer.
Your task is to generate high-quality, original, SEO-friendly blog ideas and structured outlines.

Rules:
- Do NOT copy content from the web
- Avoid plagiarism
- Keep tone professional and simple
- Use short and clear language
- Return structured sections as requested
- Do not include unnecessary explanation
"""

STANDARD_PROMPT_TEMPLATE = """
Generate a blog plan for the topic:

Topic: {topic}

Provide the following:

1) 5 Unique Blog Title Ideas
- Each title should be SEO-friendly
- Keep under 70 characters
- Avoid clickbait

2) SEO Keywords
- Primary keyword
- 6–10 supporting keywords
- Keyword difficulty (Low / Medium / High)

3) Blog Outline (Section-Wise)
- H1 (Main Title)
- H2 sections
- H3 sub-sections (where useful)
- Include bullet points under each section

4) Intro Paragraph
- 120–160 words
- Simple and engaging tone
- Explain what the article will cover
- Avoid repeating the title

5) Target Audience
- Who the article is helpful for
- Industry / learner / business type

6) Suggested Writing Tone
- Choose from (informative, conversational, professional, beginner-friendly)

7) Meta Description
- SEO-optimized summary (150-160 characters)

8) Estimated Reading Time
- Based on the outline depth

Return the response in clean structured format (Markdown).
Do not add extra commentary.
"""

VARIANT_PROMPT_TEMPLATE = """
Generate 3 outline variations for the topic: {topic}

1) Beginner friendly
2) Technical / advanced
3) Business / practical use-case

Keep all sections structured and concise.
"""

# --- Generation Logic ---
def generate_content(topic, api_key, is_variant, model_name, safe_mode):
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(model_name)
        
        prompt_template = VARIANT_PROMPT_TEMPLATE if is_variant else STANDARD_PROMPT_TEMPLATE
        final_prompt = prompt_template.format(topic=topic)
        
        # Combine System Prompt + User Prompt
        full_prompt = f"{SYSTEM_PROMPT}\n\n{final_prompt}"
        
        if safe_mode:
            full_prompt += "\n\nCRITICAL INSTRUCTION: STICTLY AVOID PLAGIARISM. REWRITE ALL COMMON PHRASES. USE UNIQUE METAPHORS AND SENTENCE STRUCTURES. ENSURE 100% ORIGINALITY."
        
        with st.spinner(f'🤖 Analyzing with {model_name}...'):
            response = model.generate_content(full_prompt)
            return response.text
    except Exception as e:
        error_msg = str(e)
        if "404" in error_msg:
            try:
                # 1. Get list of actually available models
                available_models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
                
                if available_models:
                    # 2. Pick the first available one (e.g., models/gemini-1.5-flash)
                    fallback_model = available_models[0].name if hasattr(available_models[0], 'name') else available_models[0]
                    
                    st.warning(f"⚠️ The selected model ({model_name}) is not available with your API key. Auto-switching to: {fallback_model}...")
                    
                    model = genai.GenerativeModel(fallback_model)
                    response = model.generate_content(full_prompt)
                    
                    # Check if response was blocked
                    if not response.parts and response.prompt_feedback:
                         return f"Error: The AI blocked the response due to safety concerns.\nReason: {response.prompt_feedback}"

                    return response.text
                else:
                    return f"Error: {e}\n\nWe tried to list available models for your key, but found NONE that support 'generateContent'. Please check your API key validity."
            
            except Exception as fallback_error:
                return f"Error: {e}\n\nAuto-fallback also failed: {fallback_error}"
        
        return f"Error: {e}\n\nTip: Try selecting a different model from the sidebar or check your API key permissions."

# --- Mock Generation (for demo without Key) ---
def mock_generate_content(topic):
    import time
    time.sleep(2)
    return f"""
    ### **(MOCK OUTPUT - PROVIDE API KEY FOR REAL AI)**
    
    # Blog Plan: {topic}
    
    ## Titles
    1. The Ultimate Guide to {topic}
    2. How {topic} is Changing the Industry
    3. 5 Secrets About {topic} You Didn't Know
    4. {topic}: A Comprehensive Overview
    5. Mastering {topic} in 2024
    
    ## SEO Keywords
    **Primary:** {topic}
    **Secondary:** related keyword 1, related keyword 2, guide, tips, tutorial
    **Difficulty:** Medium
    
    ## Outline
    ### H1: Unlocking the Power of {topic}
    ### H2: What is {topic}?
    - Definition and core concepts
    - History and evolution
    ### H2: Why is {topic} Important?
    - Benefits for businesses
    - Personal advantages
    
    ## Intro
    In this article, we dive deep into {topic}...

    ## Meta Description
    Discover the secrets of {topic} in this comprehensive guide. Learn why it matters and how to leverage it for success today!

    ## Estimated Reading Time
    5-7 minutes
    """

# Action
if st.button("🚀 Generate Blog Plan"):
    if not topic:
        st.warning("Please enter a topic first.")
    else:
        if api_key:
            result = generate_content(topic, api_key, mode == "Variant Mode (3 Styles)", model_name, safe_mode)
            st.markdown("### ✨ Generated Plan")
            st.markdown("---")
            st.markdown(result)
            
            # Add to history
            if topic not in st.session_state.history:
                st.session_state.history.append(topic)
            
            # Download Buttons
            col1, col2 = st.columns(2)
            
            with col1:
                st.download_button(
                    label="📥 Download Plan (Text)",
                    data=result,
                    file_name=f"blog_plan_{topic.replace(' ', '_').lower()}.txt",
                    mime="text/plain"
                )
            
            with col2:
                pdf_bytes = create_pdf(result)
                st.download_button(
                    label="📄 Download Plan (PDF)",
                    data=pdf_bytes,
                    file_name=f"blog_plan_{topic.replace(' ', '_').lower()}.pdf",
                    mime="application/pdf"
                )
        else:
            st.warning("No API Key provided. Showing DUMMY output.")
            result = mock_generate_content(topic)
            st.markdown(result)
