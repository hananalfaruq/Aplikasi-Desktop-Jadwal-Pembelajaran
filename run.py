"""
Aplikasi Penyusun Jadwal Mengajar Guru Otomatis
Entry point untuk menjalankan aplikasi.
"""
import sys
import os

# Tambahkan src/ ke path agar package bisa diimport
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from jadwal_mapel.app import main

if __name__ == '__main__':
    main()
