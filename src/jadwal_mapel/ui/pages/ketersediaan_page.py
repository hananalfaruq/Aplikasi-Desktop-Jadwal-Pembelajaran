"""
Halaman Manajemen Ketersediaan Guru.
Mengatur jam di mana guru tidak bisa mengajar.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, 
    QPushButton, QMessageBox, QScrollArea, QGridLayout, QCheckBox,
    QFrame
)
from PySide6.QtCore import Qt

from jadwal_mapel.services.guru_service import GuruService
from jadwal_mapel.services.ketersediaan_service import KetersediaanService

class KetersediaanPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("ketersediaanPage")
        self.list_guru = []
        self.struktur_hari = []
        self.checkboxes = {}  # {sub_slot_id: QCheckBox}
        
        self._setup_ui()
        self._load_initial_data()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 20, 24, 16)
        main_layout.setSpacing(15)

        # Header
        title = QLabel("Ketersediaan Mengajar Guru")
        title.setObjectName("titleLabel")
        main_layout.addWidget(title)
        
        subtitle = QLabel("Hapus centang pada jam di mana guru TIDAK TERSEDIA (tidak bisa mengajar).")
        subtitle.setStyleSheet("color: #a6adc8; font-size: 10pt;")
        main_layout.addWidget(subtitle)

        # Toolbar
        toolbar = QHBoxLayout()
        toolbar.addWidget(QLabel("Pilih Guru:"))
        
        self.combo_guru = QComboBox()
        self.combo_guru.setMinimumWidth(250)
        self.combo_guru.currentIndexChanged.connect(self._on_guru_changed)
        toolbar.addWidget(self.combo_guru)
        
        toolbar.addStretch()
        
        self.btn_save = QPushButton("Simpan Perubahan")
        self.btn_save.setObjectName("primaryButton")
        self.btn_save.clicked.connect(self._on_save)
        toolbar.addWidget(self.btn_save)
        
        main_layout.addLayout(toolbar)

        # Grid Ketersediaan dalam ScrollArea
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        self.grid_container = QWidget()
        self.grid_layout = QGridLayout(self.grid_container)
        self.grid_layout.setSpacing(10)
        scroll_area.setWidget(self.grid_container)
        
        main_layout.addWidget(scroll_area)

    def _load_initial_data(self):
        self.list_guru = GuruService.get_all()
        for guru in self.list_guru:
            self.combo_guru.addItem(f"{guru.kode} - {guru.nama}", guru.id)
            
        self.struktur_hari = KetersediaanService.get_struktur_waktu()
        self._build_grid()
        
        if self.list_guru:
            self._load_guru_ketersediaan(self.list_guru[0].id)

    def _build_grid(self):
        # Clear existing
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        self.checkboxes.clear()
        
        if not self.struktur_hari:
            self.grid_layout.addWidget(QLabel("Struktur waktu belum dikonfigurasi."))
            return
            
        # Build headers (Hari)
        for col, hari in enumerate(self.struktur_hari):
            lbl_hari = QLabel(hari.nama)
            lbl_hari.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_hari.setStyleSheet("font-weight: bold; padding: 10px; background-color: #45475a; border-radius: 5px;")
            self.grid_layout.addWidget(lbl_hari, 0, col)
            
            # Build slots for this day
            row = 1
            for blok in hari.blok_waktu_list:
                if blok.tipe == "PERTEMUAN" and blok.sub_slot_list:
                    for sub_slot in blok.sub_slot_list:
                        # Buat checkbox
                        waktu_str = f"{sub_slot.waktu_mulai} - {sub_slot.waktu_selesai}"
                        cb = QCheckBox(waktu_str)
                        cb.setChecked(True) # Default tersedia
                        self.checkboxes[sub_slot.id] = cb
                        
                        frame = QFrame()
                        frame.setStyleSheet("background-color: #313244; border-radius: 5px; padding: 5px;")
                        fl = QVBoxLayout(frame)
                        fl.setContentsMargins(5, 5, 5, 5)
                        fl.addWidget(cb)
                        
                        self.grid_layout.addWidget(frame, row, col)
                        row += 1
                else:
                    # Istirahat
                    lbl = QLabel(blok.label or blok.tipe)
                    lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    lbl.setStyleSheet("color: #a6adc8; font-size: 9pt; padding: 5px;")
                    self.grid_layout.addWidget(lbl, row, col)
                    row += 1

        self.grid_layout.setRowStretch(self.grid_layout.rowCount(), 1)

    def _on_guru_changed(self, index: int):
        if index >= 0:
            guru_id = self.combo_guru.itemData(index)
            self._load_guru_ketersediaan(guru_id)

    def _load_guru_ketersediaan(self, guru_id: int):
        # Ambil record dari db (hanya mengembalikan yang diset False)
        ketersediaan = KetersediaanService.get_by_guru(guru_id)
        
        # Reset semua ke True (Tersedia), lalu update yang False
        for sub_slot_id, cb in self.checkboxes.items():
            is_tersedia = ketersediaan.get(sub_slot_id, True)
            cb.setChecked(is_tersedia)

    def _on_save(self):
        if self.combo_guru.currentIndex() < 0:
            return
            
        guru_id = self.combo_guru.currentData()
        tidak_tersedia_ids = []
        
        for sub_slot_id, cb in self.checkboxes.items():
            if not cb.isChecked():
                tidak_tersedia_ids.append(sub_slot_id)
                
        try:
            KetersediaanService.save_ketersediaan(guru_id, tidak_tersedia_ids)
            QMessageBox.information(self, "Berhasil", "Data ketersediaan guru berhasil disimpan.")
        except Exception as e:
            QMessageBox.warning(self, "Gagal", str(e))
