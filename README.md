# Automated Lead Management & Email Tracking System

A sleek, responsive, and robust Lead Capture, Email Tracking, and Analytics Dashboard built with Python Flask, SQLite, and Chart.js.

## Key Features

1. **Lead Capture Form**: Beautiful glassmorphic UI layout with strict client-side validation.
2. **Automated Personalization**: Automatically sends a tailored response email incorporating lead specifications.
3. **Email Open & Click Tracking**:
   - `/track/open/<lead_id>`: Tracks email opens via an invisible 1x1 tracking pixel (only records the first open).
   - `/track/click/<lead_id>`: Tracks button click and redirects the user to their destination (`https://example.com`).
4. **AI Lead Classification (Bonus)**: Categorizes incoming inquiries into *AI Automation, Web Development, Mobile App, Marketing, or Other* and assigns a priority (*High, Medium, Low*) based on request content keywords.
5. **Analytics Dashboard**: Interactive glass-themed admin interface showcasing:
   - Total Leads, Sent Count, Opened Count, Open Rate %, Clicked Count, Click Rate % cards.
   - Interactive trend line chart using **Chart.js** displaying daily Email Opens and Link Clicks.
   - AI category distribution chart.
   - Detailed submissions table with category tags and priority badges.
6. **Robust Simulation Mode**: If SMTP server credentials are not configured in `.env`, the system automatically defaults to **Simulation Mode** and saves tracking-ready emails as HTML files inside the `debug_emails/` directory.

---

## Project Structure

```text
CRM/
│
├── database/
│   ├── __init__.py
│   └── db.py            # SQLite database initialization & database helper operations
│
├── static/
│   ├── css/
│   │   └── style.css    # Premium CSS design styles (Glassmorphism layout, animations)
│   └── js/
│       ├── form.js      # Frontend validator & submission logic for lead form
│       └── dashboard.js # Chart.js configurations and interactive dashboard updates
│
├── templates/
│   ├── lead_form.html   # Lead capture form page
│   └── dashboard.html   # Admin analytics dashboard page
│
├── debug_emails/        # Simulated sent emails saved here in local test environment
│
├── app.py               # Main Flask web server entry point
├── requirements.txt     # Python server dependencies
├── .env                 # Environment configurations (SMTP & tracking host setup)
└── README.md            # Execution manual
```

---

## Quick Start Setup

### 1. Install Dependencies

Using PowerShell or Command Prompt:

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables (Optional)

Configure your `.env` settings to enable SMTP mailing:

```env
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=465
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SENDER_EMAIL=your-email@gmail.com

# Base URL for tracking links (do not include trailing slash)
TRACKING_BASE_URL=http://127.0.0.1:5000
```

*Note: If these credentials are left blank, simulated emails are written directly to `debug_emails/` so that you can still verify the email content and click tracking without SMTP.*

### 3. Run the Application

```bash
python app.py
```

The system will start on: **`http://127.0.0.1:5000`**

---

## Tracking and Testing Guide

1. Navigate to `http://127.0.0.1:5000` and submit a request. For example, use a message containing:
   - *"Need urgent assistance with AI automation agent building"* (Triggers: AI Automation, High Priority)
   - *"Planning a new portfolio website upgrade"* (Triggers: Web Development, Medium Priority)
2. Locate the email output:
   - **Real Email**: Delivered to the inbox of the email address submitted.
   - **Simulation**: Open the `debug_emails/` folder and double click the latest `lead_<id>.html` file to preview it in your browser.
3. **Track Open**: To simulate an open, load the image URL shown in the email or allow images to load in the email body.
4. **Track Click**: Click the **Learn More** button in the email. You'll be redirected to `https://example.com` via `/track/click/<lead_id>`.
5. **View Results**: Visit `http://127.0.0.1:5000/dashboard` to view updated metrics, priority indicators, and live analytics charts!
