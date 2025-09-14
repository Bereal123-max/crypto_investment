# Crypto Investment Starter Website (Flask)
This is a starter template for a crypto investment website. It includes simple static pages,
a demo dashboard, and basic contact form. It's intended as a starting point you can edit in VS Code.


## How to run locally
1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate    # mac/linux
   venv\Scripts\activate     # windows
   ```
2. Install requirements:
   ```bash
   pip install -r requirements.txt
   ```
3. Configure SMTP for email 2FA (REQUIRED for verification codes):
   - Open `app.py` and scroll to the section marked `SMTP CONFIGURATION`.
   - For Gmail:
     1. Enable 2-Step Verification in your Google Account.
     2. Go to Google Account > Security > App Passwords.
     3. Create an App Password for "Mail".
     4. Copy the generated password and paste it in `app.config['SMTP_PASSWORD']`.
     5. Set your Gmail address for `SMTP_USERNAME` and `MAIL_SENDER`.
   - For other providers, use their SMTP settings and credentials.
   - If not configured, codes will be printed to the console for demo/testing only.
4. Run:
   ```bash
   python app.py
   ```
5. Open http://127.0.0.1:5000 in your browser.

## What to add next
- Real authentication (Flask-Login)
- Database (Postgres) and migrations (Alembic)
- Payment/Fiat on/off ramps via payment provider
- KYC & AML integration
- Proper security (HTTPS, CSP, secure cookies)
