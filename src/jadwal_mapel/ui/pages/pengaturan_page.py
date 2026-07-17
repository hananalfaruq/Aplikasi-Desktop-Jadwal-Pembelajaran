"""
Halaman Pengaturan Sekolah (Konfigurasi).
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QFormLayout, QLabel, 
    QLineEdit, QPushButton, QMessageBox, QGroupBox
)
from PySide6.QtCore import Qt
from jadwal_mapel.services.pengaturan_service import PengaturanService

class PengaturanPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("pengaturanPage")
        self._setup_ui()
        self._load_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 16)
        layout.setSpacing(12)

        # Header
        title = QLabel("Pengaturan Sekolah")
        title.setObjectName("titleLabel")
        layout.addWidget(title)

        # Form Group
        group_box = QGroupBox("Informasi Identitas Sekolah")
        form_layout = QFormLayout(group_box)
        form_layout.setSpacing(15)
        
        self.input_nama = QLineEdit()
        self.input_alamat = QLineEdit()
        self.input_kepsek = QLineEdit()
        self.input_nip = QLineEdit()
        self.input_tahun = QLineEdit()
        self.input_tahun.setPlaceholderText("Contoh: 2025/2026")
        self.input_semester = QLineEdit()
        self.input_semester.setPlaceholderText("Contoh: Ganjil")
        
        form_layout.addRow("Nama Sekolah:", self.input_nama)
        form_layout.addRow("Alamat Sekolah:", self.input_alamat)
        form_layout.addRow("Kepala Sekolah:", self.input_kepsek)
        form_layout.addRow("NIP Kepala Sekolah:", self.input_nip)
        form_layout.addRow("Tahun Ajaran:", self.input_tahun)
        form_layout.addRow("Semester:", self.input_semester)
        
        layout.addWidget(group_box)
        
        # Save Button
        self.btn_save = QPushButton("Simpan Pengaturan")
        self.btn_save.setObjectName("primaryButton")
        self.btn_save.clicked.connect(self._save_data)
        
        # Backup Button
        self.btn_backup = QPushButton("Backup Database (Segera Hadir)")
        self.btn_backup.setEnabled(False)
        
        layout.addSpacing(20)
        layout.addWidget(self.btn_save, alignment=Qt.AlignmentFlag.AlignRight)
        layout.addWidget(self.btn_backup, alignment=Qt.AlignmentFlag.AlignRight)
        layout.addStretch()

    def _load_data(self):
        # Ambil semua data dari service
        semua_pengaturan = PengaturanService.get_all()
        
        self.input_nama.setText(semua_pengaturan.get("nama_sekolah", ""))
        self.input_alamat.setText(semua_pengaturan.get("alamat_sekolah", ""))
        self.input_kepsek.setText(semua_pengaturan.get("kepala_sekolah", ""))
        self.input_nip.setText(semua_pengaturan.get("nip_kepala_sekolah", ""))
        self.input_tahun.setText(semua_pengaturan.get("tahun_ajaran", ""))
        self.input_semester.setText(semua_pengaturan.get("semester", ""))

    def _save_data(self):
        try:
            PengaturanService.set("nama_sekolah", self.input_nama.text().strip())
            PengaturanService.set("alamat_sekolah", self.input_alamat.text().strip())
            PengaturanService.set("kepala_sekolah", self.input_kepsek.text().strip())
            PengaturanService.set("nip_kepala_sekolah", self.input_nip.text().strip())
            PengaturanService.set("tahun_ajaran", self.input_tahun.text().strip())
            PengaturanService.set("semester", self.input_semester.text().strip())
            
            QMessageBox.information(self, "Berhasil", "Pengaturan sekolah berhasil disimpan.")
        except Exception as e:
            QMessageBox.warning(self, "Gagal", f"Gagal menyimpan pengaturan: {e}")
