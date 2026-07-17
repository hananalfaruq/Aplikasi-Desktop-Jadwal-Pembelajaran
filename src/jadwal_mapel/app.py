"""
Application entry point. Setup PySide6, theme, font, and database.
"""
import sys
import os
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont

from jadwal_mapel.database.engine import init_db, get_session
from jadwal_mapel.database.seed import run_all_seeds
from jadwal_mapel.main_window import MainWindow

def setup_theme(app: QApplication):
    """Load QSS stylesheet untuk Catppuccin Mocha Dark Theme."""
    app.setStyle("Fusion")
    
    # Load QSS file
    qss_path = os.path.join(os.path.dirname(__file__), "resources", "styles", "style.qss")
    if os.path.exists(qss_path):
        with open(qss_path, "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    else:
        print(f"Warning: QSS file not found at {qss_path}")

def setup_font(app: QApplication):
    """Set global font ke Segoe UI."""
    font = QFont("Segoe UI", 10)
    app.setFont(font)

def init_database():
    """Inisialisasi SQLite database dan jalankan seed data jika kosong."""
    init_db()
    session = get_session()
    try:
        run_all_seeds(session)
    finally:
        session.close()

def main():
    """Entry point utama aplikasi."""
    app = QApplication(sys.argv)
    
    # Setup
    setup_theme(app)
    setup_font(app)
    init_database()
    
    # Tampilkan jendela utama
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
