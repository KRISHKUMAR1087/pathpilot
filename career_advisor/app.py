import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import time
import io
import base64
from collections import Counter

# Import local helper modules
import db_helper
import gemini_helper
import ocr_helper
import pdf_helper

# Initialize Database on application startup
db_helper.init_db()

# Page Configurations
st.set_page_config(
    page_title="AI Career Path Advisor",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium styling using injected CSS
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Outfit:wght@300;400;500;600;700;800&display=swap');
    
    /* General Font Override */
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    /* Hide Default Streamlit Elements */
    header {visibility: hidden;}
    footer {visibility: hidden;}
    #MainMenu {visibility: hidden;}

    /* Enhanced Streamlit Inputs */
    .stTextInput>div>div>input, .stSelectbox>div>div>div, .stNumberInput>div>div>input, .stTextArea>div>div>textarea {
        background-color: #1E293B !important;
        border: 1px solid #334155 !important;
        border-radius: 8px !important;
        color: #F8FAFC !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }
    .stTextInput>div>div>input:focus, .stSelectbox>div>div>div:focus, .stNumberInput>div>div>input:focus, .stTextArea>div>div>textarea:focus {
        border-color: #14B8A6 !important;
        box-shadow: 0 0 0 2px rgba(20, 184, 166, 0.25) !important;
    }

    /* Enhanced Buttons */
    .stButton>button {
        background: linear-gradient(135deg, #14B8A6 0%, #06B6D4 100%) !important;
        color: #0F172A !important;
        font-weight: 700 !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.6rem 1.5rem !important;
        transition: all 0.2s ease !important;
    }
    .stButton>button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 10px 15px -3px rgba(20, 184, 166, 0.3) !important;
        color: #0F172A !important;
    }
    .stButton>button:active {
        transform: translateY(0) !important;
    }

    /* File Uploader styling */
    .stFileUploader>div>div>div>button {
        color: white !important;
        border: 1px solid #14B8A6 !important;
        background: transparent !important;
    }
    .stFileUploader>div>div>div>button:hover {
        background: rgba(20, 184, 166, 0.1) !important;
    }

    /* Elegant metric card customization overrides */
    div[data-testid="stMetricValue"] {
        font-size: 2.2rem;
        font-weight: 700;
        color: #14B8A6; /* Teal 500 */
    }
    div[data-testid="stMetricLabel"] {
        font-size: 0.9rem;
        font-weight: 600;
        color: #94A3B8; /* Slate 400 */
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    /* Style alert boxes */
    .stAlert {
        border-radius: 12px;
        border: none;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);
        background-color: rgba(30, 41, 59, 0.6);
        backdrop-filter: blur(8px);
    }
    
    /* Custom Title layout styling */
    .app-title-container {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
        padding: 3.5rem 3rem;
        border-radius: 20px;
        color: white;
        margin-bottom: 2.5rem;
        border: 1px solid rgba(255, 255, 255, 0.06);
        box-shadow: 0 15px 35px -10px rgba(0, 0, 0, 0.4);
        position: relative;
        overflow: hidden;
    }
    .app-title-container::after {
        content: '';
        position: absolute;
        bottom: -50px;
        right: -50px;
        width: 350px;
        height: 350px;
        background: radial-gradient(circle, rgba(20, 184, 166, 0.12) 0%, rgba(0,0,0,0) 70%);
        z-index: 1;
    }
    .app-title-container h1 {
        margin: 0;
        font-weight: 800;
        font-size: 3.2rem;
        color: white !important;
        font-family: 'Outfit', sans-serif;
        letter-spacing: -0.02em;
    }
    .app-title-container p {
        margin: 1rem 0 0 0;
        color: #94A3B8;
        font-size: 1.25rem;
        font-weight: 400;
    }

    /* Custom Glassmorphic Card Container */
    .custom-card {
        background: rgba(30, 41, 59, 0.45);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 1.75rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 30px -10px rgba(0, 0, 0, 0.2);
        transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    }
    .custom-card:hover {
        transform: translateY(-4px);
        border-color: rgba(20, 184, 166, 0.3);
        box-shadow: 0 15px 35px -5px rgba(0, 0, 0, 0.3);
    }

    /* Custom Metric Grid UI */
    .metric-container {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
        gap: 1.5rem;
        margin-bottom: 2rem;
    }
    .custom-metric-card {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.7) 100%);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 10px 20px -5px rgba(0, 0, 0, 0.2);
        position: relative;
        overflow: hidden;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    .custom-metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.3);
        border-color: rgba(20, 184, 166, 0.4);
    }
    .custom-metric-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 4px;
        height: 100%;
        background: linear-gradient(to bottom, #14B8A6, #06B6D4);
    }
    .metric-label {
        font-size: 0.82rem;
        font-weight: 700;
        color: #94A3B8;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 0.5rem;
    }
    .metric-value {
        font-size: 2.2rem;
        font-weight: 800;
        font-family: 'Outfit', sans-serif;
        color: #FFFFFF;
        line-height: 1.1;
    }
    .metric-sub {
        font-size: 0.8rem;
        color: #64748B;
        margin-top: 0.5rem;
    }

    /* Career Roadmap CSS Timeline */
    .timeline {
        position: relative;
        padding-left: 2.5rem;
        margin: 1.5rem 0;
    }
    .timeline::before {
        content: '';
        position: absolute;
        left: 0.9rem;
        top: 0.5rem;
        bottom: 0.5rem;
        width: 2px;
        background: linear-gradient(to bottom, rgba(20, 184, 166, 0.5) 0%, rgba(6, 182, 212, 0.5) 100%);
    }
    .timeline-item {
        position: relative;
        margin-bottom: 1.5rem;
    }
    .timeline-item:last-child {
        margin-bottom: 0.5rem;
    }
    .timeline-badge {
        position: absolute;
        left: -2.5rem;
        top: 0.1rem;
        width: 2rem;
        height: 2rem;
        border-radius: 50%;
        background: #0F172A;
        border: 2px solid #14B8A6;
        color: #14B8A6;
        font-weight: 700;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.85rem;
        box-shadow: 0 0 8px rgba(20, 184, 166, 0.3);
        z-index: 1;
        transition: all 0.3s ease;
    }
    .timeline-item:hover .timeline-badge {
        transform: scale(1.15);
        background: #14B8A6;
        color: #0F172A;
        box-shadow: 0 0 12px rgba(20, 184, 166, 0.6);
    }
    .timeline-content {
        background: rgba(30, 41, 59, 0.3);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 1.25rem;
        transition: all 0.3s ease;
    }
    .timeline-content:hover {
        background: rgba(30, 41, 59, 0.5);
        border-color: rgba(20, 184, 166, 0.2);
    }
    .timeline-content h4 {
        margin: 0 0 0.4rem 0;
        color: #F8FAFC;
        font-size: 1.05rem;
        font-weight: 700;
    }
    .timeline-content p {
        margin: 0;
        color: #94A3B8;
        font-size: 0.95rem;
        line-height: 1.5;
    }

    /* Course Cards UI Grid */
    .course-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
        gap: 1.5rem;
        margin: 1.5rem 0;
    }
    .course-card {
        background: rgba(30, 41, 59, 0.45);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 1.5rem;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        min-height: 190px;
    }
    .course-card:hover {
        transform: translateY(-6px);
        border-color: rgba(2, 132, 199, 0.4);
        box-shadow: 0 20px 30px -10px rgba(2, 132, 199, 0.25);
    }
    .course-title {
        font-size: 1.1rem;
        font-weight: 700;
        color: #FFFFFF;
        margin: 0.75rem 0 1rem 0;
        line-height: 1.35;
        font-family: 'Outfit', sans-serif;
    }
    .course-platform-badge {
        align-self: flex-start;
        font-size: 0.7rem;
        font-weight: 700;
        text-transform: uppercase;
        padding: 0.25rem 0.6rem;
        border-radius: 9999px;
        letter-spacing: 0.05em;
    }
    .badge-coursera {
        background-color: rgba(37, 99, 235, 0.15);
        color: #60A5FA;
        border: 1px solid rgba(37, 99, 235, 0.25);
    }
    .badge-youtube {
        background-color: rgba(220, 38, 38, 0.15);
        color: #F87171;
        border: 1px solid rgba(220, 38, 38, 0.25);
    }
    .badge-nptel {
        background-color: rgba(217, 119, 6, 0.15);
        color: #FBBF24;
        border: 1px solid rgba(217, 119, 6, 0.25);
    }
    .badge-default {
        background-color: rgba(71, 85, 105, 0.15);
        color: #94A3B8;
        border: 1px solid rgba(71, 85, 105, 0.25);
    }
    .course-link-btn {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        background: #0284C7;
        color: white !important;
        text-decoration: none !important;
        padding: 0.6rem 1rem;
        border-radius: 8px;
        font-weight: 600;
        font-size: 0.85rem;
        transition: all 0.2s ease;
        border: none;
        cursor: pointer;
        text-align: center;
        margin-top: 1rem;
    }
    .course-link-btn:hover {
        background: #0369A1;
        box-shadow: 0 0 12px rgba(3, 105, 161, 0.5);
    }

    /* Custom Skill Gap Pill Badges */
    .skill-badges-container {
        display: flex;
        flex-wrap: wrap;
        gap: 0.75rem;
        margin: 1rem 0;
    }
    .custom-skill-badge {
        background-color: rgba(239, 68, 68, 0.1);
        color: #F87171;
        border: 1px solid rgba(239, 68, 68, 0.25);
        border-radius: 9999px;
        padding: 0.4rem 1rem;
        font-size: 0.85rem;
        font-weight: 600;
        transition: all 0.2s ease;
        display: inline-flex;
        align-items: center;
    }
    .custom-skill-badge:hover {
        transform: scale(1.05);
        background-color: rgba(239, 68, 68, 0.15);
    }
