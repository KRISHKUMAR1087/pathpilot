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
    /* Import Google Font */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');
    
    /* General Font override */
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    /* Elegant metric card customization */
    div[data-testid="stMetricValue"] {
        font-size: 2.2rem;
        font-weight: 700;
        color: #0F766E; /* Teal 700 */
    }
    
    div[data-testid="stMetricLabel"] {
        font-size: 0.9rem;
        font-weight: 600;
        color: #64748B; /* Slate 500 */
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    /* Style blockquotes & highlights */
    .stAlert {
        border-radius: 12px;
        border: none;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05);
    }
    
    /* Custom Title layout styling */
    .app-title-container {
        background: linear-gradient(135deg, #0F766E 0%, #0284C7 100%);
        padding: 2.5rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 10px 15px -3px rgba(15,118,110,0.2);
    }
    
    .app-title-container h1 {
        margin: 0;
        font-weight: 800;
        font-size: 2.8rem;
        color: white !important;
    }
    
    .app-title-container p {
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
        font-size: 1.2rem;
    }

    /* Info card helper class */
    .info-card {
        background-color: #F8FAFC;
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 5px solid #0F766E;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar UI Navigation
st.sidebar.title("🎓 Career Advisor")
st.sidebar.markdown("**CHARUSAT University**\n*TCS Use Case 15*")
st.sidebar.markdown("---")

navigation = st.sidebar.radio(
    "Navigate to:",
    ["🏠 Home", "📋 Analyze Profile", "📄 Upload Document (OCR)", "📁 Batch CSV Upload", "📊 Analytics Dashboard", "📑 PDF Report"]
)

# Helper Function: display_ai_results
def display_ai_results(ai_result, student_name):
    st.success(f"✅ Analysis Complete for {student_name}!")
    st.info(f"📌 **Summary:** {ai_result['summary']}")
    
    st.subheader("🎯 Top Career Recommendations")
    top_careers = ai_result.get("top_careers", [])
    for i, career in enumerate(top_careers):
        title = career.get("title", f"Career Option {i+1}")
        match_score = career.get("match_score", 0)
        reason = career.get("reason", "")
        roadmap = career.get("roadmap", [])
        
        with st.expander(f"#{i+1} {title} — {match_score}% Match", expanded=(i == 0)):
            st.progress(match_score / 100.0)
            st.write(f"**Why this fits:** {reason}")
            st.write("**5-Step Roadmap:**")
            for step_idx, step in enumerate(roadmap):
                st.write(f"{step_idx + 1}. {step}")
                
    st.subheader("⚠️ Skill Gaps to Address")
    skill_gaps = ai_result.get("skill_gaps", [])
    if skill_gaps:
        cols = st.columns(len(skill_gaps))
        for idx, gap in enumerate(skill_gaps):
            with cols[idx]:
                st.error(gap)
    else:
        st.success("No significant skill gaps found!")
        
    st.subheader("📚 Recommended Courses")
    courses = ai_result.get("recommended_courses", [])
    if courses:
        for course in courses:
            c_name = course.get("name", "Course Name")
            c_platform = course.get("platform", "Platform")
            c_url = course.get("url", "#")
            st.markdown(f"• **{c_name}** ({c_platform}) — [Course Link]({c_url})")
    else:
        st.write("No recommended courses found.")

# PAGE 1: HOME
if navigation == "🏠 Home":
    st.markdown("""
        <div class="app-title-container">
            <h1>🎓 AI Career Path Advisor</h1>
            <p>Smart guidance system for engineering students | Powered by Google Gemini AI</p>
        </div>
    """, unsafe_allow_html=True)
    
    stats = db_helper.get_stats()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Analyzed", stats["total"])
    with col2:
        st.metric("Avg CGPA", stats["avg_cgpa"])
    with col3:
        st.metric("Most Popular Career", stats["top_career"])
    with col4:
        st.metric("Top Branch", stats["top_branch"])
        
    st.markdown("---")
    st.subheader("🚀 What This System Does")
    
    c1, c2, c3 = st.columns(3)
    with c1:
        st.info("🤖 **AI Career Analysis**\n\nGet highly personalized career roadmap recommendations, skill gap assessments, and online course links based on your academic profile.")
    with c2:
        st.info("📄 **OCR Document Scan**\n\nUpload your academic marksheet or certificates and automatically parse the information for AI recommendations.")
    with c3:
        st.info("📊 **Analytics Dashboard**\n\nExplore statistical profiles and aggregate trends of students, top branch counts, and in-demand skills in real time.")
        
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
        
        with st.spinner("🤖 Gemini AI is analyzing your profile... Please wait"):
            try:
                ai_result = gemini_helper.analyze_career(student_data)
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
            st.image(uploaded_file, caption="Uploaded Document", use_column_width=True)
            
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
            if st.button("🤖 Analyze This Document with Gemini AI", use_container_width=True):
                with st.spinner("Gemini AI is analyzing the extracted content..."):
                    try:
                        ai_result = gemini_helper.analyze_from_ocr(extracted_text)
                        
                        # Extractions display
                        if "extracted_profile" in ai_result:
                            profile = ai_result["extracted_profile"]
                            st.markdown("### 📌 Extracted Student Info")
                            c1, c2, c3 = st.columns(3)
                            c1.metric("Name", profile.get("name", "Unknown"))
                            c2.metric("Branch", profile.get("branch", "Unknown"))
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
                    ai_result = gemini_helper.analyze_career(student_data)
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
    
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("👥 Total Profiles", stats["total"])
    c2.metric("📊 Avg CGPA", stats["avg_cgpa"])
    c3.metric("🏆 Top Career", stats["top_career"])
    c4.metric("🏫 Top Branch", stats["top_branch"])
    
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
            color_discrete_sequence=["#0F766E"],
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
            color_discrete_sequence=["#0284C7"]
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
                    label="⬇| Click to Download PDF",
                    data=pdf_bytes,
                    file_name=f"career_report_{profile['name'].replace(' ', '_')}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
                st.success("✅ PDF generated successfully!")
            except Exception as e:
                st.error(f"❌ PDF Generation failed: {str(e)}")
