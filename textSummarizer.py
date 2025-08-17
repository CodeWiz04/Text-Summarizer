import streamlit as st
from transformers import pipeline
import time
import re

# Configure page settings
st.set_page_config(
    page_title="AI Text Summarizer",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for enhanced styling
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');
    
    /* Main app styling */
    .main > div {
        padding-top: 2rem;
    }
    
    /* Custom header styling */
    .header-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 20px;
        margin-bottom: 2rem;
        text-align: center;
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
    }
    
    .header-title {
        font-family: 'Poppins', sans-serif;
        font-size: 3rem;
        font-weight: 700;
        color: white;
        margin-bottom: 0.5rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    .header-subtitle {
        font-family: 'Poppins', sans-serif;
        font-size: 1.2rem;
        color: rgba(255,255,255,0.9);
        margin-bottom: 0;
    }
    
    /* Card styling */
    .card {
        background: white;
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        margin-bottom: 1.5rem;
        border: 1px solid rgba(0,0,0,0.05);
    }
    
    /* Input area styling */
    .stTextArea > div > div > textarea {
        border-radius: 10px;
        border: 2px solid #e1e5e9;
        font-family: 'Poppins', sans-serif;
        font-size: 16px;
        transition: all 0.3s ease;
    }
    
    .stTextArea > div > div > textarea:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 0.75rem 2rem;
        font-family: 'Poppins', sans-serif;
        font-weight: 600;
        font-size: 16px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
    }
    
    /* Summary output styling */
    .summary-container {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 2rem;
        border-radius: 15px;
        margin-top: 1rem;
        box-shadow: 0 5px 15px rgba(240, 147, 251, 0.3);
    }
    
    .summary-text {
        color: white;
        font-family: 'Poppins', sans-serif;
        font-size: 16px;
        line-height: 1.6;
        margin-bottom: 0;
    }
    
    /* Stats styling */
    .stats-container {
        display: flex;
        justify-content: space-around;
        margin: 1rem 0;
    }
    
    .stat-item {
        text-align: center;
        padding: 1rem;
        background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);
        border-radius: 10px;
        min-width: 120px;
    }
    
    .stat-number {
        font-size: 2rem;
        font-weight: 700;
        color: #333;
        font-family: 'Poppins', sans-serif;
    }
    
    .stat-label {
        font-size: 0.9rem;
        color: #666;
        font-family: 'Poppins', sans-serif;
    }
    
    /* Loading animation */
    .loading-container {
        display: flex;
        justify-content: center;
        align-items: center;
        padding: 2rem;
    }
    
    .loading-spinner {
        border: 4px solid #f3f3f3;
        border-top: 4px solid #667eea;
        border-radius: 50%;
        width: 40px;
        height: 40px;
        animation: spin 1s linear infinite;
    }
    
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    /* Sidebar styling */
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Hide Streamlit style */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display:none;}
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'summarizer' not in st.session_state:
    st.session_state.summarizer = None
if 'model_loaded' not in st.session_state:
    st.session_state.model_loaded = False

@st.cache_resource
def load_model():
    """Load the summarization model with caching"""
    try:
        return pipeline("summarization", model="allenai/led-base-16384")
    except Exception as e:
        st.error(f"Error loading model: {str(e)}")
        return pipeline("summarization")  # Fallback to default model

def count_words(text):
    """Count words in text"""
    return len(text.split())

def count_sentences(text):
    """Count sentences in text"""
    sentences = re.split(r'[.!?]+', text)
    return len([s for s in sentences if s.strip()])

def calculate_reading_time(text):
    """Calculate estimated reading time (assuming 200 words per minute)"""
    word_count = count_words(text)
    return max(1, round(word_count / 200))

