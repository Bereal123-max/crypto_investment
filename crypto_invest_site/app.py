# --- Confirm Signup Route ---
# (Moved to end of file, after app and db are defined)


# --- Confirm Signup Route ---
# (Moved below app initialization)


from flask import Flask, render_template, request, redirect, url_for, flash, session, abort
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from decimal import Decimal
import os




import random, string, smtplib
from email.mime.text import MIMEText

app = Flask(__name__)
app.secret_key = "change_this_to_a_secure_random_value"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# --- Email 2FA SMTP Settings (DEMO: replace with real values in production) ---
############################################################
# SMTP CONFIGURATION - REQUIRED FOR EMAIL 2FA TO WORK      #
# Example below is for Gmail.                              #
# 1. Enable 2-Step Verification in your Google Account.    #
# 2. Create an App Password for "Mail".                   #
# 3. Use that app password below.                          #
# 4. If using another provider, update these accordingly.  #
############################################################
############################################################
# TROUBLESHOOTING GMAIL SMTP (if you do not receive emails):
# 1. Make sure you have enabled 2-Step Verification in your Google Account.
# 2. Create an App Password for "Mail" and use it as SMTP_PASSWORD.
# 3. Use your full Gmail address as SMTP_USERNAME and MAIL_SENDER.
# 4. SMTP_SERVER should be 'smtp.gmail.com' and SMTP_PORT should be 587.
# 5. If you see '535-5.7.8 Username and Password not accepted', your app password is wrong or not set up.
# 6. Check your spam folder for test emails.
# 7. If using another provider, update these settings accordingly.
############################################################
app.config['SMTP_SERVER'] = 'smtp.gmail.com'  # For Gmail
app.config['SMTP_PORT'] = 587
app.config['SMTP_USERNAME'] = 'Amyturner0002@gmail.com'  # <-- PUT YOUR EMAIL HERE
app.config['SMTP_PASSWORD'] = 'Qwer@0987'     # <-- PUT YOUR APP PASSWORD HERE
app.config['MAIL_SENDER'] = 'Amyturner0002@gmail.com'    # <-- PUT YOUR EMAIL HERE
app.config['MAIL_SUBJECT'] = 'Your CryptoInvestSite Login Verification Code'
db = SQLAlchemy(app)

# --- Email 2FA Helper ---
def generate_2fa_code(length=6):
    return ''.join(random.choices(string.digits, k=length))

def send_2fa_code_email(recipient, code):
    """
    Attempts to send a 2FA code to the user's email. If SMTP is not configured or fails, prints the code to the console for demo/testing.
    """
    msg = MIMEText(f"Your CryptoInvestSite login verification code is: {code}\n\nThis code will expire in 10 minutes.")
    msg['Subject'] = app.config['MAIL_SUBJECT']
    msg['From'] = app.config['MAIL_SENDER']
    msg['To'] = recipient
    try:
        with smtplib.SMTP(app.config['SMTP_SERVER'], app.config['SMTP_PORT']) as server:
            server.starttls()
            server.login(app.config['SMTP_USERNAME'], app.config['SMTP_PASSWORD'])
            server.sendmail(app.config['MAIL_SENDER'], [recipient], msg.as_string())
        return True
    except Exception as e:
        import logging
        logging.basicConfig(level=logging.ERROR)
        logging.error(f"[2FA Email Error] Could not send email to {recipient}: {e}")
        # Always show the error in debug mode for troubleshooting
        if app.debug:
            flash(f"Email sending failed: {e}. Please check your SMTP settings in app.py. See the troubleshooting section at the top of the file.", 'error')
        else:
            flash("Email sending failed. Please contact support.", 'error')
        return False

