import sqlite3
import os
from datetime import datetime


def classify_lead(requirement: str):
    """
    Based on the Requirement field, classify the lead:
    Category: AI Automation, Web Development, Mobile App, Marketing, Other
    Priority: High, Medium, Low
    """
    if not requirement:
        return "Other", "Low"
        
    req_lower = requirement.lower()
    
    # Category classification rules
    category = "Other"
    if any(kw in req_lower for kw in ["ai", "automation", "chatgpt", "openai", "bot", "gpt", "agent", "machine learning", "ml", "llm", "copilot"]):
        category = "AI Automation"
    elif any(kw in req_lower for kw in ["web", "website", "frontend", "backend", "react", "vue", "html", "django", "flask", "css", "js", "angular", "node"]):
        category = "Web Development"
    elif any(kw in req_lower for kw in ["mobile", "app", "ios", "android", "flutter", "react native", "swift", "kotlin", "ipad", "iphone"]):
        category = "Mobile App"
    elif any(kw in req_lower for kw in ["marketing", "seo", "ads", "social media", "campaign", "grow", "traffic", "lead generation", "sem"]):
        category = "Marketing"
        
    # Priority classification rules
    priority = "Low"
    if any(kw in req_lower for kw in ["urgent", "asap", "immediately", "fast", "critical", "quick", "now", "rush", "high priority"]):
        priority = "High"
    elif any(kw in req_lower for kw in ["planning", "soon", "improve", "upgrade", "budget", "schedule", "next month", "discuss"]):
        priority = "Medium"
        
    return category, priority

def get_db_connection(db_path):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_path):
    """
    Automatically create the database and table if it does not exist.
    """
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            company TEXT,
            requirement TEXT NOT NULL,
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            email_sent INTEGER DEFAULT 0,
            email_opened INTEGER DEFAULT 0,
            link_clicked INTEGER DEFAULT 0,
            category TEXT,
            priority TEXT
        )
    ''')
    conn.commit()
    conn.close()

def add_lead(db_path, name, email, phone, company, requirement):
    """
    Classify the lead and store it in the database.
    Returns the lead ID.
    """
    category, priority = classify_lead(requirement)
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    # SQLite uses UTC timestamp by default
    submitted_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    cursor.execute('''
        INSERT INTO leads (name, email, phone, company, requirement, submitted_at, category, priority)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (name, email, phone, company, requirement, submitted_at, category, priority))
    
    lead_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return lead_id

def mark_email_sent(db_path, lead_id):
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute('UPDATE leads SET email_sent = 1 WHERE id = ?', (lead_id,))
    conn.commit()
    conn.close()

def mark_email_opened(db_path, lead_id):
    """
    Mark email_opened = True. Record only the first open.
    """
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    # Check if already opened to ensure we only record the first open
    cursor.execute('SELECT email_opened FROM leads WHERE id = ?', (lead_id,))
    row = cursor.fetchone()
    if row and not row['email_opened']:
        cursor.execute('UPDATE leads SET email_opened = 1 WHERE id = ?', (lead_id,))
        conn.commit()
    conn.close()

def mark_link_clicked(db_path, lead_id):
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute('UPDATE leads SET link_clicked = 1 WHERE id = ?', (lead_id,))
    conn.commit()
    conn.close()

def get_lead(db_path, lead_id):
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM leads WHERE id = ?', (lead_id,))
    row = cursor.fetchone()
    lead = dict(row) if row else None
    conn.close()
    return lead


def get_all_leads(db_path):
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM leads ORDER BY submitted_at DESC')
    leads = cursor.fetchall()
    conn.close()
    return [dict(lead) for lead in leads]

def get_dashboard_stats(db_path):
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) as total FROM leads')
    total_leads = cursor.fetchone()['total']
    
    cursor.execute('SELECT COUNT(*) as sent FROM leads WHERE email_sent = 1')
    emails_sent = cursor.fetchone()['sent']
    
    cursor.execute('SELECT COUNT(*) as opened FROM leads WHERE email_opened = 1')
    emails_opened = cursor.fetchone()['opened']
    
    cursor.execute('SELECT COUNT(*) as clicked FROM leads WHERE link_clicked = 1')
    links_clicked = cursor.fetchone()['clicked']
    
    conn.close()
    
    open_rate = (emails_opened / emails_sent * 100) if emails_sent > 0 else 0.0
    click_rate = (links_clicked / emails_sent * 100) if emails_sent > 0 else 0.0
    
    return {
        'total_leads': total_leads,
        'emails_sent': emails_sent,
        'emails_opened': emails_opened,
        'open_rate': round(open_rate, 1),
        'links_clicked': links_clicked,
        'click_rate': round(click_rate, 1)
    }

def get_daily_metrics(db_path):
    """
    Get daily counts of leads, opens, and clicks for Chart.js.
    """
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    # We group by date of submission. For simple charts, we'll fetch the last 7 days of activity.
    cursor.execute('''
        SELECT 
            strftime('%m-%d', submitted_at) as date,
            COUNT(*) as leads,
            SUM(CASE WHEN email_opened = 1 THEN 1 ELSE 0 END) as opens,
            SUM(CASE WHEN link_clicked = 1 THEN 1 ELSE 0 END) as clicks
        FROM leads 
        GROUP BY strftime('%Y-%m-%d', submitted_at)
        ORDER BY submitted_at ASC
        LIMIT 10
    ''')
    rows = cursor.fetchall()
    conn.close()
    
    dates = []
    leads = []
    opens = []
    clicks = []
    
    for row in rows:
        dates.append(row['date'])
        leads.append(row['leads'])
        opens.append(row['opens'])
        clicks.append(row['clicks'])
        
    return {
        'dates': dates,
        'leads': leads,
        'opens': opens,
        'clicks': clicks
    }
