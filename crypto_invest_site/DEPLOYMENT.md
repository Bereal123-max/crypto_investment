# Production Deployment & Google Compliance Guide for CryptoInvestSite

## 1. Server & Python Environment
- Choose a cloud host (AWS, Google Cloud, DigitalOcean, Heroku, etc.)
- Set up Ubuntu or another Linux server
- Install Python 3.10+, pip, and virtualenv
- Clone your project repo to the server
- Create a Python virtual environment and install requirements:
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  pip install -r requirements.txt
  ```
- Set up environment variables for all secrets (never hardcode in code)

## 2. Database
- Use a production database (PostgreSQL, MySQL, or managed cloud DB)
- Update `SQLALCHEMY_DATABASE_URI` in your config
- Run `flask db upgrade` or `db.create_all()` to initialize tables

## 3. WSGI & Web Server
- Install Gunicorn (or uWSGI):
  ```bash
  pip install gunicorn
  gunicorn -w 4 -b 0.0.0.0:8000 app:app
  ```
- Set up Nginx as a reverse proxy to Gunicorn
- Configure Nginx to serve static files and proxy requests to Gunicorn

## 4. Domain & HTTPS
- Register a domain (Google Domains, Namecheap, etc.)
- Point DNS A record to your server’s IP
- Install Certbot and set up Let’s Encrypt SSL:
  ```bash
  sudo apt install certbot python3-certbot-nginx
  sudo certbot --nginx -d yourdomain.com
  ```
- Force HTTPS in Flask and Nginx
- Set `SESSION_COOKIE_SECURE = True` in Flask config

## 5. Email Delivery
- Use a real SMTP provider (Gmail with app password, SendGrid, Mailgun, etc.)
- Set SMTP credentials as environment variables
- Test email delivery in production

## 6. Google Compliance
- Add Privacy Policy, Terms of Service, and Contact pages
- Set up Google Search Console and verify your domain
- Add Google Analytics (optional)
- Add robots.txt and sitemap.xml
- Add meta tags for SEO and a favicon
- If handling user data, ensure GDPR/CCPA compliance
- Add Google reCAPTCHA to forms (recommended)

## 7. Security & Best Practices
- Enable CSRF protection (Flask-WTF or Flask-SeaSurf)
- Use a strong, random `SECRET_KEY` (set via environment variable)
- Validate and sanitize all user input
- Set secure session and cookie flags
- Log errors securely (never expose secrets in logs)
- Regularly update dependencies
- Back up your database regularly

## 8. Final Launch Checklist
- Test all user flows (signup, login, 2FA, investment, withdrawal, etc.)
- Test email delivery, HTTPS, and domain accessibility
- Monitor server logs for errors
- Announce your launch!

---

**Need help with any step? Let me know which part you want to automate or configure next!**