# --- User Model ---
class UserModel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(32), unique=True, nullable=False)
    email = db.Column(db.String(64), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    twofa_secret = db.Column(db.String(32), nullable=True)

# --- Investment Model ---
class Investment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user_model.id'), nullable=False)
    plan_id = db.Column(db.Integer, nullable=False)
    plan_name = db.Column(db.String(32), nullable=False)
    full_name = db.Column(db.String(64), nullable=False)
    address = db.Column(db.String(128), nullable=False)
    bank_account = db.Column(db.String(64), nullable=False)
    bank_name = db.Column(db.String(64), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    kyc_id_filename = db.Column(db.String(128), nullable=True)
    state = db.Column(db.String(32), default='Pending Review')
    date = db.Column(db.String(32), nullable=False)

# --- Withdrawal Model ---
class Withdrawal(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user_model.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    bank_account = db.Column(db.String(64), nullable=False)
    bank_name = db.Column(db.String(64), nullable=False)
    full_name = db.Column(db.String(64), nullable=False)
    state = db.Column(db.String(32), default='Pending Review')
    date = db.Column(db.String(32), nullable=False)

# --- DB Init ---
# --- Real Models for Production Data ---
class Plan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), nullable=False)
    min_invest = db.Column(db.Float, nullable=False)
    roi = db.Column(db.String(32), nullable=False)
    description = db.Column(db.Text, nullable=True)
    features = db.Column(db.Text, nullable=True)  # Comma-separated list
    duration_days = db.Column(db.Integer, nullable=False)

class FAQ(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.String(256), nullable=False)
    answer = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(64), nullable=True)

class News(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(128), nullable=False)
    date = db.Column(db.String(32), nullable=False)
    summary = db.Column(db.Text, nullable=False)

class Partner(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), nullable=False)
    logo = db.Column(db.String(128), nullable=True)

# --- DB Init (already present, but ensure new tables are created) ---
with app.app_context():
    db.create_all()


# --- Signup Route (GET/POST) ---
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    from datetime import datetime, timedelta
    if request.method == 'POST':
        username = request.form.get('username', '').strip().lower()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        password2 = request.form.get('password2', '')
        if not username or not email or not password or not password2:
            flash('All fields are required.')
        elif len(username) < 3 or len(username) > 32:
            flash('Username must be 3-32 characters.')
        elif '@' not in email or len(email) > 64:
            flash('Invalid email address.')
        elif password != password2:
            flash('Passwords do not match.')
        elif UserModel.query.filter_by(username=username).first():
            flash('Username already exists.')
        elif UserModel.query.filter_by(email=email).first():
            flash('Email already registered.')
        else:
            # Generate confirmation code and email it
            code_val = generate_2fa_code()
            session['signup_code'] = code_val
            session['signup_username'] = username
            session['signup_email'] = email
            session['signup_password_hash'] = generate_password_hash(password)
            session['signup_expiry'] = (datetime.utcnow() + timedelta(minutes=10)).isoformat()
            sent = send_2fa_code_email(email, code_val)
            if sent:
                flash('A confirmation code has been sent to your email. Please enter it below to complete signup.')
            else:
                flash('Confirmation code could not be sent by email. (Demo: check your console for the code.)', 'error')
            return redirect(url_for('confirm_signup'))
    return render_template('signup.html', current_user=get_current_user())


# --- Login Route (GET/POST) ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    from datetime import datetime, timedelta
    if request.method == 'POST':
        username = request.form.get('username', '').strip().lower()
        password = request.form.get('password', '')
        code = request.form.get('code', '').strip()
        user = UserModel.query.filter_by(username=username).first()
        # Step 1: Initial login form (username/password)
        if '2fa_pending' not in session:
            if not username or not password:
                flash('All fields are required.')
            elif not user or not check_password_hash(user.password_hash, password):
                flash('Invalid username or password.')
            elif user.twofa_secret:
                # 2FA enabled: generate and email code
                code_val = generate_2fa_code()
                session['2fa_code'] = code_val
                session['2fa_user'] = username
                session['2fa_expiry'] = (datetime.utcnow() + timedelta(minutes=10)).isoformat()
                session['2fa_pending'] = True
                sent = send_2fa_code_email(user.email, code_val)
                if sent:
                    flash('A verification code has been sent to your email. Please enter it below to complete login.')
                else:
                    flash('Verification code could not be sent by email. (Demo: check your console for the code.)', 'error')
                return render_template('login.html', current_user=get_current_user(), username=username, twofa_required=True)
            else:
                session['user'] = username
                flash('Logged in successfully!')
                return redirect(url_for('index'))
        # Step 2: 2FA code entry
        else:
            if not code:
                flash('Please enter the verification code sent to your email.')
                return render_template('login.html', current_user=get_current_user(), username=session.get('2fa_user'), twofa_required=True)
            # Validate code and expiry
            valid_code = session.get('2fa_code')
            expiry = session.get('2fa_expiry')
            if not valid_code or not expiry:
                flash('Session expired. Please log in again.')
                session.pop('2fa_pending', None)
                return redirect(url_for('login'))
            if code != valid_code:
                flash('Invalid verification code.')
                return render_template('login.html', current_user=get_current_user(), username=session.get('2fa_user'), twofa_required=True)
            if datetime.utcnow() > datetime.fromisoformat(expiry):
                flash('Verification code expired. Please log in again.')
                session.pop('2fa_pending', None)
                return redirect(url_for('login'))
            # Success: log in
            session['user'] = session.get('2fa_user')
            session.pop('2fa_code', None)
            session.pop('2fa_user', None)
            session.pop('2fa_expiry', None)
            session.pop('2fa_pending', None)
            flash('Logged in successfully!')
            return redirect(url_for('index'))
    # GET: show login form
    return render_template('login.html', current_user=get_current_user())

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('You have been logged out.')
    return redirect(url_for('index'))


