import hashlib
import json
import os
from time import time

class Blockchain:
    def __init__(self):
        # Tentukan lokasi file penyimpanan (supaya tidak hilang)
        self.chain_file = os.path.join(os.path.dirname(__file__), 'chain_data.json')
        
        self.chain = []
        self.pending_transactions = []
        
        # Cek apakah sudah ada file backup sebelumnya?
        if os.path.exists(self.chain_file):
            self.load_chain()
        else:
            # Kalau belum ada, buat Genesis Block
            self.create_block(proof=100, previous_hash='0')

    def create_block(self, proof, previous_hash=None):
        block = {
            'index': len(self.chain) + 1,
            'timestamp': time(),
            'transactions': self.pending_transactions,
            'proof': proof,
            'previous_hash': previous_hash or self.hash(self.chain[-1]),
        }
        self.pending_transactions = []
        self.chain.append(block)
        
        # FITUR BARU: Simpan ke Hard Disk setiap kali blok tercipta
        self.save_chain()
        
        return block

    def new_transaction(self, sender, recipient, amount, description):
        self.pending_transactions.append({
            'sender': sender,
            'recipient': recipient,
            'amount': amount,
            'description': description,
        })
        return self.last_block['index'] + 1

    @staticmethod
    def hash(block):
        block_string = json.dumps(block, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    @property
    def last_block(self):
        return self.chain[-1]

    # --- FUNGSI BARU UNTUK PERSISTENCE ---
    def save_chain(self):
        """Menyimpan seluruh rantai blok ke file JSON"""
        with open(self.chain_file, 'w') as f:
            json.dump(self.chain, f, indent=4)

    def load_chain(self):
        """Membaca file JSON saat server nyala kembali"""
        try:
            with open(self.chain_file, 'r') as f:
                self.chain = json.load(f)
            print(f">>> BLOCKCHAIN RESTORED: {len(self.chain)} Blocks Loaded.")
        except (ValueError, FileNotFoundError):
            print(">>> Error loading chain, creating new Genesis Block.")
            self.create_block(proof=100, previous_hash='0')