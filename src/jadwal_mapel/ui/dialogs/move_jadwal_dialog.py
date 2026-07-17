"""
Dialog untuk memindahkan jadwal dari satu sub-slot ke sub-slot lain.
"""
from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QPushButton, QMessageBox
from PySide6.QtCore import Qt

from jadwal_mapel.database.models import JadwalItem
from jadwal_mapel.services.waktu_service import WaktuService

class MoveJadwalDialog(QDialog):
    def __init__(self, parent=None, item: JadwalItem = None):
        super().__init__(parent)
        self.item = item
        self.selected_sub_slot_id = None
        
        self.setWindowTitle("Pindahkan Jadwal")
        self.setMinimumWidth(350)
        
        self.sub_slots = WaktuService.get_all_sub_slots()
        
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Info jadwal saat ini
        guru = self.item.penugasan.guru.nama
        mapel = self.item.penugasan.mapel.nama
        kelas = self.item.penugasan.kelas.nama
        
        info = QLabel(f"<b>{mapel}</b><br>{guru}<br>Kelas: {kelas}")
        layout.addWidget(info)
        
        layout.addSpacing(10)
        layout.addWidget(QLabel("Pilih Waktu Baru:"))
        
        self.combo_waktu = QComboBox()
        
        # Build combo box options
        current_idx = 0
        for i, slot in enumerate(self.sub_slots):
            hari_nama = slot.blok_waktu.hari.nama
            teks = f"{hari_nama}, {slot.waktu_mulai}-{slot.waktu_selesai}"
            self.combo_waktu.addItem(teks, slot.id)
            if slot.id == self.item.sub_slot_id:
                current_idx = i
                
        self.combo_waktu.setCurrentIndex(current_idx)
        layout.addWidget(self.combo_waktu)
        
        # Buttons
        layout.addSpacing(15)
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        btn_cancel = QPushButton("Batal")
        btn_cancel.clicked.connect(self.reject)
        
        btn_save = QPushButton("Pindahkan")
        btn_save.setObjectName("primaryButton")
        btn_save.clicked.connect(self._on_save)
        
        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_save)
        
        layout.addLayout(btn_layout)

    def _on_save(self):
        idx = self.combo_waktu.currentIndex()
        if idx < 0:
            return
            
        new_id = self.combo_waktu.itemData(idx)
        if new_id == self.item.sub_slot_id:
            QMessageBox.information(self, "Info", "Jadwal tidak dipindahkan (waktu sama).")
            self.reject()
            return
            
        self.selected_sub_slot_id = new_id
        self.accept()
