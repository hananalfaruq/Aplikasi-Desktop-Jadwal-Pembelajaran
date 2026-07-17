"""
Dialog form untuk menambah atau mengedit data Kelas.
"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QComboBox, QPushButton, QMessageBox
)
from PySide6.QtCore import Qt
from jadwal_mapel.database.models import Kelas

class KelasDialog(QDialog):
    def __init__(self, parent=None, kelas: Kelas = None):
        super().__init__(parent)
        self.kelas = kelas
        self.is_edit = kelas is not None
        
        self.setWindowTitle("Edit Kelas" if self.is_edit else "Tambah Kelas")
        self.setMinimumWidth(350)
        
        self._setup_ui()
        self._populate_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Field: Kode
        layout.addWidget(QLabel("Kode Kelas:"))
        self.input_kode = QLineEdit()
        self.input_kode.setPlaceholderText("Contoh: 10A, 7-1, dll.")
        layout.addWidget(self.input_kode)
        
        # Field: Nama
        layout.addWidget(QLabel("Nama Kelas:"))
        self.input_nama = QLineEdit()
        self.input_nama.setPlaceholderText("Contoh: Kelas 10A IPA")
        layout.addWidget(self.input_nama)
        
        # Field: Tingkat
        layout.addWidget(QLabel("Tingkat/Kelas:"))
        self.input_tingkat = QComboBox()
        self.input_tingkat.addItems(["7", "8", "9", "10", "11", "12"])
        layout.addWidget(self.input_tingkat)
        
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
        if self.is_edit and self.kelas:
            self.input_kode.setText(self.kelas.kode)
            self.input_nama.setText(self.kelas.nama)
            index = self.input_tingkat.findText(self.kelas.tingkat)
            if index >= 0:
                self.input_tingkat.setCurrentIndex(index)

    def validate_and_accept(self):
        kode = self.input_kode.text().strip()
        nama = self.input_nama.text().strip()
        
        if not kode:
            QMessageBox.warning(self, "Peringatan", "Kode Kelas tidak boleh kosong.")
            self.input_kode.setFocus()
            return
            
        if not nama:
            QMessageBox.warning(self, "Peringatan", "Nama Kelas tidak boleh kosong.")
            self.input_nama.setFocus()
            return
            
        self.accept()

    def get_data(self) -> dict:
        return {
            "kode": self.input_kode.text().strip(),
            "nama": self.input_nama.text().strip(),
            "tingkat": self.input_tingkat.currentText()
        }
