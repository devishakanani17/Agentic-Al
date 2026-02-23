import json
import time
from typing import Dict, List, Any
import google.generativeai as genai
from utils import log_to_terminal

def configure_gemini(api_key: str):
    """Configures the Gemini API."""
    genai.configure(api_key=api_key)

def _call_gemini_with_fallback(prompt: str, fallback_func: Any, temperature: float = 0.7, json_mode: bool = False) -> str:
    """Wrapper to handle 429 Quota Exceeded and graceful fallback."""
    try:
        model_name = "gemini-1.5-flash"
        generation_config = genai.types.GenerationConfig(temperature=temperature)
        if json_mode:
            generation_config.response_mime_type = "application/json"
             
        model = genai.GenerativeModel(model_name=model_name, generation_config=generation_config)
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        error_str = str(e).lower()
        if "429" in error_str or "quota" in error_str:
            log_to_terminal("Gemini API Quota Exceeded. Triggering Fallback logic...", level="warning")
            return fallback_func()
        else:
            log_to_terminal(f"Gemini API Error: {str(e)}. Triggering Fallback logic...", level="error")
            return fallback_func()

# --- Fallback Functions ---

def fallback_parse_resume() -> str:
    return json.dumps({
        "role": "General Professional",
        "skills": ["Communication", "Problem Solving", "Teamwork"],
        "experience_level": "Mid-Level"
    })

def fallback_discover_jobs() -> str:
    return json.dumps([
        {"company": "TechCorp", "title": "Software Engineer", "location": "Remote"},
        {"company": "DataSys", "title": "Data Analyst", "location": "New York, NY"},
        {"company": "CloudNet", "title": "Cloud Architect", "location": "San Francisco, CA"}
    ])

def fallback_cover_letter() -> str:
    return "Dear Hiring Manager,\n\nI am writing to express my strong interest in the open position at your company. With my relevant skills and experience, I am confident in my ability to contribute effectively to your team. I look forward to the opportunity to discuss my qualifications further.\n\nSincerely,\nCandidate"

def fallback_interview_prep() -> str:
    return "1. Tell me about yourself.\n2. Why do you want to work here?\n3. What are your greatest strengths?\n4. What is your greatest weakness?\n5. Describe a challenging project and how you overcame it.\n6. Where do you see yourself in 5 years?\n7. Tell me about a time you had a conflict with a coworker.\n8. Why are you leaving your current role?\n9. How do you handle tight deadlines?\n10. Do you have any questions for us?"

# --- Agents ---

def parse_resume_agent(resume_text: str) -> Dict[str, Any]:
    """Extracts role, skills, and experience_level in JSON format."""
    log_to_terminal("Starting AI Resume Parsing...", level="info")
    prompt = f"""
    Analyze the following resume and extract the candidate's primary role, top skills, and experience level.
    Respond ONLY with a valid JSON object in the exact following format:
    {{
        "role": "(string, inferred main job title)",
        "skills": ["(string)", "(string)"],
        "experience_level": "(string, e.g., Entry-Level, Mid-Level, Senior, Lead)"
    }}

    If any field is missing, make your best guess based on the context.
    Resume Text:
    {resume_text}
    """
    
    response_text = _call_gemini_with_fallback(
        prompt=prompt,
        fallback_func=fallback_parse_resume,
        temperature=0.2,
        json_mode=True
    )
    
    try:
         return json.loads(response_text)
    except Exception as e:
         log_to_terminal(f"JSON Parsing Error in parse_resume: {str(e)}. Using fallback.", level="error")
         return json.loads(fallback_parse_resume())

def discover_jobs_agent(role: str, location: str) -> List[Dict[str, str]]:
    """Simulates job discovery and returns 3 mock opportunities."""
    log_to_terminal(f"Simulating job discovery for role '{role}' in '{location}'...", level="info")
    prompt = f"""
    Generate 3 realistic, mock job opportunities for a '{role}' in '{location}'.
    Respond ONLY with a valid JSON array of objects in the following format:
    [
        {{
            "company": "Company Name",
            "title": "Specific Job Title",
            "location": "City, State or Remote"
        }}
    ]
    """
    
    response_text = _call_gemini_with_fallback(
        prompt=prompt,
        fallback_func=fallback_discover_jobs,
        temperature=0.7,
        json_mode=True
    )
    
    try:
         return json.loads(response_text)
    except Exception as e:
         log_to_terminal(f"JSON Parsing Error in discover_jobs: {str(e)}. Using fallback.", level="error")
         return json.loads(fallback_discover_jobs())

def generate_cover_letter_agent(job: Dict[str, str], skills: List[str], experience_level: str) -> str:
    """Generates a personalized cover letter."""
    log_to_terminal(f"Generating tailored cover letter for {job['company']}...", level="info")
    skills_str = ", ".join(skills)
    prompt = f"""
    Write a professional and concise cover letter for the following job opportunity:
    Company: {job['company']}
    Title: {job['title']}
    Location: {job['location']}
    
    The candidate has the following background:
    Experience Level: {experience_level}
    Key Skills: {skills_str}
    
    The cover letter should match the candidate's skills to the company. Keep it engaging, professional, and within 300 words. Do not include placeholder brackets like [Your Name] at the end, write a generic closing instead.
    """
    
    return _call_gemini_with_fallback(
        prompt=prompt,
        fallback_func=fallback_cover_letter,
        temperature=0.7,
        json_mode=False
    )

def generate_interview_prep_agent(role: str, jobs: List[Dict[str, str]]) -> str:
    """Generates 10 tailored interview preparation questions."""
    log_to_terminal("Generating customized interview preparation guide...", level="info")
    companies = ", ".join([job['company'] for job in jobs])
    prompt = f"""
    Generate exactly 10 tailored interview preparation questions for a '{role}' candidate who is applying to companies like: {companies}.
    Make the questions highly relevant to the role's typical responsibilities and industry trends.
    Format as a numbered list. Do not use markdown tags outside of the list itself.
    """
    
    return _call_gemini_with_fallback(
        prompt=prompt,
        fallback_func=fallback_interview_prep,
        temperature=0.7,
        json_mode=False
    )
