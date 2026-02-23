import streamlit as st
import time
import utils
import agents

# Page Config must be first
st.set_page_config(
    page_title="Agentic Job App Ecosystem | TOPS",
    page_icon="🌊",
    layout="wide"
)

# Load custom CSS
utils.load_css("style.css")

# --- Initialize Session State ---
if 'jobs_identified' not in st.session_state:
    st.session_state.jobs_identified = 0
if 'successful_dispatches' not in st.session_state:
    st.session_state.successful_dispatches = 0
if 'api_fallbacks' not in st.session_state:
    st.session_state.api_fallbacks = 0

if 'parsed_data' not in st.session_state:
    st.session_state.parsed_data = None
if 'discovered_jobs' not in st.session_state:
    st.session_state.discovered_jobs = None
if 'execution_logs' not in st.session_state:
    st.session_state.execution_logs = []

# Mock Analytics for Ratios
if 'total_applicants' not in st.session_state:
    st.session_state.total_applicants = 1250
if 'jobs_applied' not in st.session_state:
    st.session_state.jobs_applied = 850
if 'internships_applied' not in st.session_state:
    st.session_state.internships_applied = 400
if 'offers_received' not in st.session_state:
    st.session_state.offers_received = 320

def refresh_logs(container):
    """Refreshes the terminal UI dynamically."""
    container.markdown(utils.render_terminal(), unsafe_allow_html=True)

# --- Secret-First Security ---
api_key = ""
try:
    api_key = st.secrets["GEMINI_API_KEY"]
except (FileNotFoundError, KeyError):
    pass

with st.sidebar:
    st.markdown("### 🔐 Authentication Context")
    if not api_key:
        api_key_input = st.text_input("Enter Gemini API Key", type="password")
        if not api_key_input:
            st.warning("Please provide a Gemini API Key to proceed.")
            st.stop()
        else:
            api_key = api_key_input
            st.success("API Key loaded securely from user input")
    else:
        st.success("API Key loaded securely from st.secrets")
    
    st.markdown("### 📧 SMTP Configuration")
    st.info("Required for Email Dispatch Stage")
    sender_email = st.text_input("Sender Email (Gmail)")
    app_password = st.text_input("App Password", type="password")
    
    st.markdown("### 🎯 Manual Overrides")
    manual_role_input = st.text_input("Role Override (Optional)")
    location_input = st.text_input("Preferred Location", value="Remote")

# Configure Gemini once we have the key
agents.configure_gemini(api_key)

# --- Layout Architecture ---
# Dashboard Header
st.markdown("""
<div class="tops-header">
    <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#2563eb" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="margin-bottom: 15px;">
        <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"></path>
        <polyline points="3.27 6.96 12 12.01 20.73 6.96"></polyline>
        <line x1="12" y1="22.08" x2="12" y2="12"></line>
    </svg>
    <h1>TOPS Technologies</h1>
    <p>Agentic AI Job Ecosystem</p>
</div>
""", unsafe_allow_html=True)

# Live Analytics Suite (3 Columns)
st.markdown("### 📊 Live Agent Analytics")
col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label="Jobs Identified", value=st.session_state.jobs_identified)
with col2:
    st.metric(label="Successful Dispatches", value=st.session_state.successful_dispatches)
with col3:
    st.metric(label="API Fallbacks/Skips", value=st.session_state.api_fallbacks)

st.markdown("---")

# Platform Adoption & Success Ratios
st.markdown("### 📈 Platform Success Ratios")
r_col1, r_col2, r_col3, r_col4 = st.columns(4)

job_ratio = round((st.session_state.jobs_applied / st.session_state.total_applicants) * 100, 1)
internship_ratio = round((st.session_state.internships_applied / st.session_state.total_applicants) * 100, 1)
success_rate = round((st.session_state.offers_received / st.session_state.total_applicants) * 100, 1)

with r_col1:
    st.metric(label="Total Network Candidates", value=f"{st.session_state.total_applicants:,}")
with r_col2:
    st.metric(label="Job Application Ratio", value=f"{job_ratio}%", delta=f"{st.session_state.jobs_applied} Users")
with r_col3:
    st.metric(label="Internship App Ratio", value=f"{internship_ratio}%", delta=f"{st.session_state.internships_applied} Users", delta_color="normal")
with r_col4:
    st.metric(label="Placement Success Rate", value=f"{success_rate}%", delta=f"{st.session_state.offers_received} Hired", delta_color="normal")

st.markdown("---")

# We will initialize log container at the bottom, but we define it here if we want side-by-side or bottom-docked.
# The prompt says: "Execution Logs: A bottom-docked, fixed-height terminal window."
# So we'll put the execution engine above, and the terminal at the bottom.

st.markdown("### ⚙️ Main Workflow Execution")
uploaded_file = st.file_uploader("Upload PDF Resume", type="pdf")

start_button = st.button("Start Agentic Workflow", use_container_width=True, type="primary")

st.markdown("---")
st.markdown("### 💻 Execution Logs")
log_container = st.empty()
refresh_logs(log_container)