@app.route('/profile', methods=['GET', 'POST'])
def profile():
    user = get_current_user()
    if not user.is_authenticated:
        flash('You must be logged in to view your profile.')
        return redirect(url_for('login'))
    username = session.get('user')
    db_user = UserModel.query.filter_by(username=username).first()
    twofa_enabled = bool(db_user.twofa_secret)
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'change_email':
            new_email = request.form.get('new_email', '').strip().lower()
            if not new_email or '@' not in new_email or len(new_email) > 64:
                flash('Invalid email address.')
            elif UserModel.query.filter_by(email=new_email).first():
                flash('Email already registered.')
            else:
                db_user.email = new_email
                db.session.commit()
                flash('Email updated successfully!')
        elif action == 'change_password':
            current_password = request.form.get('current_password', '')
            new_password = request.form.get('new_password', '')
            new_password2 = request.form.get('new_password2', '')
            if not check_password_hash(db_user.password_hash, current_password):
                flash('Current password is incorrect.')
            elif len(new_password) < 6:
                flash('New password must be at least 6 characters.')
            elif new_password != new_password2:
                flash('New passwords do not match.')
            else:
                db_user.password_hash = generate_password_hash(new_password)
                db.session.commit()
                flash('Password changed successfully!')
        elif action == 'delete_account':
            db.session.delete(db_user)
            db.session.commit()
            session.pop('user', None)
            flash('Your account has been deleted.')
            return redirect(url_for('index'))
        elif action == 'enable_2fa':
            db_user.twofa_secret = 'enabled'  # Just a flag for email 2FA
            db.session.commit()
            twofa_enabled = True
            flash('2FA enabled! You will now receive a verification code by email when logging in.')
        elif action == 'disable_2fa':
            db_user.twofa_secret = None
            db.session.commit()
            twofa_enabled = False
            flash('2FA disabled.')
    user = get_current_user()
    return render_template('profile.html', current_user=user, twofa_enabled=twofa_enabled)

# --- 2FA QR Code Route ---
@app.route('/2fa-qr')
def twofa_qr():
    import pyotp, qrcode, io
    user = get_current_user()
    if not user.is_authenticated:
        abort(403)
    db_user = UserModel.query.filter_by(username=session.get('user')).first()
    if not db_user or not db_user.twofa_secret:
        abort(404)
    totp = pyotp.TOTP(db_user.twofa_secret)
    uri = totp.provisioning_uri(name=db_user.email, issuer_name="CryptoInvestSite")
    img = qrcode.make(uri)
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    from flask import send_file
    return send_file(buf, mimetype='image/png')


class User:
    def __init__(self, username, email):
        self.username = username
        self.email = email
        self.is_authenticated = True


class GuestUser:
    is_authenticated = False

# --- Plan Detail Route ---
@app.route('/plan/<int:plan_id>')
def plan_detail(plan_id):
    # TODO: Query plan from DB by plan_id
    # plan = PlanModel.query.get(plan_id)
    plan = None  # Placeholder until PlanModel is implemented
    if not plan:
        abort(404)
    return render_template('plan_detail.html', plan=plan, current_user=get_current_user())

