"""
Dialog form untuk menambah atau mengedit data Ruang.
"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QSpinBox, QCheckBox, QPushButton, QMessageBox
)
from PySide6.QtCore import Qt
from jadwal_mapel.database.models import Ruang

class RuangDialog(QDialog):
    def __init__(self, parent=None, ruang: Ruang = None):
        super().__init__(parent)
        self.ruang = ruang
        self.is_edit = ruang is not None
        
        self.setWindowTitle("Edit Ruang" if self.is_edit else "Tambah Ruang")
        self.setMinimumWidth(350)
        
        self._setup_ui()
        self._populate_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Field: Kode
        layout.addWidget(QLabel("Kode Ruang:"))
        self.input_kode = QLineEdit()
        self.input_kode.setPlaceholderText("Contoh: R-101, LAB-KOM, dll.")
        layout.addWidget(self.input_kode)
        
        # Field: Nama
        layout.addWidget(QLabel("Nama Ruang:"))
        self.input_nama = QLineEdit()
        self.input_nama.setPlaceholderText("Contoh: Ruang Kelas 10A")
        layout.addWidget(self.input_nama)
        
        # Field: Kapasitas
        layout.addWidget(QLabel("Kapasitas (Siswa):"))
        self.input_kapasitas = QSpinBox()
        self.input_kapasitas.setRange(10, 100)
        self.input_kapasitas.setValue(40)
        layout.addWidget(self.input_kapasitas)
        
        # Field: Aktif
        self.input_aktif = QCheckBox("Ruang Aktif (Bisa Digunakan)")
        self.input_aktif.setChecked(True)
        layout.addWidget(self.input_aktif)
        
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
        if self.is_edit and self.ruang:
            self.input_kode.setText(self.ruang.kode)
            self.input_nama.setText(self.ruang.nama)
            self.input_kapasitas.setValue(self.ruang.kapasitas)
            self.input_aktif.setChecked(self.ruang.aktif)

    def validate_and_accept(self):
        kode = self.input_kode.text().strip()
        nama = self.input_nama.text().strip()
        
        if not kode:
            QMessageBox.warning(self, "Peringatan", "Kode Ruang tidak boleh kosong.")
            self.input_kode.setFocus()
            return
            
        if not nama:
            QMessageBox.warning(self, "Peringatan", "Nama Ruang tidak boleh kosong.")
            self.input_nama.setFocus()
            return
            
        self.accept()

    def get_data(self) -> dict:
        return {
            "kode": self.input_kode.text().strip(),
            "nama": self.input_nama.text().strip(),
            "kapasitas": self.input_kapasitas.value(),
            "aktif": self.input_aktif.isChecked()
        }
