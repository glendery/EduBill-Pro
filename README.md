# 🎓 EduBill Pro - Secure School Payment System

EduBill Pro adalah sistem manajemen pembayaran sekolah berbasis web yang mengintegrasikan keamanan tingkat tinggi (**DevSecOps**) dan transparansi data menggunakan teknologi **Blockchain**.

Aplikasi ini dirancang untuk mengatasi masalah manipulasi data pembayaran SPP dengan mencatat setiap transaksi ke dalam *Immutable Ledger* (Buku Besar yang tidak dapat diubah).

![EduBill Dashboard](https://via.placeholder.com/800x400?text=Dashboard+EduBill+Pro)
*(Ganti link ini dengan screenshot dashboard aplikasi Anda nanti)*

## 🚀 Fitur Utama

* **🔐 Secure Authentication:** Password pengguna di-hash menggunakan `SHA-256` (Werkzeug Security).
* **⛓️ Blockchain Integrity:** Transaksi pembayaran dicatat dalam blok kriptografi (Proof-of-Work).
* **🐳 Dockerized:** Siap dijalankan di lingkungan apa saja menggunakan Docker Container.
* **💾 Data Persistence:** Database SQLite dan Ledger Blockchain tersimpan aman (tidak hilang saat restart).
* **👥 Multi-Role:** Dashboard khusus untuk **Admin (Kepala Sekolah)** dan **Wali Murid**.
* **📊 Financial Report:** Grafik pemasukan dan status tagihan real-time.

## 🛠️ Teknologi yang Digunakan

* **Backend:** Python 3.11, Flask
* **Database:** SQLite
* **Frontend:** HTML5, CSS3 (Glassmorphism UI)
* **Security:** Bandit (SAST), Password Hashing
* **Deployment:** Docker & Docker Compose

## 📦 Cara Menjalankan (Instalasi)

Pastikan Anda sudah menginstall **Docker Desktop**.

### 1. Clone Repository
```bash
git clone [https://github.com/glendery/EduBill-Pro.git](https://github.com/glendery/EduBill-Pro.git)
cd EduBill-Pro