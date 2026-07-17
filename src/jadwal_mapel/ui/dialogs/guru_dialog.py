"""
Dialog form untuk menambah atau mengedit data Guru.
"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QSpinBox, QPushButton, QMessageBox
)
from PySide6.QtCore import Qt
from jadwal_mapel.database.models import Guru

class GuruDialog(QDialog):
    def __init__(self, parent=None, guru: Guru = None):
        super().__init__(parent)
        self.guru = guru
        self.is_edit = guru is not None
        
        self.setWindowTitle("Edit Guru" if self.is_edit else "Tambah Guru")
        self.setMinimumWidth(350)
        
        self._setup_ui()
        self._populate_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Field: Kode Guru
        layout.addWidget(QLabel("Kode Guru:"))
        self.input_kode = QLineEdit()
        self.input_kode.setPlaceholderText("Contoh: GR01")
        layout.addWidget(self.input_kode)
        
        # Field: Nama Guru
        layout.addWidget(QLabel("Nama Guru:"))
        self.input_nama = QLineEdit()
        self.input_nama.setPlaceholderText("Nama lengkap beserta gelar")
        layout.addWidget(self.input_nama)
        
        # Field: Maks Jam per Minggu
        layout.addWidget(QLabel("Maksimal Jam Mengajar (per Minggu):"))
        self.input_jam = QSpinBox()
        self.input_jam.setRange(1, 40)
        self.input_jam.setValue(24)  # Default
        layout.addWidget(self.input_jam)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self.btn_cancel = QPushButton("Batal")
        self.btn_cancel.clicked.connect(self.reject)
        
        self.btn_save = QPushButton("Simpan")
        self.btn_save.setObjectName("primaryButton")
        self.btn_save.clicked.connect(self.validate_and_accept)
        
        btn_layout.addWidget(self.btn_cancel)
        btn_layout.addWidget(self.btn_save)
        
        layout.addSpacing(10)
        layout.addLayout(btn_layout)

    def _populate_data(self):
        if self.is_edit and self.guru:
            self.input_kode.setText(self.guru.kode)
            self.input_nama.setText(self.guru.nama)
            self.input_jam.setValue(self.guru.max_jam_per_minggu)

    def validate_and_accept(self):
        kode = self.input_kode.text().strip()
        nama = self.input_nama.text().strip()
        
        if not kode:
            QMessageBox.warning(self, "Peringatan", "Kode Guru tidak boleh kosong.")
            self.input_kode.setFocus()
            return
            
        if not nama:
            QMessageBox.warning(self, "Peringatan", "Nama Guru tidak boleh kosong.")
            self.input_nama.setFocus()
            return
            
        self.accept()

    def get_data(self) -> dict:
        """Mengembalikan dictionary berisi data inputan."""
        return {
            "kode": self.input_kode.text().strip(),
            "nama": self.input_nama.text().strip(),
            "max_jam_per_minggu": self.input_jam.value()
        }
