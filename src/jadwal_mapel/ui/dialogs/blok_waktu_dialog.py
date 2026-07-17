"""
Dialog form untuk menambah atau mengedit Blok Waktu (Struktur Waktu Harian).
"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QComboBox, QSpinBox, QTimeEdit, QPushButton, QMessageBox
)
from PySide6.QtCore import Qt, QTime
from jadwal_mapel.database.models import BlokWaktu

class BlokWaktuDialog(QDialog):
    def __init__(self, parent=None, blok: BlokWaktu = None):
        super().__init__(parent)
        self.blok = blok
        self.is_edit = blok is not None
        
        self.setWindowTitle("Edit Blok Waktu" if self.is_edit else "Tambah Blok Waktu")
        self.setMinimumWidth(350)
        
        self._setup_ui()
        self._populate_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Field: Tipe
        layout.addWidget(QLabel("Tipe Blok:"))
        self.input_tipe = QComboBox()
        self.input_tipe.addItems(["PERTEMUAN", "ISTIRAHAT", "ISHOMA"])
        self.input_tipe.currentTextChanged.connect(self._on_tipe_changed)
        layout.addWidget(self.input_tipe)
        
        # Field: Label
        layout.addWidget(QLabel("Label (Opsional):"))
        self.input_label = QLineEdit()
        self.input_label.setPlaceholderText("Contoh: Pertemuan 1, Istirahat 1")
        layout.addWidget(self.input_label)
        
        # Field: Durasi Total
        layout.addWidget(QLabel("Durasi Total (menit):"))
        self.input_durasi = QSpinBox()
        self.input_durasi.setRange(5, 300)
        self.input_durasi.setSingleStep(5)
        self.input_durasi.setValue(80)
        layout.addWidget(self.input_durasi)
        
        # Field: Jumlah Sub Slot
        self.label_sub_slot = QLabel("Jumlah Jam Pelajaran (Sub-slot):")
        layout.addWidget(self.label_sub_slot)
        self.input_sub_slot = QSpinBox()
        self.input_sub_slot.setRange(1, 10)
        self.input_sub_slot.setValue(2)
        layout.addWidget(self.input_sub_slot)
        
        # Field: Waktu Mulai
        layout.addWidget(QLabel("Waktu Mulai:"))
        self.input_waktu = QTimeEdit()
        self.input_waktu.setDisplayFormat("HH:mm")
        self.input_waktu.setTime(QTime(7, 30))
        layout.addWidget(self.input_waktu)
        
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

    def _on_tipe_changed(self, tipe: str):
        # Jika bukan PERTEMUAN, sub_slot tidak relevan
        is_pertemuan = (tipe == "PERTEMUAN")
        self.input_sub_slot.setEnabled(is_pertemuan)
        if not is_pertemuan:
            self.input_sub_slot.setValue(0)
        else:
            if self.input_sub_slot.value() == 0:
                self.input_sub_slot.setValue(2)

    def _populate_data(self):
        if self.is_edit and self.blok:
            self.input_tipe.setCurrentText(self.blok.tipe)
            self.input_label.setText(self.blok.label or "")
            self.input_durasi.setValue(self.blok.durasi_total_menit)
            
            if self.blok.tipe == "PERTEMUAN":
                self.input_sub_slot.setValue(self.blok.jumlah_sub_slot)
                
            # Coba ambil waktu mulai dari sub_slot pertama jika ada
            if self.blok.sub_slot_list and len(self.blok.sub_slot_list) > 0:
                waktu_str = self.blok.sub_slot_list[0].waktu_mulai
                jam, menit = map(int, waktu_str.split(":"))
                self.input_waktu.setTime(QTime(jam, menit))

    def validate_and_accept(self):
        self.accept()

    def get_data(self) -> dict:
        return {
            "tipe": self.input_tipe.currentText(),
            "label": self.input_label.text().strip(),
            "durasi_total_menit": self.input_durasi.value(),
            "jumlah_sub_slot": self.input_sub_slot.value() if self.input_tipe.currentText() == "PERTEMUAN" else 0,
            "waktu_mulai": self.input_waktu.time().toString("HH:mm")
        }
