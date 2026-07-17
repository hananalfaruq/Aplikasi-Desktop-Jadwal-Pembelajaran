"""
Halaman Generate Jadwal Otomatis.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QTextEdit, QMessageBox, QProgressBar
)
from PySide6.QtCore import Qt, QThread, Signal

from jadwal_mapel.services.scheduler_service import SchedulerService, SchedulerResult

class GeneratorThread(QThread):
    finished = Signal(SchedulerResult)
    
    def run(self):
        result = SchedulerService.generate_jadwal(nama_versi="Jadwal Otomatis Generate", time_limit_seconds=30.0)
        self.finished.emit(result)


class GeneratePage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("generatePage")
        self.generator_thread = None
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Header
        title = QLabel("Generate Jadwal Otomatis")
        title.setObjectName("titleLabel")
        layout.addWidget(title)
        
        desc = QLabel("Jalankan mesin Google OR-Tools untuk menyusun jadwal secara otomatis berdasarkan data penugasan, guru, kelas, dan struktur waktu yang telah Anda buat.")
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #a6adc8; font-size: 11pt;")
        layout.addWidget(desc)
        
        # Action Area
        action_layout = QHBoxLayout()
        self.btn_generate = QPushButton("Mulai Generate Jadwal")
        self.btn_generate.setObjectName("primaryButton")
        self.btn_generate.setMinimumHeight(45)
        self.btn_generate.setMinimumWidth(200)
        self.btn_generate.setStyleSheet("font-size: 12pt; font-weight: bold;")
        self.btn_generate.clicked.connect(self._start_generation)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0) # Indeterminate mode
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setVisible(False)
        self.progress_bar.setFixedHeight(10)
        
        action_layout.addWidget(self.btn_generate)
        action_layout.addStretch()
        
        layout.addLayout(action_layout)
        layout.addWidget(self.progress_bar)
        
        # Log Area
        layout.addWidget(QLabel("Log Eksekusi & Laporan:"))
        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)
        self.log_area.setStyleSheet("background-color: #11111b; font-family: monospace; font-size: 10pt; padding: 10px; border-radius: 5px;")
        layout.addWidget(self.log_area)
        
        self.btn_lihat_hasil = QPushButton("Lihat Hasil di Editor")
        self.btn_lihat_hasil.setObjectName("primaryButton")
        self.btn_lihat_hasil.setVisible(False)
        self.btn_lihat_hasil.clicked.connect(self._go_to_editor)
        layout.addWidget(self.btn_lihat_hasil, alignment=Qt.AlignmentFlag.AlignRight)

    def _log(self, text: str, color: str = "#cdd6f4"):
        """Menambahkan text ke log dengan warna."""
        self.log_area.append(f'<span style="color: {color};">{text}</span>')

    def _start_generation(self):
        self.btn_generate.setEnabled(False)
        self.btn_lihat_hasil.setVisible(False)
        self.progress_bar.setVisible(True)
        self.log_area.clear()
        
        self._log("Memulai inisialisasi mesin Google OR-Tools CP-SAT...", "#89b4fa")
        self._log("Membaca data penugasan, ketersediaan, dan batasan jadwal...")
        
        self.generator_thread = GeneratorThread()
        self.generator_thread.finished.connect(self._on_generation_finished)
        self.generator_thread.start()

    def _on_generation_finished(self, result: SchedulerResult):
        self.btn_generate.setEnabled(True)
        self.progress_bar.setVisible(False)
        
        if result.is_success:
            self._log(f"<br>✅ SUKSES: {result.message}", "#a6e3a1")
            self._log(f"Jadwal disimpan sebagai versi ID: {result.versi_id}")
            self.btn_lihat_hasil.setVisible(True)
        else:
            self._log(f"<br>❌ GAGAL: {result.message}", "#f38ba8")
            self._log("Tindakan yang disarankan: Periksa apakah ada guru yang jam mengajarnya melebihi jumlah sub-slot yang tersedia (karena ketersediaannya dibatasi).", "#f9e2af")

    def _go_to_editor(self):
        # Trigger navigation to Editor page via main window
        # For now, just show a message since Editor is not fully implemented
        QMessageBox.information(self, "Info", "Navigasi ke Editor Jadwal akan diimplementasikan di Fase 4.")