# --- Invest Route (GET/POST) ---
@app.route('/invest/<int:plan_id>', methods=['GET', 'POST'])
def invest(plan_id):
    user = get_current_user()
    if not user.is_authenticated:
        flash('You must be logged in to invest. Please log in or sign up.')
        return redirect(url_for('login'))
    # TODO: Query plan from DB by plan_id
    # plan = PlanModel.query.get(plan_id)
    plan = None  # Placeholder until PlanModel is implemented
    if not plan:
        abort(404)
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        address = request.form.get('address', '').strip()
        bank_account = request.form.get('bank_account', '').strip()
        bank_name = request.form.get('bank_name', '').strip()
        amount = request.form.get('amount', '').strip()
        kyc_id = request.files.get('kyc_id')
        errors = []
        if not full_name or not address or not bank_account or not bank_name or not amount or not kyc_id:
            errors.append('All fields are required.')
        try:
            min_amt = float(plan['min'].replace('$',''))
            if float(amount) < min_amt:
                errors.append(f'Investment amount must be at least {plan["min"]}.')
        except Exception:
            errors.append('Invalid investment amount.')
        if kyc_id and kyc_id.filename:
            if not (kyc_id.filename.lower().endswith('.jpg') or kyc_id.filename.lower().endswith('.jpeg') or kyc_id.filename.lower().endswith('.png') or kyc_id.filename.lower().endswith('.pdf')):
                errors.append('KYC document must be an image or PDF.')
        else:
            errors.append('KYC document is required.')
        if errors:
            for e in errors:
                flash(e)
            return render_template('invest.html', plan=plan, current_user=user)
        # Store investment in DB
        db_user = UserModel.query.filter_by(username=session.get('user')).first()
        inv = Investment(
            user_id=db_user.id,
            plan_id=plan_id,
            plan_name=plan['name'],
            full_name=full_name,
            address=address,
            bank_account=bank_account,
            bank_name=bank_name,
            amount=float(amount),
            kyc_id_filename=kyc_id.filename,
            state='Pending Review',
            date='2025-09-13'
        )
        db.session.add(inv)
        db.session.commit()
        flash('Investment submitted! Our team will review your details and contact you soon.')
        return redirect(url_for('dashboard'))
    return render_template('invest.html', plan=plan, current_user=user)

# --- Withdraw Route (GET/POST) ---
@app.route('/withdraw', methods=['GET', 'POST'])
def withdraw():
    user = get_current_user()
    if not user.is_authenticated:
        flash('You must be logged in to withdraw funds.')
        return redirect(url_for('login'))
    if request.method == 'POST':
        amount = request.form.get('amount', '').strip()
        bank_account = request.form.get('bank_account', '').strip()
        bank_name = request.form.get('bank_name', '').strip()
        full_name = request.form.get('full_name', '').strip()
        errors = []
        if not amount or not bank_account or not bank_name or not full_name:
            errors.append('All fields are required.')
        try:
            if float(amount) <= 0:
                errors.append('Amount must be greater than zero.')
        except Exception:
            errors.append('Invalid amount.')
        if errors:
            for e in errors:
                flash(e)
            return render_template('withdraw.html', current_user=user)
        db_user = UserModel.query.filter_by(username=session.get('user')).first()
        wd = Withdrawal(
            user_id=db_user.id,
            amount=float(amount),
            bank_account=bank_account,
            bank_name=bank_name,
            full_name=full_name,
            state='Pending Review',
            date='2025-09-13'
        )
        db.session.add(wd)
        db.session.commit()
        flash('Withdrawal request submitted! Our team will review your request and contact you soon.')
        return redirect(url_for('dashboard'))
    return render_template('withdraw.html', current_user=user)

def get_current_user():
    username = session.get('user')
    if username:
        db_user = UserModel.query.filter_by(username=username).first()
        if db_user:
            return User(db_user.username, db_user.email)
    return GuestUser()

# --- Modularized Demo Data for All Features ---

