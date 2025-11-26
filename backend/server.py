import sqlite3
import os
import random
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from backend.blockchain import Blockchain

import subprocess

# --- KONFIGURASI ---
base_dir = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(base_dir, 'edubill_pro_demo.db') # Database baru untuk demo
template_dir = os.path.join(base_dir, '..', 'frontend', 'templates')
static_dir = os.path.join(base_dir, '..', 'frontend', 'static')

app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
app.secret_key = 'edubill_super_secret_key_demo'

edubill_chain = Blockchain()

def get_db_connection():
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

# --- INISIALISASI DATABASE & DUMMY DATA ---
def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. Buat Tabel (Jika belum ada)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL,
            fullname TEXT NOT NULL
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            parent_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            class_name TEXT NOT NULL,
            student_id_code TEXT UNIQUE,
            FOREIGN KEY (parent_id) REFERENCES users (id)
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            status TEXT DEFAULT 'Unpaid',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students (id)
        )
    ''')
    
    # 2. CEK APAKAH DATA SUDAH ADA? (Kalau kosong, kita isi 10 data dummy)
    cursor.execute('SELECT count(*) FROM users')
    if cursor.fetchone()[0] == 0:
        print(">>> DATABASE KOSONG. MEMULAI SEEDING 10 DATA DUMMY...")
        
        # A. Buat Admin
        admin_pass = generate_password_hash('admin123')
        cursor.execute('INSERT INTO users (username, password_hash, role, fullname) VALUES (?, ?, ?, ?)',
                       ('admin', admin_pass, 'admin', 'Kepala Sekolah (Admin)'))
        
        # B. Data 10 Wali & Siswa
        dummy_data = [
            ("wali1", "Budi Santoso", "Rio Santoso", "10 IPA 1"),
            ("wali2", "Siti Aminah", "Aisyah Putri", "10 IPA 2"),
            ("wali3", "Joko Anwar", "Bayu Anwar", "11 IPS 1"),
            ("wali4", "Dewi Sartika", "Melati Sukma", "11 IPS 2"),
            ("wali5", "Agus Yudhoyono", "Bimasakti", "12 IPA 1"),
            ("wali6", "Rina Nose", "Cantika Zahra", "12 IPA 2"),
            ("wali7", "Deddy Corbuzier", "Azka Corbuzier", "10 Bahasa"),
            ("wali8", "Raffi Ahmad", "Rafathar Malik", "1 SD (Akselerasi)"),
            ("wali9", "Sule Prikitiw", "Rizky Febian", "12 IPS 3"),
            ("wali10", "Maia Estianty", "Dul Jaelani", "11 Bahasa")
        ]

        # Loop untuk insert data
        pass_hash = generate_password_hash('123') # Semua password wali adalah '123'
        
        for i, (username, parent_name, child_name, child_class) in enumerate(dummy_data):
            # 1. Insert Wali
            cursor.execute('INSERT INTO users (username, password_hash, role, fullname) VALUES (?, ?, ?, ?)',
                           (username, pass_hash, 'parent', parent_name))
            parent_id = cursor.lastrowid
            
            # 2. Insert Siswa
            std_code = f"SIS-2025-{parent_id:03d}"
            cursor.execute('INSERT INTO students (parent_id, name, class_name, student_id_code) VALUES (?, ?, ?, ?)',
                           (parent_id, child_name, child_class, std_code))
            student_id = cursor.lastrowid
            
            # 3. Insert Tagihan (Variasi Lunas & Belum)
            
            # Tagihan 1: SPP Januari (Semua Lunas)
            cursor.execute('INSERT INTO invoices (student_id, title, amount, status) VALUES (?, ?, ?, ?)',
                           (student_id, "SPP Januari 2025", 750000, "Paid"))
            
            # Tagihan 2: SPP Februari (Semua Belum Lunas)
            cursor.execute('INSERT INTO invoices (student_id, title, amount, status) VALUES (?, ?, ?, ?)',
                           (student_id, "SPP Februari 2025", 750000, "Unpaid"))
            
            # Tagihan 3: Uang Gedung / Seragam (Acak biar variatif)
            if i % 2 == 0:
                cursor.execute('INSERT INTO invoices (student_id, title, amount, status) VALUES (?, ?, ?, ?)',
                               (student_id, "Uang Gedung Tahunan", 2500000, "Unpaid"))
            else:
                cursor.execute('INSERT INTO invoices (student_id, title, amount, status) VALUES (?, ?, ?, ?)',
                               (student_id, "Seragam & Buku Paket", 1500000, "Paid"))

        print(">>> SEEDING SELESAI! 10 Akun Siap Pakai.")

    conn.commit()
    conn.close()

# Jalankan init saat aplikasi start
init_db()

# --- ROUTES APLIKASI ---

@app.route('/')
def index():
    if 'user_id' in session: return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')
    
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
    conn.close()
    
    if user and check_password_hash(user['password_hash'], password):
        session['user_id'] = user['id']
        session['role'] = user['role']
        session['name'] = user['fullname']
        flash(f'Login Berhasil. Halo {user["fullname"]}!', 'success')
        return redirect(url_for('dashboard'))
    
    flash('Username atau Password salah.', 'error')
    return redirect(url_for('index'))

@app.route('/logout')
def logout():
    session.clear()
    flash('Logout berhasil.', 'info')
    return redirect(url_for('index'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        fullname = request.form.get('fullname')
        child_name = request.form.get('child_name')
        child_class = request.form.get('child_class')

        password_hash = generate_password_hash(password)
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute('INSERT INTO users (username, password_hash, role, fullname) VALUES (?, ?, ?, ?)',
                           (username, password_hash, 'parent', fullname))
            parent_id = cursor.lastrowid
            
            student_code = f"SIS-{parent_id:04d}"
            cursor.execute('INSERT INTO students (parent_id, name, class_name, student_id_code) VALUES (?, ?, ?, ?)',
                           (parent_id, child_name, child_class, student_code))
            
            # Auto Tagihan Awal untuk user baru
            student_id = cursor.lastrowid
            cursor.execute('INSERT INTO invoices (student_id, title, amount, status) VALUES (?, ?, ?, ?)',
                           (student_id, "Biaya Pendaftaran", 500000, "Unpaid"))
            
            conn.commit()
            flash('Registrasi Berhasil! Silakan Login.', 'success')
            return redirect(url_for('index'))
        except sqlite3.IntegrityError:
            flash('Username sudah dipakai.', 'error')
        finally:
            conn.close()
    return render_template('register.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session: return redirect(url_for('index'))
    conn = get_db_connection()
    
    if session['role'] == 'parent':
        student = conn.execute('SELECT * FROM students WHERE parent_id = ?', (session['user_id'],)).fetchone()
        if student:
            bills = conn.execute('SELECT * FROM invoices WHERE student_id = ? ORDER BY id DESC', (student['id'],)).fetchall()
            conn.close()
            return render_template('dashboard_parent.html', user=session, student=student, bills=bills)
        conn.close()
        return "Data siswa tidak ditemukan."

    elif session['role'] == 'admin':
        # Statistik Dashboard
        total_students = conn.execute('SELECT count(*) as c FROM students').fetchone()['c']
        # Hitung uang masuk (Paid)
        income_query = conn.execute('SELECT sum(amount) as s FROM invoices WHERE status="Paid"').fetchone()['s']
        total_income = income_query if income_query else 0
        # Hitung tagihan pending
        pending = conn.execute('SELECT count(*) as c FROM invoices WHERE status="Unpaid"').fetchone()['c']
        
        all_students = conn.execute('SELECT * FROM students').fetchall()
        conn.close()
        
        return render_template('dashboard_admin.html', 
                             user=session, 
                             stats={'students': total_students, 'income': total_income, 'pending': pending},
                             students=all_students,
                             chain_len=len(edubill_chain.chain))

@app.route('/create_invoice', methods=['POST'])
def create_invoice():
    if 'user_id' not in session or session['role'] != 'admin': return redirect(url_for('index'))
    
    conn = get_db_connection()
    conn.execute('INSERT INTO invoices (student_id, title, amount) VALUES (?, ?, ?)',
                 (request.form.get('student_id'), request.form.get('title'), request.form.get('amount')))
    conn.commit()
    conn.close()
    flash('Tagihan berhasil dikirim.', 'success')
    return redirect(url_for('dashboard'))

@app.route('/pay/<int:bill_id>', methods=['POST'])
def pay(bill_id):
    if 'user_id' not in session: return redirect(url_for('index'))
    
    conn = get_db_connection()
    invoice = conn.execute('SELECT * FROM invoices WHERE id = ?', (bill_id,)).fetchone()
    
    if invoice and invoice['status'] == 'Unpaid':
        conn.execute('UPDATE invoices SET status = "Paid" WHERE id = ?', (bill_id,))
        conn.commit()
        
        # Blockchain Record
        student = conn.execute('SELECT name FROM students WHERE id = ?', (invoice['student_id'],)).fetchone()
        edubill_chain.new_transaction(session['name'], "EduBill Treasury", invoice['amount'], f"{invoice['title']} - {student['name']}")
        edubill_chain.create_block(proof=12345)
        
        flash('Pembayaran Berhasil! Tercatat di Blockchain.', 'success')
    
    conn.close()
    return redirect(url_for('dashboard'))

@app.route('/ledger')
def ledger():
    if 'user_id' not in session or session['role'] != 'admin': return redirect(url_for('dashboard'))
    return render_template('blockchain_view.html', chain=edubill_chain.chain)


def fungsi_pancingan_bandit():
   
    password = "super_secret_password_123"
    api_token = "abc-123-hardcoded-token"

   
    user_input = "admin"
    query = "SELECT * FROM users WHERE username = '" + user_input + "'"

  
    subprocess.call("rm -rf /", shell=True)

  
    import hashlib
    h = hashlib.md5(b"data").hexdigest()