</style>
""", unsafe_allow_html=True)

# Helper function to render glassmorphic metric cards
def render_metric_cards(stats):
    html_code = f"""
    <div class="metric-container">
        <div class="custom-metric-card">
            <div class="metric-label">Total Profiles</div>
            <div class="metric-value">{stats['total']}</div>
            <div class="metric-sub">Analyzed students in DB</div>
        </div>
        <div class="custom-metric-card">
            <div class="metric-label">Average CGPA</div>
            <div class="metric-value">{stats['avg_cgpa']}</div>
            <div class="metric-sub">Across all profiles</div>
        </div>
        <div class="custom-metric-card">
            <div class="metric-label">Most Recommended</div>
            <div class="metric-value" style="font-size: 1.5rem; margin-top: 0.3rem; font-weight: 700; color: #14B8A6;">{stats['top_career']}</div>
            <div class="metric-sub">Top suggested career path</div>
        </div>
        <div class="custom-metric-card">
            <div class="metric-label">Top Branch</div>
            <div class="metric-value">{stats['top_branch']}</div>
            <div class="metric-sub">Most active student group</div>
        </div>
    </div>
    """
    st.markdown(html_code, unsafe_allow_html=True)

# Sidebar Navigation
st.sidebar.title("🎓 Career Advisor")
st.sidebar.markdown("**CHARUSAT University**\n*TCS Use Case 15*")
st.sidebar.markdown("---")

navigation = st.sidebar.radio(
    "Navigate to:",
    ["🏠 Home", "📋 Analyze Profile", "📄 Upload Document (OCR)", "📁 Batch CSV Upload", "📊 Analytics Dashboard", "📑 PDF Report"]
)

st.sidebar.markdown("---")
st.sidebar.subheader("🤖 AI Backend Model")
provider = st.sidebar.selectbox("AI Provider", ["Gemini (Cloud)", "Ollama (Local)"])

if provider == "Gemini (Cloud)":
    ai_provider = "Gemini"
    ai_model = "gemini-3.5-flash"
    st.sidebar.success("Using Google Gemini 3.5 Flash")
else:
    ai_provider = "Ollama"
    installed_models = gemini_helper.get_ollama_models()
    ai_model = st.sidebar.selectbox("Select Local Model", installed_models)
    st.sidebar.info(f"Active model: {ai_model}")


# Helper Function: display_ai_results with premium rendering components
def display_ai_results(ai_result, student_name):
    st.success(f"✅ Analysis Complete for {student_name}!")
    
    # Styled Summary Card
    st.markdown(f"""
    <div class="custom-card" style="border-left: 5px solid #14B8A6;">
        <h3 style="margin-top: 0; color: #14B8A6; font-family: 'Outfit', sans-serif;">📌 Personalized Summary</h3>
        <p style="font-size: 1.02rem; line-height: 1.5; color: #E2E8F0; margin: 0;">{ai_result['summary']}</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.subheader("🎯 Top Career Recommendations")
    top_careers = ai_result.get("top_careers", [])
    for i, career in enumerate(top_careers):
        title = career.get("title", f"Career Option {i+1}")
        match_score = career.get("match_score", 0)
        reason = career.get("reason", "")
        roadmap = career.get("roadmap", [])
        
        with st.expander(f"#{i+1} {title} — {match_score}% Match", expanded=(i == 0)):
            st.progress(match_score / 100.0)
            st.markdown(f"**Why this fits:** {reason}")
            st.markdown("<div style='margin-top: 10px; font-weight: bold;'>5-Step Roadmap:</div>", unsafe_allow_html=True)
            
            # CSS Vertical Timeline
            roadmap_html = '<div class="timeline">'
            for step_idx, step in enumerate(roadmap):
                if ":" in step:
                    step_title, step_desc = step.split(":", 1)
                    step_title = step_title.strip()
                    step_desc = step_desc.strip()
                else:
                    step_title = f"Step {step_idx+1}"
                    step_desc = step
                
                roadmap_html += f"""
                <div class="timeline-item">
                    <div class="timeline-badge">{step_idx+1}</div>
                    <div class="timeline-content">
                        <h4>{step_title}</h4>
                        <p>{step_desc}</p>
                    </div>
                </div>
                """
            roadmap_html += '</div>'
            st.markdown(roadmap_html, unsafe_allow_html=True)
            
    st.subheader("⚠️ Skill Gaps to Address")
    skill_gaps = ai_result.get("skill_gaps", [])
    if skill_gaps:
        # Sleek Pill Tags
        skill_gaps_html = '<div class="skill-badges-container">'
        for gap in skill_gaps:
            skill_gaps_html += f'<div class="custom-skill-badge">⚠️ {gap}</div>'
        skill_gaps_html += '</div>'
        st.markdown(skill_gaps_html, unsafe_allow_html=True)
    else:
        st.success("No significant skill gaps found!")
        
    st.subheader("📚 Recommended Courses")
    courses = ai_result.get("recommended_courses", [])
    if courses:
        # Responsive CSS Grid
        courses_html = '<div class="course-grid">'
        for course in courses:
            c_name = course.get("name", "Course Name")
            c_platform = course.get("platform", "Platform")
            c_url = course.get("url", "#")
            
            pf = c_platform.lower()
            if "coursera" in pf:
                badge_class = "badge-coursera"
            elif "youtube" in pf:
                badge_class = "badge-youtube"
            elif "nptel" in pf:
                badge_class = "badge-nptel"
            else:
                badge_class = "badge-default"
                
            courses_html += f"""
            <div class="course-card">
                <div>
                    <span class="course-platform-badge {badge_class}">{c_platform}</span>
                    <h3 class="course-title">{c_name}</h3>
                </div>
                <a href="{c_url}" target="_blank" class="course-link-btn">Explore Course ↗</a>
            </div>
            """
        courses_html += '</div>'
        st.markdown(courses_html, unsafe_allow_html=True)
    else:
        st.write("No recommended courses found.")