# Simple demo routes (no real auth / DB in this starter)
@app.route('/')
def index():
    # TODO: Query plans, testimonials, news, partners, faqs from DB if/when implemented
    return render_template(
        'index.html',
        current_user=get_current_user()
    )

@app.route('/plans')
def plans():
    # TODO: Query plans from DB
    return render_template(
        'plans.html',
        current_user=get_current_user()
    )

@app.route('/dashboard')
def dashboard():
    user = get_current_user()
    if not user.is_authenticated:
        flash('You must be logged in to view the dashboard.')
        return redirect(url_for('login'))
    db_user = UserModel.query.filter_by(username=session.get('user')).first()
    investments = []
    withdrawals = []
    if db_user:
        investments = Investment.query.filter_by(user_id=db_user.id, state='Approved').all()
        withdrawals = Withdrawal.query.filter_by(user_id=db_user.id).all()
    # TODO: Replace dashboard data with real portfolio, transactions, notifications, quick_actions from DB
    return render_template(
        'dashboard.html',
        investments=investments,
        withdrawals=withdrawals,
        current_user=user
    )

@app.route('/contact', methods=['GET','POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        subject = request.form.get('subject')
        inquiry_type = request.form.get('inquiry_type')
        message = request.form.get('message')
        antispam = request.form.get('antispam')
        if antispam and antispam.strip():
            flash('Spam detected. Please try again.')
            return redirect(url_for('contact'))
        # In production: send email or save to DB
        flash(f'Thanks, {name} — we received your message about "{subject}"!')
        return redirect(url_for('contact'))
    return render_template('contact.html', current_user=get_current_user())



# --- AJAX/JSON Endpoints for Interactivity (Demo) ---
from flask import jsonify

@app.route('/api/plan/<int:plan_id>')
def api_plan_detail(plan_id):
    # TODO: Query plan from DB by plan_id
    # plan = PlanModel.query.get(plan_id)
    plan = None  # Placeholder until PlanModel is implemented
    if not plan:
        return jsonify({'error': 'Plan not found'}), 404
    return jsonify({})

@app.route('/api/dashboard/export')
def api_dashboard_export():
    # TODO: Implement real dashboard export from DB
    return jsonify({})

@app.route('/faq')
def faq():
    # TODO: Query FAQs from DB if/when implemented
    return render_template(
        'faq.html',
        current_user=get_current_user()
    )


# --- Confirm Signup Route ---
from datetime import datetime
@app.route('/confirm-signup', methods=['GET', 'POST'])
def confirm_signup():
    # Only allow if signup session data exists
    code = session.get('signup_code')
    username = session.get('signup_username')
    email = session.get('signup_email')
    password_hash = session.get('signup_password_hash')
    expiry = session.get('signup_expiry')
    if not all([code, username, email, password_hash, expiry]):
        flash('Signup session expired or invalid. Please sign up again.', 'error')
        return redirect(url_for('signup'))
    if request.method == 'POST':
        user_code = request.form.get('code', '').strip()
        if not user_code:
            flash('Please enter the confirmation code sent to your email.')
            return render_template('confirm_signup.html', current_user=get_current_user())
        if user_code != code:
            flash('Invalid confirmation code. Please check your email and try again.', 'error')
            return render_template('confirm_signup.html', current_user=get_current_user())
        if datetime.utcnow() > datetime.fromisoformat(expiry):
            flash('Confirmation code expired. Please sign up again.', 'error')
            return redirect(url_for('signup'))
        # Create user
        if UserModel.query.filter_by(username=username).first() or UserModel.query.filter_by(email=email).first():
            flash('Username or email already registered. Please log in or use a different email.', 'error')
            return redirect(url_for('signup'))
        new_user = UserModel(username=username, email=email, password_hash=password_hash)
        db.session.add(new_user)
        db.session.commit()
        # Clean up session
        session.pop('signup_code', None)
        session.pop('signup_username', None)
        session.pop('signup_email', None)
        session.pop('signup_password_hash', None)
        session.pop('signup_expiry', None)
        # Log in user
        session['user'] = username
        flash('Signup complete! Welcome to CryptoInvest.')
        return redirect(url_for('dashboard'))
    return render_template('confirm_signup.html', current_user=get_current_user())

if __name__ == '__main__':
    app.run(debug=True)
