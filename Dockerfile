# Gunakan Python 3.11 agar kompatibel dengan library terbaru
FROM python:3.11-slim

# Set folder kerja dalam container
WORKDIR /app

# Salin dan install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Salin seluruh kode aplikasi
COPY . .

# Buka port 5000
EXPOSE 5000

# Jalankan aplikasi
CMD ["python", "run.py"]