if uploaded_file and start_button:
    # Reset state for new run
    st.session_state.parsed_data = None
    st.session_state.discovered_jobs = None
    st.session_state.execution_logs = []
    
    utils.log_to_terminal("Starting AI Job Application Workflow...", level="info")
    refresh_logs(log_container)
    
    # Step 1: Intelligent Parsing
    with st.spinner("Analyzing resume..."):
        pdf_bytes = uploaded_file.read()
        raw_text = utils.parse_pdf_resume(pdf_bytes)
        refresh_logs(log_container)
        
        if not raw_text:
            utils.log_to_terminal("Failed to extract text from PDF. Halting.", level="error")
            refresh_logs(log_container)
            st.stop()
            
        st.session_state.parsed_data = agents.parse_resume_agent(raw_text)
        
        # Apply Manual Override if provided
        if manual_role_input:
            utils.log_to_terminal(f"Applying manual role override: {manual_role_input}", level="info")
            st.session_state.parsed_data['role'] = manual_role_input
            
        utils.log_to_terminal(f"Resume parsed. Role identified: {st.session_state.parsed_data.get('role', 'Unknown')}", level="success")
        refresh_logs(log_container)
    
    # Show Step 1 Result
    st.success("✓ Resume parsed successfully!")
    with st.expander("View Parsed Data"):
        st.json(st.session_state.parsed_data)
    
    # Step 2: Simulated Discovery
    role = st.session_state.parsed_data.get('role', 'Professional')
    with st.spinner("Discovering mock opportunities..."):
        st.session_state.discovered_jobs = agents.discover_jobs_agent(role, location_input)
        st.session_state.jobs_identified += len(st.session_state.discovered_jobs)
        utils.log_to_terminal(f"Discovered {len(st.session_state.discovered_jobs)} matching jobs.", level="success")
        refresh_logs(log_container)
        
    st.success(f"✓ Discovered {len(st.session_state.discovered_jobs)} matching jobs!")
    with st.expander("View Job Opportunities"):
        for j in st.session_state.discovered_jobs:
            st.markdown(f"- **{j.get('title', 'Unknown')}** at {j.get('company', 'Unknown')} ({j.get('location', 'Unknown')})")
            
    # Step 3: The Dispatch Loop
    if not sender_email or not app_password:
        utils.log_to_terminal("Missing SMTP Credentials. Skipping email dispatch phase.", level="warning")
        st.session_state.api_fallbacks += 1
        st.warning("Skipping email dispatch due to missing SMTP credentials.")
        refresh_logs(log_container)
    else:
        with st.spinner("Executing Dispatch Loop..."):
            skills = st.session_state.parsed_data.get('skills', [])
            exp_level = st.session_state.parsed_data.get('experience_level', 'Mid-Level')
            
            progress_bar = st.progress(0)
            total_jobs = len(st.session_state.discovered_jobs)
            
            for idx, job in enumerate(st.session_state.discovered_jobs):
                # 1. Generate unique cover letter
                cover_letter = agents.generate_cover_letter_agent(job, skills, exp_level)
                refresh_logs(log_container)
                
                # 2. Attach PDF and Email
                subject = f"Application for {job.get('title', 'Unknown')} - {role}"
                utils.log_to_terminal(f"Initiating dispatch to {job.get('company', 'Unknown')}...", level="info")
                refresh_logs(log_container)
                
                success, msg = utils.send_email_with_attachment(
                    sender_email,
                    app_password,
                    sender_email, # Sending to self for simulation
                    subject,
                    body=cover_letter,
                    attachment_bytes=pdf_bytes,
                    attachment_name="resume.pdf"
                )
                
                if success:
                    st.session_state.successful_dispatches += 1
                    utils.log_to_terminal(f"Successfully dispatched to {job.get('company', 'Unknown')}.", level="success")
                else:
                    st.session_state.api_fallbacks += 1
                    utils.log_to_terminal(f"Dispatch failed for {job.get('company', 'Unknown')}.", level="error")
                    # If SMTP Auth error, halt dispatch loop to prevent being blocked
                    if "Authentication" in msg:
                        utils.log_to_terminal("Halting Dispatch Loop due to Auth Error. User Action Required.", level="error")
                        st.error("Authentication Error. Check App Password.")
                        refresh_logs(log_container)
                        break
                        
                progress_bar.progress((idx + 1) / total_jobs)
                refresh_logs(log_container)
                
    # Step 4: Post-Process Value (Interview Prep)
    with st.spinner("Generating Interview Preparation..."):
        prep_guide = agents.generate_interview_prep_agent(role, st.session_state.discovered_jobs)
        utils.log_to_terminal("Interview preparation generated.", level="success")
        utils.log_to_terminal("Workflow complete.", level="success")
        refresh_logs(log_container)
        
        st.success("✓ Workflow Complete!")
        with st.expander("View Interview Preparation Guide", expanded=True):
            st.markdown(prep_guide)
    
    st.rerun() # Refresh the analytics UI