# Header
st.markdown("""
<div class="header-container">
    <div class="header-title">🤖 AI Text Summarizer</div>
    <div class="header-subtitle">Transform lengthy texts into concise, meaningful summaries using advanced AI</div>
</div>
""", unsafe_allow_html=True)

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    
    # Input section
    st.markdown("### 📝 Input Your Text")
    st.markdown("*Paste your article, essay, or any text you'd like to summarize*")
    
    # Text input with example
    input_text = st.text_area(
        "",
        height=300,
        placeholder="Enter your text here... (minimum 50 words recommended for better results)",
        help="For best results, provide text with at least 100 words"
    )
    
    # Summary controls
    col_controls1, col_controls2 = st.columns(2)
    
    with col_controls1:
        min_length = st.slider("Minimum summary length", 50, 200, 100)
    
    with col_controls2:
        max_length = st.slider("Maximum summary length", 100, 300, 150)
    
    # Generate button
    generate_summary = st.button("✨ Generate Summary", use_container_width=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    
    st.markdown("### 📊 Text Statistics")
    
    if input_text:
        word_count = count_words(input_text)
        sentence_count = count_sentences(input_text)
        reading_time = calculate_reading_time(input_text)
        char_count = len(input_text)
        
        # Display stats
        st.markdown(f"""
        <div class="stats-container">
            <div class="stat-item">
                <div class="stat-number">{word_count}</div>
                <div class="stat-label">Words</div>
            </div>
        </div>
        <div class="stats-container">
            <div class="stat-item">
                <div class="stat-number">{sentence_count}</div>
                <div class="stat-label">Sentences</div>
            </div>
        </div>
        <div class="stats-container">
            <div class="stat-item">
                <div class="stat-number">{reading_time}</div>
                <div class="stat-label">Min Read</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Character count with color coding
        char_color = "green" if char_count > 500 else "orange" if char_count > 200 else "red"
        st.markdown(f"**Characters:** <span style='color: {char_color}'>{char_count}</span>", unsafe_allow_html=True)
        
        # Quality indicator
        if word_count >= 100:
            st.success("✅ Good length for summarization")
        elif word_count >= 50:
            st.warning("⚠️ Consider adding more content")
        else:
            st.error("❌ Text too short for effective summarization")
    else:
        st.info("Enter text to see statistics")
    
    st.markdown('</div>', unsafe_allow_html=True)

# Summary generation
if generate_summary:
    if not input_text or input_text.strip() == "":
        st.error("⚠️ Please enter some text to summarize!")
    elif count_words(input_text) < 20:
        st.error("⚠️ Text is too short. Please provide at least 20 words for meaningful summarization.")
    else:
        # Loading state
        with st.spinner("🔄 Loading AI model and generating summary..."):
            # Load model if not already loaded
            if not st.session_state.model_loaded:
                st.session_state.summarizer = load_model()
                st.session_state.model_loaded = True
            
            progress_bar = st.progress(0)
            for i in range(100):
                time.sleep(0.01)
                progress_bar.progress(i + 1)
            
            try:
                # Generate summary
                # In your summarization section, replace:
                summary = st.session_state.summarizer(
                input_text, 
                max_length=max_length,
                min_length=max(min_length, int(max_length * 0.8)),  # Ensure min is close to max
                do_sample=False,
                early_stopping=True,
                num_beams=4
           )
                
                summary_text = summary[0]['summary_text']
                
                # Display summary with beautiful styling
                st.markdown(f"""
                <div class="summary-container">
                    <h3 style="color: white; margin-bottom: 1rem;">🎯 Generated Summary</h3>
                    <p class="summary-text">{summary_text}</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Summary statistics
                col_sum1, col_sum2, col_sum3 = st.columns(3)
                
                original_words = count_words(input_text)
                summary_words = count_words(summary_text)
                compression_ratio = round((1 - summary_words / original_words) * 100, 1)
                
                with col_sum1:
                    st.metric("Original Words", original_words)
                
                with col_sum2:
                    st.metric("Summary Words", summary_words)
                
                with col_sum3:
                    st.metric("Compression", f"{compression_ratio}%")
                
                # Success message
                st.success(f"✅ Summary generated successfully! Reduced text by {compression_ratio}%")
                
                # Download option
                st.download_button(
                    label="📥 Download Summary",
                    data=summary_text,
                    file_name="ai_summary.txt",
                    mime="text/plain"
                )
                
            except Exception as e:
                st.error(f"❌ Error generating summary: {str(e)}")
                st.info("💡 Try with a shorter text or check your internet connection.")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; font-family: 'Poppins', sans-serif; padding: 1rem;">
    <p>🚀 Powered by Transformers & Streamlit | Built with ❤️ for AI-powered text processing</p>
    <p><small>💡 Tip: For best results, use text with 100+ words and clear structure</small></p>
</div>
""", unsafe_allow_html=True)

# Sidebar with additional options
with st.sidebar:
    st.markdown("### 🛠️ Model Settings")
    
    model_info = st.expander("ℹ️ About the Model")
    with model_info:
        st.write("""
        **Model:** LED (Longformer Encoder-Decoder)
        
        **Capabilities:**
        - Handles long documents (up to 16,384 tokens)
        - Extractive and abstractive summarization
        - Multiple language support
        
        **Best for:**
        - Academic papers
        - News articles
        - Research documents
        - Long-form content
        """)
    
    st.markdown("### 📋 Example Texts")
    
    if st.button("📰 Load News Article Example"):
        example_text = """
        Scientists have made a groundbreaking discovery in renewable energy technology. A new type of solar cell that can generate electricity even in low-light conditions has been developed by researchers at a leading university. The breakthrough involves a novel material that can capture a broader spectrum of light, including infrared radiation. This innovation could revolutionize solar energy adoption in regions with limited sunlight. The researchers believe this technology could increase solar panel efficiency by up to 40% compared to traditional silicon-based cells. Commercial applications are expected within the next five years, potentially making solar energy more accessible and cost-effective worldwide.
        """
        st.session_state.example_text = example_text
    
    if st.button("📚 Load Academic Example"):
        example_text = """
        Machine learning has emerged as a transformative technology across various industries, fundamentally changing how organizations process data and make decisions. The rapid advancement in computational power, coupled with the availability of vast datasets, has enabled the development of sophisticated algorithms capable of learning complex patterns. Deep learning, a subset of machine learning, has shown remarkable success in areas such as image recognition, natural language processing, and predictive analytics. However, the implementation of machine learning systems requires careful consideration of ethical implications, data privacy, and algorithmic bias. Organizations must establish robust frameworks for responsible AI deployment to ensure that these powerful tools benefit society while minimizing potential risks.
        """
        st.session_state.example_text = example_text

# Auto-populate text area if example is selected
if 'example_text' in st.session_state:
    st.rerun()