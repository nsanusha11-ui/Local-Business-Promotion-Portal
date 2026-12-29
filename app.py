
import os
import sqlite3

from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, session
)
from werkzeug.security import check_password_hash

from database import create_database

app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "localconnect-development-secret-key"
)

DATABASE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "database.db"
)


# Create database tables automatically
create_database()


# Database connection
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Home page
@app.route('/')
def home():
    return render_template('index.html')


# Login page
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if not email or not password:
            flash('Please enter email and password.')
            return redirect(url_for('login'))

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
            session['role'] = user['role'] or 'customer'

            flash('Login successful!')
            return redirect(url_for('dashboard'))

        flash('Invalid email or password.')
        return redirect(url_for('login'))

    return render_template('login.html')


# Dashboard
@app.route('/dashboard')
def dashboard():

    if 'user_id' not in session:
        flash('Please login first.')
        return redirect(url_for('login'))

    return render_template('dashboard.html')


# Logout
@app.route('/logout')
def logout():

    session.clear()
    flash('You have logged out successfully.')

    return redirect(url_for('home'))


# Health check
@app.route('/health')
def health():
    return {'status': 'ok'}


if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=int(os.environ.get('PORT', 5000)),
        debug=False
    )
