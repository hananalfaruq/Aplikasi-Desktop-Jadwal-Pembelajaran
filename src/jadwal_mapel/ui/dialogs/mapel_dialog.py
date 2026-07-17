"""
Dialog form untuk menambah atau mengedit data Mata Pelajaran.
"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QSpinBox, QPushButton, QMessageBox
)
from PySide6.QtCore import Qt
from jadwal_mapel.database.models import MataPelajaran

class MapelDialog(QDialog):
    def __init__(self, parent=None, mapel: MataPelajaran = None):
        super().__init__(parent)
        self.mapel = mapel
        self.is_edit = mapel is not None
        
        self.setWindowTitle("Edit Mata Pelajaran" if self.is_edit else "Tambah Mata Pelajaran")
        self.setMinimumWidth(350)
        
        self._setup_ui()
        self._populate_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Field: Kode
        layout.addWidget(QLabel("Kode Mapel:"))
        self.input_kode = QLineEdit()
        self.input_kode.setPlaceholderText("Contoh: MAT, IND, dll.")
        layout.addWidget(self.input_kode)
        
        # Field: Nama
        layout.addWidget(QLabel("Nama Mapel:"))
        self.input_nama = QLineEdit()
        self.input_nama.setPlaceholderText("Contoh: Matematika")
        layout.addWidget(self.input_nama)
        
        # Field: Durasi per Sesi
        layout.addWidget(QLabel("Durasi per Sesi (menit):"))
        self.input_durasi = QSpinBox()
        self.input_durasi.setRange(40, 120)
        self.input_durasi.setSingleStep(40)
        self.input_durasi.setValue(40)
        layout.addWidget(self.input_durasi)
        
        # Field: Jam per Minggu Default
        layout.addWidget(QLabel("Jam per Minggu (Default):"))
        self.input_jam = QSpinBox()
        self.input_jam.setRange(1, 10)
        self.input_jam.setValue(2)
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
        if self.is_edit and self.mapel:
            self.input_kode.setText(self.mapel.kode)
            self.input_nama.setText(self.mapel.nama)
            self.input_durasi.setValue(self.mapel.durasi_per_sesi)
            self.input_jam.setValue(self.mapel.jam_per_minggu_default)

    def validate_and_accept(self):
        kode = self.input_kode.text().strip()
        nama = self.input_nama.text().strip()
        
        if not kode:
            QMessageBox.warning(self, "Peringatan", "Kode Mapel tidak boleh kosong.")
            self.input_kode.setFocus()
            return
            
        if not nama:
            QMessageBox.warning(self, "Peringatan", "Nama Mapel tidak boleh kosong.")
            self.input_nama.setFocus()
            return
            
        self.accept()

    def get_data(self) -> dict:
        return {
            "kode": self.input_kode.text().strip(),
            "nama": self.input_nama.text().strip(),
            "durasi_per_sesi": self.input_durasi.value(),
            "jam_per_minggu_default": self.input_jam.value()
        }
