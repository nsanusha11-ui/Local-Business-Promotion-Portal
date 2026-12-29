
import os
import sqlite3

from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, session
)
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from database import create_database, DATABASE

app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "localconnect-development-key"
)

# Initialize database
create_database()


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# HOME PAGE - Accessible without login
@app.route('/')
def home():
    return render_template('index.html')


# USER REGISTRATION
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if not name or not email or not password:
            flash('Please fill all fields.')
            return redirect(url_for('register'))

        if len(password) < 8:
            flash('Password must contain at least 8 characters.')
            return redirect(url_for('register'))

        conn = get_db_connection()

        try:
            conn.execute(
                """
                INSERT INTO users (name, email, password, role)
                VALUES (?, ?, ?, ?)
                """,
                (
                    name,
                    email,
                    generate_password_hash(password),
                    'customer'
                )
            )

            conn.commit()

        except sqlite3.IntegrityError:
            flash('Email already registered.')
            return redirect(url_for('register'))

        finally:
            conn.close()

        flash('Registration successful! Please login.')
        return redirect(url_for('login'))

    return render_template('register.html')


# LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        conn = get_db_connection()

        try:
            user = conn.execute(
                'SELECT * FROM users WHERE email = ?',
                (email,)
            ).fetchone()

        finally:
            conn.close()

        if user and check_password_hash(user['password'], password):

            session['user_id'] = user['id']
            session['email'] = user['email']
            session['name'] = user['name']
            session['role'] = user['role']

            flash('Login successful!')
            return redirect(url_for('dashboard'))

        flash('Invalid email or password.')
        return redirect(url_for('login'))

    return render_template('login.html')


# DASHBOARD - Login required
@app.route('/dashboard')
def dashboard():

    if 'user_id' not in session:
        flash('Please login to access dashboard.')
        return redirect(url_for('login'))

    return render_template('dashboard.html')


# LOGOUT
@app.route('/logout')
def logout():

    session.clear()
    flash('You have logged out successfully.')

    return redirect(url_for('home'))


# HEALTH CHECK
@app.route('/health')
def health():
    return {'status': 'ok'}


if __name__ == '__main__':

    app.run(
        host='0.0.0.0',
        port=int(os.environ.get('PORT', 5000)),
        debug=False
    )
