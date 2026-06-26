import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from flask import Flask, render_template, request, jsonify, redirect, send_file, make_response
from dotenv import load_dotenv
from database.db import (
    init_db,
    add_lead,
    mark_email_sent,
    mark_email_opened,
    mark_link_clicked,
    get_lead,
    get_all_leads,
    get_dashboard_stats,
    get_daily_metrics
)

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Database path configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if os.environ.get('VERCEL'):
    DB_PATH = '/tmp/leads.db'
    DEBUG_EMAILS_DIR = '/tmp/debug_emails'
else:
    DB_PATH = os.path.join(BASE_DIR, 'database', 'leads.db')
    DEBUG_EMAILS_DIR = os.path.join(BASE_DIR, 'debug_emails')

# Initialize DB on startup
init_db(DB_PATH)

# Ensure debug_emails directory exists
os.makedirs(DEBUG_EMAILS_DIR, exist_ok=True)

# Transparent 1x1 GIF for open tracking
TRANSPARENT_1x1_GIF = b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\xff\xff\xff\x00\x00\x00\x21\xf9\x04\x01\x00\x00\x00\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x4c\x01\x00\x3b'

def send_automated_email(lead_id, name, email, requirement, category, priority):
    """
    Constructs and sends a personalized tracking email.
    If SMTP credentials are not configured, it writes the email to debug_emails/ directory.
    """
    # Determine base URL for tracking links
    # Preference: .env tracking base url, fallback to request context if running in request, fallback to localhost
    tracking_base = os.getenv('TRACKING_BASE_URL')
    if not tracking_base:
        try:
            tracking_base = request.host_url.rstrip('/')
        except RuntimeError:
            tracking_base = 'http://localhost:5000'

    open_url = f"{tracking_base}/track/open/{lead_id}"
    click_url = f"{tracking_base}/track/click/{lead_id}"

    # Build the HTML email body
    html_body = f"""<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif; background-color: #f4f5f6; margin: 0; padding: 0; -webkit-font-smoothing: antialiased; }}
        .wrapper {{ background-color: #f4f5f6; width: 100%; padding: 40px 0; }}
        .container {{ max-width: 580px; margin: 0 auto; background: #ffffff; border-radius: 8px; border: 1px solid #e9e9e9; box-shadow: 0 4px 6px rgba(0,0,0,0.02); overflow: hidden; }}
        .header {{ background: linear-gradient(135deg, #8b5cf6 0%, #6366f1 100%); padding: 30px; text-align: center; }}
        .header h1 {{ color: #ffffff; margin: 0; font-size: 24px; font-weight: 700; }}
        .content {{ padding: 35px 30px; color: #333333; line-height: 1.6; }}
        .content h2 {{ font-size: 20px; color: #111111; margin-top: 0; margin-bottom: 20px; }}
        .requirement-box {{ background-color: #f8fafc; border-left: 4px solid #8b5cf6; padding: 15px 20px; margin: 20px 0; border-radius: 4px; font-style: italic; color: #475569; }}
        .btn-wrapper {{ text-align: center; margin: 30px 0 10px 0; }}
        .btn {{ display: inline-block; padding: 12px 24px; color: #ffffff !important; background: linear-gradient(135deg, #8b5cf6 0%, #6366f1 100%); text-decoration: none; border-radius: 6px; font-weight: 600; box-shadow: 0 4px 10px rgba(139, 92, 246, 0.25); }}
        .footer {{ padding: 25px 30px; background-color: #f8fafc; border-top: 1px solid #e9e9e9; text-align: center; font-size: 12px; color: #94a3b8; }}
    </style>
</head>
<body>
    <div class="wrapper">
        <div class="container">
            <div class="header">
                <h1>CRM Connect</h1>
            </div>
            <div class="content">
                <h2>Hi {name},</h2>
                <p>Thank you for contacting us. We have received your inquiry and wanted to confirm that your request is in queue.</p>
                <p>We received your requirement:</p>
                <div class="requirement-box">
                    "{requirement}"
                </div>
                <p>Our team is currently evaluating it under classification <strong>{category}</strong> (Priority: <strong>{priority}</strong>).</p>
                <p>Click below to learn more about our solutions.</p>
                <div class="btn-wrapper">
                    <a href="{click_url}" class="btn">Learn More</a>
                </div>
                <p>Regards,<br>Team CRM Connect</p>
            </div>
            <div class="footer">
                <p>You received this email because you submitted an inquiry to CRM Connect.</p>
                <p>&copy; 2026 CRM Connect. All rights reserved.</p>
            </div>
        </div>
    </div>
    <!-- Invisible Tracking Pixel -->
    <img src="{open_url}" width="1" height="1" style="display:none; width:1px; height:1px;" alt="" />
</body>
</html>
"""

    # Retrieve SMTP credentials
    smtp_server = os.getenv('SMTP_SERVER')
    smtp_port = os.getenv('SMTP_PORT')
    smtp_user = os.getenv('SMTP_USER')
    smtp_password = os.getenv('SMTP_PASSWORD')
    sender_email = os.getenv('SENDER_EMAIL') or smtp_user

    # Determine if credentials look fully filled out
    smtp_configured = all([smtp_server, smtp_port, smtp_user, smtp_password])

    if smtp_configured:
        try:
            # Setup message container
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"Inquiry Received - CRM Connect [Lead #{lead_id}]"
            msg['From'] = sender_email
            msg['To'] = email
            
            # Attach HTML part
            msg.attach(MIMEText(html_body, 'html'))
            
            # Handle SSL vs TLS connection based on standard ports
            port = int(smtp_port)
            if port == 465:
                server = smtplib.SMTP_SSL(smtp_server, port, timeout=10)
            else:
                server = smtplib.SMTP(smtp_server, port, timeout=10)
                server.starttls()
                
            server.login(smtp_user, smtp_password)
            server.sendmail(sender_email, email, msg.as_string())
            server.quit()
            
            print(f"[SMTP SUCCESS] Email successfully sent to {email} for Lead #{lead_id}")
            mark_email_sent(DB_PATH, lead_id)
            return True
            
        except Exception as e:
            print(f"[SMTP ERROR] Failed to send email via SMTP to {email} for Lead #{lead_id}. Error: {e}")
            print("[FALLBACK] Storing the email locally for testing...")
            
    else:
        print(f"[SMTP INFO] SMTP details not fully configured in .env. Simulating email transmission...")

    # Fallback / Debug Simulation: Save the HTML email body to local disk
    try:
        debug_filename = f"lead_{lead_id}.html"
        debug_filepath = os.path.join(DEBUG_EMAILS_DIR, debug_filename)
        
        with open(debug_filepath, 'w', encoding='utf-8') as f:
            f.write(html_body)
            
        print(f"[SIMULATION] Email saved to local file: {debug_filepath}")
        print(f" - Open URL tracker: {open_url}")
        print(f" - Click URL tracker: {click_url}")
        
        # Mark as sent (since the outbound email flow succeeded and output is viewable)
        mark_email_sent(DB_PATH, lead_id)
        return True
        
    except Exception as e:
        print(f"[DEBUG SIMULATION ERROR] Failed to write simulation file: {e}")
        return False


