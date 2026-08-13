import os
import sqlite3
import json
from collections import Counter

# DB_PATH is set in the same directory as db_helper.py to ensure it is always created in the project folder.
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "career_advisor.db")

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS student_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            branch TEXT,
            cgpa REAL,
            skills TEXT,
            interests TEXT,
            certifications TEXT,
            projects TEXT,
            career_goal TEXT,
            ai_result TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def save_profile(student_data: dict, ai_result: dict) -> int:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO student_profiles (
            name, branch, cgpa, skills, interests, certifications, projects, career_goal, ai_result
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        student_data.get("name"),
        student_data.get("branch"),
        student_data.get("cgpa"),
        student_data.get("skills"),
        student_data.get("interests"),
        student_data.get("certifications"),
        student_data.get("projects"),
        student_data.get("career_goal"),
        json.dumps(ai_result)
    ))
    record_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return record_id

def get_all_profiles() -> list[dict]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM student_profiles ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    
    profiles = []
    for row in rows:
        profile = dict(row)
        try:
            profile["ai_result"] = json.loads(profile["ai_result"]) if profile["ai_result"] else {}
        except (TypeError, json.JSONDecodeError):
            profile["ai_result"] = {}
        profiles.append(profile)
    return profiles

def get_profile_by_id(record_id: int) -> dict:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM student_profiles WHERE id = ?", (record_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        profile = dict(row)
        try:
            profile["ai_result"] = json.loads(profile["ai_result"]) if profile["ai_result"] else {}
        except (TypeError, json.JSONDecodeError):
            profile["ai_result"] = {}
        return profile
    return {}

def get_stats() -> dict:
    profiles = get_all_profiles()
    total = len(profiles)
    if total == 0:
        return {
            "total": 0,
            "avg_cgpa": 0.0,
            "top_career": "N/A",
            "top_branch": "N/A"
        }
    
    cgpas = [p["cgpa"] for p in profiles if p["cgpa"] is not None]
    avg_cgpa = round(sum(cgpas) / len(cgpas), 2) if cgpas else 0.0
    
    branches = [p["branch"] for p in profiles if p["branch"]]
    top_branch = Counter(branches).most_common(1)[0][0] if branches else "N/A"
    
    careers = []
    for p in profiles:
        ai_res = p.get("ai_result")
        if ai_res and "top_careers" in ai_res and ai_res["top_careers"]:
            top_career_title = ai_res["top_careers"][0].get("title")
            if top_career_title:
                careers.append(top_career_title)
                
    top_career = Counter(careers).most_common(1)[0][0] if careers else "N/A"
    
    return {
        "total": total,
        "avg_cgpa": avg_cgpa,
        "top_career": top_career,
        "top_branch": top_branch
    }