# PAGE 1: HOME
if navigation == "🏠 Home":
    st.markdown("""
        <div class="app-title-container">
            <div style="background-color: rgba(20, 184, 166, 0.15); display: inline-block; padding: 4px 12px; border-radius: 9999px; border: 1px solid rgba(20, 184, 166, 0.3); font-size: 0.8rem; text-transform: uppercase; font-weight: 700; color: #14B8A6; margin-bottom: 12px; letter-spacing: 0.05em;">AI-Powered Career Counselor</div>
            <h1>🎓 AI Career Path Advisor</h1>
            <p>Smart guidance system for engineering students | CHARUSAT University</p>
        </div>
    """, unsafe_allow_html=True)
    
    stats = db_helper.get_stats()
    render_metric_cards(stats)
    
    st.markdown("---")
    st.subheader("🚀 What This System Does")
    
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("""
        <div class="custom-card" style="min-height: 200px;">
            <h3 style="color: #14B8A6; margin-top:0; font-family: 'Outfit', sans-serif;">🤖 AI Career Analysis</h3>
            <p style="color: #94A3B8; font-size: 0.95rem; line-height: 1.5; margin: 0;">Get highly personalized career roadmap recommendations, skill gap assessments, and online course links based on your academic profile.</p>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown("""
        <div class="custom-card" style="min-height: 200px;">
            <h3 style="color: #06B6D4; margin-top:0; font-family: 'Outfit', sans-serif;">📄 OCR Document Scan</h3>
            <p style="color: #94A3B8; font-size: 0.95rem; line-height: 1.5; margin: 0;">Upload your academic marksheet or certificates and automatically parse the information for AI recommendations.</p>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown("""
        <div class="custom-card" style="min-height: 200px;">
            <h3 style="color: #6366F1; margin-top:0; font-family: 'Outfit', sans-serif;">📊 Analytics Dashboard</h3>
            <p style="color: #94A3B8; font-size: 0.95rem; line-height: 1.5; margin: 0;">Explore statistical profiles and aggregate trends of students, top branch counts, and in-demand skills in real time.</p>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("---")
    st.subheader("📋 Recent Analyses")
    
    profiles = db_helper.get_all_profiles()
    if profiles:
        table_data = []
        for p in profiles[:5]:  # Display last 5 profiles
            try:
                top_career = p["ai_result"]["top_careers"][0]["title"]
            except Exception:
                top_career = "N/A"
                
            table_data.append({
                "Name": p["name"],
                "Branch": p["branch"],
                "CGPA": p["cgpa"],
                "Top Career": top_career,
                "Date": str(p["created_at"])[:10]
            })
        st.dataframe(pd.DataFrame(table_data), use_container_width=True)
    else:
        st.info("No profiles analyzed yet. Go to 'Analyze Profile' to get started!")

# PAGE 2: ANALYZE PROFILE
elif navigation == "📋 Analyze Profile":
    st.title("📋 Analyze Your Career Profile")
    st.markdown("Fill in your academic details to get AI-powered career recommendations")
    
    with st.form("profile_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Name", placeholder="Arjun Shah")
            branch = st.selectbox("Branch", ["CSE", "IT", "ECE", "Mechanical", "Civil", "Chemical"])
            cgpa = st.number_input("CGPA (0.0 to 10.0)", min_value=0.0, max_value=10.0, step=0.1, value=0.0)
            
        with col2:
            career_goal = st.text_input("Career Goal (Optional)", placeholder="e.g. Data Scientist, Cloud Architect")
            skills_list = ["Python", "Java", "ML", "Web Dev", "DSA", "Cloud", "Data Science", "DevOps", "UI-UX", "Networking", "IoT", "Cybersecurity"]
            skills = st.multiselect("Skills", skills_list)
            
        interests = st.text_area("Interests & Passions", placeholder="Explain what you enjoy doing, e.g. game development, research, system tuning")
        certifications = st.text_area("Certifications (one per line)", placeholder="AWS Developer Associate\nGoogle Machine Learning Course")
        projects = st.text_area("Projects (brief descriptions)", placeholder="Project A: Web application for campus canteen\nProject B: IoT temperature monitor")
        
        submit = st.form_submit_button("🔍 Analyze My Career Path", use_container_width=True)
        
    if submit:
        # Validations
        if not name.strip():
            st.error("❌ Name is required.")
            st.stop()
        if cgpa <= 0.0:
            st.error("❌ CGPA must be greater than 0.")
            st.stop()
        if not skills:
            st.error("❌ Please select at least 1 skill.")
            st.stop()
            
        # Build student data
        student_data = {
            "name": name,
            "branch": branch,
            "cgpa": cgpa,
            "skills": ", ".join(skills),
            "interests": interests,
            "certifications": certifications.replace("\n", "; "),
            "projects": projects,
            "career_goal": career_goal
        }
        
        with st.spinner(f"🤖 {ai_provider} AI is analyzing your profile... Please wait"):
            try:
                ai_result = gemini_helper.analyze_career(student_data, provider=ai_provider, model=ai_model)
                record_id = db_helper.save_profile(student_data, ai_result)
                
                # Store in session state for download page
                st.session_state["last_result"] = ai_result
                st.session_state["last_name"] = name
                st.session_state["last_id"] = record_id
            except Exception as e:
                st.error(f"❌ Analysis failed: {str(e)}")
                st.stop()
                
        # Show results
        display_ai_results(ai_result, name)
        
        st.markdown("---")
        col_s1, col_s2 = st.columns(2)
        with col_s1:
            st.info(f"✅ Profile saved with ID: {record_id}")
        with col_s2:
            st.info("Go to 📑 PDF Report to download your full report")

# PAGE 3: UPLOAD DOCUMENT (OCR)
elif navigation == "📄 Upload Document (OCR)":
    st.title("📄 Upload Academic Document")
    st.markdown("Upload your marksheet, certificate, or any academic document image")
    st.info("💡 Supported formats: JPG, PNG, JPEG | Tesseract OCR will extract text automatically")
    
    uploaded_file = st.file_uploader("Upload Document Image", type=["jpg", "jpeg", "png"])
    
    if uploaded_file:
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.image(uploaded_file, caption="Uploaded Document", use_container_width=True)
            
        with st.spinner("🔍 Extracting text with Tesseract OCR..."):
            try:
                extracted_text = ocr_helper.extract_text(uploaded_file)
            except Exception as e:
                st.error(f"❌ OCR Extraction failed: {str(e)}")
                st.stop()
                
        with col2:
            st.subheader("📝 Extracted Text")
            st.text_area("OCR Output", extracted_text, height=300)
            char_count = len(extracted_text)
            st.caption(f"Extracted {char_count} characters")
            
        if extracted_text and len(extracted_text) > 20:
            st.markdown("---")
            if st.button(f"🤖 Analyze This Document with {ai_provider} AI", use_container_width=True):
                with st.spinner(f"{ai_provider} AI is analyzing the extracted content..."):
                    try:
                        ai_result = gemini_helper.analyze_from_ocr(extracted_text, provider=ai_provider, model=ai_model)
                        
                        # Extractions display
                        if "extracted_profile" in ai_result:
                            profile = ai_result["extracted_profile"]
                            st.markdown("### 📌 Extracted Student Info")
                            c1, c2, c3 = st.columns(3)
                            c1.metric("Name", profile.get("name", "Unknown"))
                            c1.metric("Branch", profile.get("branch", "Unknown"))
                            c2.metric("CGPA", profile.get("cgpa", "Unknown"))
                            
                        # Format and save profile
                        raw_cgpa = ai_result.get("extracted_profile", {}).get("cgpa", "0.0")
                        try:
                            cgpa_val = float(raw_cgpa)
                        except ValueError:
                            cgpa_val = 0.0
                            
                        student_data = {
                            "name": ai_result.get("extracted_profile", {}).get("name", "OCR Student"),
                            "branch": ai_result.get("extracted_profile", {}).get("branch", "Unknown"),
                            "cgpa": cgpa_val,
                            "skills": "Extracted from document",
                            "interests": "Extracted via OCR",
                            "certifications": "",
                            "projects": "",
                            "career_goal": ""
                        }
                        
                        record_id = db_helper.save_profile(student_data, ai_result)
                        display_ai_results(ai_result, student_data["name"])
                    except Exception as e:
                        st.error(f"❌ Analysis failed: {str(e)}")
        else:
            st.warning("⚠️ Not enough text extracted. Try a clearer image.")

# PAGE 4: BATCH CSV UPLOAD
elif navigation == "📁 Batch CSV Upload":
    st.title("📁 Batch CSV Analysis")
    st.markdown("Upload a CSV file to analyze multiple students at once")
    
    with st.expander("📋 Required CSV Format"):
        st.code("name,branch,cgpa,skills,interests,certifications,projects,career_goal")
        st.markdown("- skills: semicolon-separated (e.g. Python;ML;DSA)")
        st.markdown("- Download sample: use the sample_data.csv file provided")
        
    uploaded_csv = st.file_uploader("Upload CSV File", type=["csv"])
    
    if uploaded_csv:
        df = pd.read_csv(uploaded_csv)
        st.subheader(f"📊 Preview — {len(df)} students found")
        st.dataframe(df.head(), use_container_width=True)
        
        if st.button(f"🚀 Analyze All {len(df)} Students", use_container_width=True):
            results = []
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            for i, row in df.iterrows():
                status_text.text(f"⏳ Analyzing student {i+1} of {len(df)}: {row.get('name', 'Unknown')}...")
                
                # Semicolon to Comma for consistent db storage
                skills_formatted = str(row.get("skills", "")).replace(";", ", ")
                
                student_data = {
                    "name": str(row.get("name", "")),
                    "branch": str(row.get("branch", "")),
                    "cgpa": float(row.get("cgpa", 0.0)),
                    "skills": skills_formatted,
                    "interests": str(row.get("interests", "")),
                    "certifications": str(row.get("certifications", "")),
                    "projects": str(row.get("projects", "")),
                    "career_goal": str(row.get("career_goal", ""))
                }
                
                try:
                    ai_result = gemini_helper.analyze_career(student_data, provider=ai_provider, model=ai_model)
                    db_helper.save_profile(student_data, ai_result)
                    
                    results.append({
                        "Name": student_data["name"],
                        "Branch": student_data["branch"],
                        "CGPA": student_data["cgpa"],
                        "Top Career": ai_result["top_careers"][0]["title"],
                        "Match Score": f"{ai_result['top_careers'][0]['match_score']}%",
                        "Skill Gaps": ", ".join(ai_result["skill_gaps"])
                    })
                except Exception as e:
                    results.append({
                        "Name": student_data["name"],
                        "Branch": student_data["branch"],
                        "CGPA": student_data["cgpa"],
                        "Top Career": "Error",
                        "Match Score": "N/A",
                        "Skill Gaps": str(e)
                    })
                
                progress_bar.progress((i + 1) / len(df))
                time.sleep(2)  # Cooldown rate limit
                
            status_text.text("✅ All students analyzed!")
            
            results_df = pd.DataFrame(results)
            st.subheader("📊 Batch Analysis Results")
            st.dataframe(results_df, use_container_width=True)
            
            csv_output = results_df.to_csv(index=False)
            st.download_button(
                "⬇️ Download Results as CSV",
                csv_output,
                "batch_results.csv",
                "text/csv",
                use_container_width=True
            )

# PAGE 5: ANALYTICS DASHBOARD
elif navigation == "📊 Analytics Dashboard":
    st.title("📊 Analytics Dashboard")
    st.markdown("Real-time insights from all analyzed student profiles")
    
    profiles = db_helper.get_all_profiles()
    if not profiles:
        st.warning("No data yet. Analyze some profiles first!")
        st.stop()
        
    stats = db_helper.get_stats()
    render_metric_cards(stats)
    
    st.markdown("---")
    
    # Process plots data
    careers_list = []
    branches_list = []
    skills_freq = []
    career_scores = {}
    
    for p in profiles:
        branches_list.append(p.get("branch", "Unknown"))
        
        # Flatten skills
        s_raw = p.get("skills", "")
        formatted_s = s_raw.replace(";", ",").split(",")
        for fs in formatted_s:
            if fs.strip():
                skills_freq.append(fs.strip())
                
        # Careers count and average scores
        ai_res = p.get("ai_result")
        if ai_res and "top_careers" in ai_res and ai_res["top_careers"]:
            top_career_title = ai_res["top_careers"][0].get("title", "Unknown")
            careers_list.append(top_career_title)
            
            score = ai_res["top_careers"][0].get("match_score", 0)
            if top_career_title not in career_scores:
                career_scores[top_career_title] = []
            career_scores[top_career_title].append(score)
            
    # Dataframes
    # 1. Career Counts
    career_counts_df = pd.DataFrame(Counter(careers_list).most_common(), columns=["Career Path", "Students Count"])
    # 2. Branch counts
    branch_counts_df = pd.DataFrame(Counter(branches_list).most_common(), columns=["Branch", "Students Count"])
    # 3. Skills count
    skills_df = pd.DataFrame(Counter(skills_freq).most_common(10), columns=["Skill", "Frequency"])
    # 4. Average Match Score per career
    career_avg_scores = []
    for c_title, scores in career_scores.items():
        career_avg_scores.append({"Career Path": c_title, "Avg Match Score": round(sum(scores)/len(scores), 1)})
    scores_df = pd.DataFrame(career_avg_scores)
    
    # Layout rendering
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("🎯 Top Career Paths")
        fig1 = px.bar(
            career_counts_df,
            x="Career Path",
            y="Students Count",
            color_discrete_sequence=["#14B8A6"],
            labels={"Career Path": "Career Title", "Students Count": "Number of Students"}
        )
        fig1.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig1, use_container_width=True)
        
    with col2:
        st.subheader("🏫 Branch Distribution")
        fig2 = px.pie(
            branch_counts_df,
            names="Branch",
            values="Students Count",
            color_discrete_sequence=px.colors.sequential.Teal
        )
        st.plotly_chart(fig2, use_container_width=True)
        
    st.markdown("---")
    
    col3, col4 = st.columns(2)
    with col3:
        st.subheader("🔥 Top 10 Skills")
        fig3 = px.bar(
            skills_df,
            x="Skill",
            y="Frequency",
            color_discrete_sequence=["#06B6D4"]
        )
        fig3.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig3, use_container_width=True)
        
    with col4:
        st.subheader("📈 Average Match Score per Career Path")
        fig4 = px.bar(
            scores_df,
            x="Career Path",
            y="Avg Match Score",
            color_discrete_sequence=["#0D9488"]
        )
        fig4.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig4, use_container_width=True)
        
    st.markdown("---")
    st.subheader("📋 All Student Records")
    search = st.text_input("🔍 Search records by name or branch")
    
    table_data = []
    for p in profiles:
        try:
            top_c = p["ai_result"]["top_careers"][0]["title"]
            score = f"{p['ai_result']['top_careers'][0]['match_score']}%"
        except Exception:
            top_c = "N/A"
            score = "0%"
            
        table_data.append({
            "ID": p["id"],
            "Name": p["name"],
            "Branch": p["branch"],
            "CGPA": p["cgpa"],
            "Top Career": top_c,
            "Match Score": score,
            "Date": str(p["created_at"])[:10]
        })
        
    table_df = pd.DataFrame(table_data)
    if search:
        table_df = table_df[
            table_df["Name"].str.contains(search, case=False) |
            table_df["Branch"].str.contains(search, case=False)
        ]
        
    st.dataframe(table_df, use_container_width=True)
    
    csv_export = table_df.to_csv(index=False)
    st.download_button("⬇️ Export All Data as CSV", csv_export, "all_profiles.csv", "text/csv")

# PAGE 6: PDF REPORT
elif navigation == "📑 PDF Report":
    st.title("📑 Download PDF Report")
    st.markdown("Generate and download a professional PDF career report for any student")
    
    profiles = db_helper.get_all_profiles()
    if not profiles:
        st.warning("No profiles found. Analyze a student profile first!")
        st.stop()
        
    names = [f"{p['name']} (ID: {p['id']})" for p in profiles]
    selected = st.selectbox("Select Student", names)
    selected_id = int(selected.split("ID: ")[1].replace(")", ""))
    
    profile = db_helper.get_profile_by_id(selected_id)
    ai_result = profile["ai_result"]
    
    st.subheader(f"Preview: {profile['name']}")
    col1, col2, col3 = st.columns(3)
    col1.metric("Branch", profile["branch"])
    col2.metric("CGPA", profile["cgpa"])
    
    try:
        top_career_preview = ai_result["top_careers"][0]["title"]
    except Exception:
        top_career_preview = "N/A"
        
    col3.metric("Top Career", top_career_preview)
    
    st.info(f"📌 **Summary:** {ai_result.get('summary', 'No summary generated')}")
    
    if st.button("📥 Generate & Download PDF Report", use_container_width=True):
        with st.spinner("Generating PDF..."):
            try:
                pdf_bytes = pdf_helper.generate_pdf(profile, ai_result)
                
                st.download_button(
                    label="⬇️ Click to Download PDF",
                    data=pdf_bytes,
                    file_name=f"career_report_{profile['name'].replace(' ', '_')}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
                st.success("✅ PDF generated successfully!")
            except Exception as e:
                st.error(f"❌ PDF Generation failed: {str(e)}")
