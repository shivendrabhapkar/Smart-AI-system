import os
import sqlite3
import openai
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, jsonify, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'super_secret_ai_system_key'

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    upload_dir = os.path.join(app.root_path, 'static', 'uploads')
    os.makedirs(upload_dir, exist_ok=True)
    
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message TEXT NOT NULL,
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    try:
        conn.execute('ALTER TABLE complaints ADD COLUMN category TEXT DEFAULT "General"')
    except sqlite3.OperationalError:
        pass
    try:
        conn.execute('ALTER TABLE complaints ADD COLUMN user_id INTEGER')
    except sqlite3.OperationalError:
        pass
    try:
        conn.execute('ALTER TABLE complaints ADD COLUMN image_path TEXT')
    except sqlite3.OperationalError:
        pass
    try:
        conn.execute('ALTER TABLE complaints ADD COLUMN status TEXT DEFAULT "Pending"')
    except sqlite3.OperationalError:
        pass
        
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'user'
        )
    ''')
    
    admin_exists = conn.execute('SELECT * FROM users WHERE username = ?', ('testadmin1@gmail.com',)).fetchone()
    if not admin_exists:
        admin_hash = generate_password_hash('testadmin1')
        conn.execute('INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)', ('testadmin1@gmail.com', admin_hash, 'admin'))

    conn.commit()
    conn.close()

init_db()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'role' not in session or session['role'] != 'admin':
            return "403 Forbidden: Administrator access required.", 403
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/submit', methods=['GET', 'POST'])
@login_required
def submit():
    if request.method == 'POST':
        message = request.form.get('message', '')
        category = request.form.get('category', 'General')
        user_id = session.get('user_id')
        
        image_path = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '':
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.root_path, 'static', 'uploads', filename))
                image_path = f"uploads/{filename}"

        if message:
            conn = get_db_connection()
            conn.execute('INSERT INTO complaints (message, category, user_id, image_path, status) VALUES (?, ?, ?, ?, ?)', (message, category, user_id, image_path, 'Pending'))
            conn.commit()
            conn.close()
            return redirect(url_for('confirmation'))
    return render_template('submit.html')

@app.route('/confirmation')
def confirmation():
    return render_template('confirmation.html')

@app.route('/complaints')
@login_required
def complaints():
    conn = get_db_connection()
    if session.get('role') == 'admin':
        complaints = conn.execute('SELECT * FROM complaints ORDER BY date DESC').fetchall()
    else:
        user_id = session.get('user_id')
        complaints = conn.execute('SELECT * FROM complaints WHERE user_id = ? ORDER BY date DESC', (user_id,)).fetchall()
    conn.close()
    return render_template('complaints.html', complaints=complaints)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        try:
            role = 'admin' if username == 'testadmin1@gmail.com' and password == 'testadmin1' else 'user'
            conn.execute('INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)', 
                         (username, generate_password_hash(password), role))
            conn.commit()
        except sqlite3.IntegrityError:
            pass # Proceed to login check safely if it already exists natively.
        
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password_hash'], password):
            session.clear()
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            if user['role'] == 'admin':
                return redirect(url_for('dashboard'))
            return redirect(url_for('home'))
        else:
            return "Invalid login credentials.", 401

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        
        if user:
            if check_password_hash(user['password_hash'], password):
                session.clear()
                session['user_id'] = user['id']
                session['username'] = user['username']
                session['role'] = user['role']
                conn.close()
                if user['role'] == 'admin':
                    return redirect(url_for('dashboard'))
                return redirect(url_for('home'))
            else:
                conn.close()
                return "Invalid password.", 401
        else:
            try:
                role = 'admin' if username == 'testadmin1@gmail.com' and password == 'testadmin1' else 'user'
                conn.execute('INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)', 
                             (username, generate_password_hash(password), role))
                conn.commit()
                user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
                session.clear()
                session['user_id'] = user['id']
                session['username'] = user['username']
                session['role'] = user['role']
                conn.close()
                return redirect(url_for('home'))
            except Exception as e:
                conn.close()
                return "Registration error.", 500
    return render_template('login.html')

@app.route('/api/resolve/<int:id>', methods=['POST'])
@login_required
@admin_required
def resolve_complaint(id):
    conn = get_db_connection()
    conn.execute('UPDATE complaints SET status = ? WHERE id = ?', ('Resolved', id))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

@app.route('/dashboard')
@login_required
@admin_required
def dashboard():
    conn = get_db_connection()
    total_complaints = conn.execute('SELECT COUNT(*) FROM complaints').fetchone()[0]
    latest_complaints = conn.execute('SELECT * FROM complaints ORDER BY date DESC LIMIT 5').fetchall()
    all_complaints = conn.execute('SELECT * FROM complaints ORDER BY date DESC').fetchall()
    
    category_counts = conn.execute('SELECT category, COUNT(*) as count FROM complaints GROUP BY category ORDER BY count DESC').fetchall()
    category_labels = [row['category'] for row in category_counts]
    category_data = [row['count'] for row in category_counts]
    top_category = category_labels[0] if category_labels else "None"

    conn.close()
    return render_template('dashboard.html', total=total_complaints, latest=latest_complaints, all_complaints=all_complaints, 
                           cat_labels=category_labels, cat_data=category_data, top_category=top_category)

@app.route('/api/summarize', methods=['GET'])
@login_required
@admin_required
def summarize_complaints():
    conn = get_db_connection()
    complaints = conn.execute('SELECT message FROM complaints ORDER BY date DESC').fetchall()
    conn.close()

    api_key = os.environ.get('OPENAI_API_KEY')
    if not api_key:
        return jsonify({"error": "OPENAI_API_KEY not found in environment. Please export it and restart the wrapper."}), 500

    if not complaints:
        return jsonify({"summary": "No complaints available to summarize."})

    text_to_summarize = "\n".join([c['message'] for c in complaints])
    
    try:
        client = openai.OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a professional assistant. Summarize the following community complaints into a short, structured summary of the main issues. Keep it within 2-3 lines max. Be concise and clear."},
                {"role": "user", "content": text_to_summarize}
            ]
        )
        summary = response.choices[0].message.content
        return jsonify({"summary": summary})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/transcribe', methods=['POST'])
def transcribe_audio():
    api_key = os.environ.get('OPENAI_API_KEY')
    if not api_key:
        return jsonify({"error": "OPENAI_API_KEY not found in environment."}), 500
    
    if 'audio' not in request.files:
        return jsonify({"error": "No audio file provided."}), 400
        
    audio_file = request.files['audio']
    if audio_file.filename == '':
        return jsonify({"error": "No selected file."}), 400

    # Save temp file
    temp_path = "temp_audio.webm"
    audio_file.save(temp_path)

    try:
        client = openai.OpenAI(api_key=api_key)
        with open(temp_path, "rb") as file:
            transcription = client.audio.transcriptions.create(
                model="whisper-1", 
                file=file
            )
        os.remove(temp_path)
        return jsonify({"text": transcription.text})
    except Exception as e:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
