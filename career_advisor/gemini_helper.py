import os
import json
import requests

GEMINI_API_KEY = "AQ.Ab8RN6IGeUyeq4wJIV40UuKU0_mi-Uh3BnohZeCIG2o7p0GjFQ"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash:generateContent?key=" + GEMINI_API_KEY

def get_effective_url() -> str:
    # Fallback to GEMINI_API_KEY environment variable if the hardcoded value is the default placeholder.
    api_key = GEMINI_API_KEY
    if api_key == "YOUR_GEMINI_API_KEY_HERE" or not api_key:
        api_key = os.environ.get("GEMINI_API_KEY", "")
    return "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash:generateContent?key=" + api_key

def get_ollama_models() -> list[str]:
    """Query local Ollama to list all pulled models, prioritizing lighter, faster ones for speed and JSON tasks."""
    try:
        resp = requests.get("http://localhost:11434/api/tags", timeout=2)
        if resp.status_code == 200:
            models = resp.json().get("models", [])
            model_names = [m["name"] for m in models]
            
            # Prioritize faster 3B/4B models first for standard laptop performance, then 7B/8B
            priority_models = [
                "qwen2.5-coder:3b", 
                "llama3.2:3b",
                "gemma3:4b", 
                "qwen2.5-coder:7b",
                "llama3.1:8b", 
                "llama3:latest",
                "deepseek-r1:8b"
            ]
            sorted_names = []
            for pm in priority_models:
                if pm in model_names:
                    sorted_names.append(pm)
                    model_names.remove(pm)
            sorted_names.extend(model_names)
            return sorted_names
    except Exception:
        pass
    # Fallback default list prioritizing faster local models
    return ["qwen2.5-coder:3b", "llama3.2:3b", "gemma3:4b", "qwen2.5-coder:7b", "llama3.1:8b", "deepseek-r1:8b"]

def call_ollama(prompt: str, model: str) -> dict:
    """Send generating request to local Ollama with JSON structure enforcement, low temperature, and length limit."""
    url = "http://localhost:11434/api/generate"
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "format": "json",  # Enforces Ollama to output valid JSON
        "options": {
            "temperature": 0.2,   # Lower temperature increases generation speed and reliability
            "num_predict": 1024   # Prevent excessively long generations to optimize CPU speed
        }
    }
    try:
        # 180 seconds socket timeout to tolerate slow local CPU execution environments
        response = requests.post(url, json=payload, timeout=180)
        response.raise_for_status()
        res_json = response.json()
        response_text = res_json.get("response", "").strip()
        
        # Defensive JSON parsing
        return json.loads(response_text)
    except Exception as e:
        raise Exception(f"Ollama local error: {str(e)}. Please check if Ollama is running locally and model '{model}' is pulled.")

def analyze_career(student_data: dict, provider: str = "Gemini", model: str = "gemini-3.5-flash") -> dict:
    prompt = f"""You are an expert career counselor for engineering students in India.
Analyze this student profile and return ONLY valid JSON. No markdown, no explanation, no code fences.

Name: {student_data.get('name', '')}
Branch: {student_data.get('branch', '')}
CGPA: {student_data.get('cgpa', '')}
Skills: {student_data.get('skills', '')}
Interests: {student_data.get('interests', '')}
Certifications: {student_data.get('certifications', '')}
Projects: {student_data.get('projects', '')}
Career Goal: {student_data.get('career_goal', '')}

Return this exact JSON structure:
{{
  "top_careers": [
    {{
      "title": "career title",
      "match_score": 85,
      "reason": "2 sentence explanation why this fits the student",
      "roadmap": ["Step 1: ...", "Step 2: ...", "Step 3: ...", "Step 4: ...", "Step 5: ..."]
    }}
  ],
  "skill_gaps": ["skill1", "skill2", "skill3"],
  "recommended_courses": [
    {{"name": "course name", "platform": "Coursera/YouTube/NPTEL", "url": "https://..."}}
  ],
  "summary": "2-3 sentence personalized career summary"
}}

STRICT RULES:
- Return exactly 3 items in top_careers
- match_score must be integer between 60 and 99
- Each career must have exactly 5 roadmap steps
- Return exactly 4 recommended_courses
- Return 3 to 5 skill_gaps
- Return ONLY the raw JSON object, nothing else"""

    if provider == "Ollama":
        return call_ollama(prompt, model)

    # Cloud Gemini Backend execution
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 8192
        }
    }
    
    headers = {
        "Content-Type": "application/json"
    }

    try:
        url = get_effective_url()
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        
        response_json = response.json()
        text = response_json["candidates"][0]["content"]["parts"][0]["text"]
        
        cleaned_text = text.replace("```json", "").replace("```", "").strip()
        
        if cleaned_text.startswith("{") and cleaned_text.endswith("}"):
            pass
        else:
            start_idx = cleaned_text.find("{")
            end_idx = cleaned_text.rfind("}")
            if start_idx != -1 and end_idx != -1:
                cleaned_text = cleaned_text[start_idx:end_idx+1]
                
        return json.loads(cleaned_text)
    except Exception as e:
        raise Exception(f"Gemini API error: {str(e)}")

def analyze_from_ocr(ocr_text: str, provider: str = "Gemini", model: str = "gemini-3.5-flash") -> dict:
    prompt = f"""You are an expert career counselor. Extract student profile from this OCR scanned document text, 
then provide career recommendations. Return ONLY valid JSON, no markdown, no explanation.

OCR Text:
{ocr_text}

Return this exact JSON:
{{
  "extracted_profile": {{
    "name": "extracted name or Unknown",
    "branch": "extracted branch or Unknown",
    "cgpa": "extracted cgpa or Unknown"
  }},
  "top_careers": [
    {{
      "title": "career title",
      "match_score": 85,
      "reason": "2 sentence explanation",
      "roadmap": ["Step 1", "Step 2", "Step 3", "Step 4", "Step 5"]
    }}
  ],
  "skill_gaps": ["skill1", "skill2", "skill3"],
  "recommended_courses": [
    {{"name": "course name", "platform": "platform name", "url": "https://..."}}
  ],
  "summary": "2-3 sentence career summary"
}}

STRICT RULES: exactly 3 careers, 5 roadmap steps each, 4 courses, 3-5 skill_gaps. ONLY JSON."""

    if provider == "Ollama":
        return call_ollama(prompt, model)

    # Cloud Gemini Backend execution
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 8192
        }
    }
    
    headers = {
        "Content-Type": "application/json"
    }

    try:
        url = get_effective_url()
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        
        response_json = response.json()
        text = response_json["candidates"][0]["content"]["parts"][0]["text"]
        
        cleaned_text = text.replace("```json", "").replace("```", "").strip()
        
        if cleaned_text.startswith("{") and cleaned_text.endswith("}"):
            pass
        else:
            start_idx = cleaned_text.find("{")
            end_idx = cleaned_text.rfind("}")
            if start_idx != -1 and end_idx != -1:
                cleaned_text = cleaned_text[start_idx:end_idx+1]
                
        return json.loads(cleaned_text)
    except Exception as e:
        raise Exception(f"Gemini API error: {str(e)}")