# ==========================================
# FLASK WEB ENDPOINTS
# ==========================================

@app.route('/')
def lead_form_view():
    """
    Renders the main Lead Capture Form.
    """
    return render_template('lead_form.html')


@app.route('/submit', methods=['POST'])
def submit_lead():
    """
    Receives Lead form input, validates, stores in database, 
    triggers classification and sends personalized email.
    """
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()
    phone = request.form.get('phone', '').strip()
    company = request.form.get('company', '').strip() or None
    requirement = request.form.get('requirement', '').strip()

    # Backend validation
    if not name or not email or not phone or not requirement:
        return jsonify({'success': False, 'message': 'Missing required fields.'}), 400

    try:
        # Save to database (database automatically classifies lead & assigns priority)
        lead_id = add_lead(DB_PATH, name, email, phone, company, requirement)
        
        # Fetch the added lead details to read classification & priority
        lead = get_lead(DB_PATH, lead_id)
        
        # Asynchronously or synchronously send the personalized email (or log to debug_emails)
        send_automated_email(
            lead_id=lead_id,
            name=lead['name'],
            email=lead['email'],
            requirement=lead['requirement'],
            category=lead['category'],
            priority=lead['priority']
        )
        
        return jsonify({
            'success': True,
            'message': 'Your inquiry has been submitted successfully! Check your email (or the debug_emails directory) for details.',
            'lead_id': lead_id
        }), 200
        
    except Exception as e:
        print(f"[SERVER ERROR] Error processing lead submission: {e}")
        return jsonify({'success': False, 'message': 'Internal Server Error. Please try again later.'}), 500


@app.route('/track/open/<int:lead_id>')
def track_open(lead_id):
    """
    Tracking pixel endpoint.
    Marks email_opened = True on first access and returns a transparent 1x1 GIF.
    """
    try:
        mark_email_opened(DB_PATH, lead_id)
    except Exception as e:
        print(f"[TRACK OPEN ERROR] Failed to record email open for Lead #{lead_id}: {e}")

    # Create response containing transparent GIF image
    response = make_response(TRANSPARENT_1x1_GIF)
    response.headers['Content-Type'] = 'image/gif'
    # Prevent caching of the tracking pixel
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate, private'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response


@app.route('/track/click/<int:lead_id>')
def track_click(lead_id):
    """
    Link click tracking endpoint.
    Marks link_clicked = True and redirects to target destination URL.
    """
    try:
        mark_link_clicked(DB_PATH, lead_id)
    except Exception as e:
        print(f"[TRACK CLICK ERROR] Failed to record link click for Lead #{lead_id}: {e}")

    return redirect('https://example.com')


@app.route('/dashboard')
def dashboard_view():
    """
    Renders the analytics admin dashboard page.
    """
    # Fetch data
    stats = get_dashboard_stats(DB_PATH)
    leads = get_all_leads(DB_PATH)
    
    # Calculate category stats
    category_counts = {
        'AI Automation': 0,
        'Web Development': 0,
        'Mobile App': 0,
        'Marketing': 0,
        'Other': 0
    }
    for lead in leads:
        cat = lead.get('category')
        if cat in category_counts:
            category_counts[cat] += 1
        else:
            category_counts['Other'] += 1

    return render_template(
        'dashboard.html',
        stats=stats,
        leads=leads,
        category_counts=category_counts
    )


@app.route('/api/metrics')
def api_metrics():
    """
    API endpoint returning daily data points for Chart.js.
    """
    try:
        metrics = get_daily_metrics(DB_PATH)
        return jsonify(metrics), 200
    except Exception as e:
        print(f"[API ERROR] Failed to fetch daily metrics: {e}")
        return jsonify({'error': 'Failed to fetch metrics'}), 500


if __name__ == '__main__':
    # Start web server
    app.run(host='127.0.0.1', port=5000, debug=True)
