import streamlit as st
import requests
import json
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configure Streamlit page
st.set_page_config(
    page_title="CV Match Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API configuration
API_BASE_URL = "http://localhost:8000"

def check_api_health():
    """Check if the API is running and healthy."""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return response.status_code == 200, response.json() if response.status_code == 200 else None
    except requests.exceptions.RequestException as e:
        return False, str(e)

def get_candidates():
    """Get list of all candidates from the API."""
    try:
        response = requests.get(f"{API_BASE_URL}/candidates", timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            return None
    except requests.exceptions.RequestException as e:
        logger.error(f"Error getting candidates: {e}")
        return None

def match_job(job_description, n_results=5):
    """Send job matching request to the API."""
    try:
        payload = {
            "job_description": job_description,
            "n_results": n_results
        }
        response = requests.post(
            f"{API_BASE_URL}/match", 
            json=payload, 
            timeout=30
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"API error: {response.status_code} - {response.text}"}
            
    except requests.exceptions.RequestException as e:
        logger.error(f"Error matching job: {e}")
        return {"error": f"Connection error: {str(e)}"}

def main():
    """Main Streamlit application."""
    
    # Header
    st.title("🤖 CV Match Chatbot")
    st.markdown("An AI-powered recruiter assistant that matches job descriptions with candidate CVs")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # API health check
        st.subheader("API Status")
        is_healthy, health_data = check_api_health()
        
        if is_healthy:
            st.success("✅ API is running")
            if health_data:
                st.info(f"CVs in database: {health_data.get("cv_count", "Unknown")}")
        else:
            st.error("❌ API is not accessible")
            st.warning("Please make sure the FastAPI backend is running on port 8000")
            st.code("uvicorn main:app --reload --host 0.0.0.0 --port 8000")
        
        # Number of results
        n_results = st.slider("Number of results", min_value=1, max_value=10, value=5)
        
        # Show candidates
        st.subheader("📋 Available Candidates")
        candidates_data = get_candidates()
        if candidates_data:
            st.info(f"Total candidates: {candidates_data.get("total_count", 0)}")
            with st.expander("View all candidates"):
                for candidate in candidates_data.get("candidates", []):
                    st.write(f"• {candidate}")
        else:
            st.warning("Could not load candidates")
    
    # Main content
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("💼 Job Description")
        
        # Predefined job examples
        st.subheader("Quick Examples")
        example_jobs = [
            "Looking for a fullstack developer with React and Node.js experience",
            "Need a data scientist with Python and machine learning skills",
            "Seeking a frontend developer with React and JavaScript expertise",
            "Backend developer with Python Django and PostgreSQL experience",
            "DevOps engineer with Docker, Kubernetes, and AWS experience"
        ]
        
        selected_example = st.selectbox("Choose an example or write your own:", ["Custom"] + example_jobs)
        
        # Job description input
        if selected_example == "Custom":
            job_description = st.text_area(
                "Enter job description:",
                placeholder="Describe the role, required skills, and experience...",
                height=150
            )
        else:
            job_description = st.text_area(
                "Job description:",
                value=selected_example,
                height=150
            )
        
        # Match button
        if st.button("🔍 Find Best Candidates", type="primary", disabled=not is_healthy):
            if not job_description.strip():
                st.error("Please enter a job description")
            else:
                with st.spinner("Analyzing CVs and ranking candidates..."):
                    result = match_job(job_description, n_results)
                
                if "error" in result:
                    st.error(f"Error: {result["error"]}")
                else:
                    st.success("✅ Analysis complete!")
                    
                    # Display results
                    # Display results
                    st.header("🏆 Top Candidates")

                    candidates = result.get("candidates", [])
                    if candidates:
                        for i, candidate in enumerate(candidates, 1):
                            with st.container():
                                # Row: rank badge + name
                                col_rank, col_main = st.columns([1, 5])

                                with col_rank:
                                    score = candidate["score"]
                                    if score >= 7:
                                        badge_color = "🟢"
                                    elif score >= 5:
                                        badge_color = "🟡"
                                    else:
                                        badge_color = "🔴"
                                    st.markdown(f"### {i}. {badge_color}")
                                    st.markdown(f"**{score}/10**")

                                with col_main:
                                    st.markdown(f"### {candidate['name']}")

                                # ✅ Metrics row (separate, NOT nested inside col_main)
                                col_m1, col_m2, col_m3 = st.columns(3)
                                col_m1.metric("Match Score", f"{candidate['match_score']:.2f}")
                                col_m2.metric("Experience", f"{candidate['experience_years']} years")
                                col_m3.metric("Overall Score", f"{score}/10")

                                # CV preview
                                with st.expander("View CV Preview"):
                                    st.text(candidate.get("preview", "No preview available"))

                                st.divider()
                    else:
                        st.warning("No suitable candidates found for this job description.")

                        with col2:
                            st.header("💡 Tips")
                            st.markdown("""
                            **How to write effective job descriptions:**
                            
                            • Be specific about required skills  
                            • Mention programming languages  
                            • Include frameworks and tools  
                            • Specify experience level  
                            • Add domain knowledge requirements  
                            
                            **Example keywords that work well:**  
                            - Frontend: React, Angular, Vue, JavaScript  
                            - Backend: Python, Java, Node.js, Django  
                            - Data: Machine Learning, Python, R, SQL  
                            - DevOps: Docker, Kubernetes, AWS, CI/CD  
                            """)

                            st.header("📊 How Scoring Works")
                            st.markdown("""
                            **Scoring is based on:**  
                            
                            • **Skill Match (70%)**: How well candidate skills align with job requirements  
                            • **Experience (30%)**: Years of relevant experience  
                            
                            **Score Ranges:**  
                            - 🟢 7-10: Excellent match  
                            - 🟡 5-6.9: Good match  
                            - 🔴 0-4.9: Poor match  
                            """)

if __name__ == "__main__":
    main()

