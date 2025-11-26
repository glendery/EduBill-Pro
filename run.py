import sys
import os

# Menambahkan folder backend ke system path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.server import app

if __name__ == '__main__':
    # Host 0.0.0.0 agar bisa diakses dari luar Docker Container
    app.run(debug=True, host='0.0.0.0', port=5000)

   