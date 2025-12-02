import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv
import requests

load_dotenv()


app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'dev-secret')
DATABASE_URL = os.getenv('DATABASE_URL')


# --- Helper: conexión ---
def get_db():
    conn = psycopg2.connect(DATABASE_URL)
    return conn

# --- Rutas ---
@app.route('/')
def index():
    if session.get('user'):
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        conn = get_db()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute('SELECT * FROM usuarios WHERE username = %s AND activo = TRUE', (username,))
        user = cur.fetchone()
        cur.close()
        conn.close()
        if user and check_password_hash(user['password_hash'], password):
                session['user'] = {'id': user['id'], 'username': user['username'], 'rol': user['rol'], 'nombre': user.get('nombre')}
                flash('Inicio de sesión exitoso', 'success')
                return redirect(url_for('dashboard'))
        else:
                flash('Usuario o contraseña incorrectos', 'danger')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    # Ruta pensada para crear usuarios (puedes restringirla a admin luego)
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        nombre = request.form.get('nombre')
        email = request.form.get('email')
        password_hash = generate_password_hash(password)
        conn = get_db()
        cur = conn.cursor()
        try:
            cur.execute('INSERT INTO usuarios (username, password_hash, nombre, email) VALUES (%s,%s,%s,%s)',
                        (username, password_hash, nombre, email))
            conn.commit()
            flash('Usuario creado correctamente', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            conn.rollback()
            flash('Error creando usuario: ' + str(e), 'danger')
        finally:
            cur.close()
            conn.close()
        return render_template('register.html')
    
@app.route('/dashboard')
def dashboard():
    if not session.get('user'):
        return redirect(url_for('login'))
    user = session.get('user')
    return render_template('dashboard.html', user=user)

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('Sesión cerrada', 'info')
    return redirect(url_for('login'))

# --- Ejemplo: envío de mensaje por WhatsApp Business API (placeholder) ---
def send_whatsapp_message(phone_number: str, text: str):
    api_url = os.getenv('WHATSAPP_API_URL')
    token = os.getenv('WHATSAPP_TOKEN')
    if not api_url or not token:
        raise RuntimeError('Credenciales de WhatsApp no configuradas')
    
    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }
    payload = {
        'messaging_product': 'whatsapp',
        'to': phone_number,
        'type': 'text',
        'text': {'body': text}
    }
    resp = requests.post(api_url, headers=headers, json=payload)
    return resp

# Ruta demo para notificar (solo ejemplo)
@app.route('/notify/<phone>')
def notify(phone):
    if not session.get('user'):
        return redirect(url_for('login'))
    try:
        r = send_whatsapp_message(phone, 'Hola desde Enith Lemos — tu cita ha sido registrada')
        return f'WhatsApp API responded: {r.status_code} - {r.text}'
    except Exception as e:
        return f'Error: {str(e)}', 500


if __name__ == '__main__':
    app.run(debug=True)
    