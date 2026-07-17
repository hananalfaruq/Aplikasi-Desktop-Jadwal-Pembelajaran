"""
Dialog form untuk menambah atau mengedit data Penugasan.
"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QComboBox, QSpinBox, QPushButton, QMessageBox
)
from PySide6.QtCore import Qt
from jadwal_mapel.database.models import Penugasan
from jadwal_mapel.services.guru_service import GuruService
from jadwal_mapel.services.mapel_service import MapelService
from jadwal_mapel.services.kelas_service import KelasService
from jadwal_mapel.services.penugasan_service import PenugasanService

class PenugasanDialog(QDialog):
    def __init__(self, parent=None, penugasan: Penugasan = None):
        super().__init__(parent)
        self.penugasan = penugasan
        self.is_edit = penugasan is not None
        
        # Load data referensi
        self.list_guru = GuruService.get_all()
        self.list_mapel = MapelService.get_all()
        self.list_kelas = KelasService.get_all()
        
        self.setWindowTitle("Edit Penugasan" if self.is_edit else "Tambah Penugasan")
        self.setMinimumWidth(400)
        
        self._setup_ui()
        self._populate_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Field: Guru
        layout.addWidget(QLabel("Guru:"))
        self.input_guru = QComboBox()
        for guru in self.list_guru:
            self.input_guru.addItem(f"{guru.kode} - {guru.nama}", guru.id)
        layout.addWidget(self.input_guru)
        
        # Detail Jam Guru
        self.label_jam_guru = QLabel("Total jam: 0 / 24 (Tersedia: 24)")
        self.label_jam_guru.setStyleSheet("color: #a6adc8; font-size: 11px;")
        layout.addWidget(self.label_jam_guru)
        self.input_guru.currentIndexChanged.connect(self._update_guru_info)
        
        layout.addSpacing(10)
        
        # Field: Mata Pelajaran
        layout.addWidget(QLabel("Mata Pelajaran:"))
        self.input_mapel = QComboBox()
        for mapel in self.list_mapel:
            self.input_mapel.addItem(mapel.nama, mapel.id)
        self.input_mapel.currentIndexChanged.connect(self._on_mapel_changed)
        layout.addWidget(self.input_mapel)
        
        # Field: Kelas
        layout.addWidget(QLabel("Kelas:"))
        self.input_kelas = QComboBox()
        for kelas in self.list_kelas:
            self.input_kelas.addItem(f"{kelas.tingkat} - {kelas.nama}", kelas.id)
        layout.addWidget(self.input_kelas)
        
        # Field: Jam per Minggu
        layout.addWidget(QLabel("Jam per Minggu (Jumlah Sub-slot):"))
        self.input_jam = QSpinBox()
        self.input_jam.setRange(1, 20)
        self.input_jam.setValue(2)
        layout.addWidget(self.input_jam)
        
        # Update awal info guru jika list tidak kosong
        if self.list_guru:
            self._update_guru_info(0)
            
        if self.list_mapel:
            self._on_mapel_changed(0)
            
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
        
        layout.addSpacing(15)
        layout.addLayout(btn_layout)

    def _update_guru_info(self, index: int):
        if index < 0:
            return
            
        guru_id = self.input_guru.itemData(index)
        guru = next((g for g in self.list_guru if g.id == guru_id), None)
        
        if guru:
            exclude_id = self.penugasan.id if self.is_edit else None
            total_terpakai = PenugasanService.get_total_jam_guru(guru.id, exclude_id)
            sisa = guru.max_jam_per_minggu - total_terpakai
            
            warna = "#f38ba8" if sisa < 0 else "#a6adc8"
            self.label_jam_guru.setStyleSheet(f"color: {warna}; font-size: 11px;")
            self.label_jam_guru.setText(
                f"Total jam: {total_terpakai} / {guru.max_jam_per_minggu} (Sisa: {sisa})"
            )

    def _on_mapel_changed(self, index: int):
        # Jika bukan edit, otomatis isi input jam dengan default dari mapel
        if index >= 0 and not self.is_edit:
            mapel_id = self.input_mapel.itemData(index)
            mapel = next((m for m in self.list_mapel if m.id == mapel_id), None)
            if mapel:
                self.input_jam.setValue(mapel.jam_per_minggu_default)

    def _populate_data(self):
        if self.is_edit and self.penugasan:
            # Set combo boxes
            idx_guru = self.input_guru.findData(self.penugasan.guru_id)
            if idx_guru >= 0:
                self.input_guru.setCurrentIndex(idx_guru)
                
            idx_mapel = self.input_mapel.findData(self.penugasan.mapel_id)
            if idx_mapel >= 0:
                self.input_mapel.setCurrentIndex(idx_mapel)
                
            idx_kelas = self.input_kelas.findData(self.penugasan.kelas_id)
            if idx_kelas >= 0:
                self.input_kelas.setCurrentIndex(idx_kelas)
                
            # Set jam
            self.input_jam.setValue(self.penugasan.jam_per_minggu)
            
            # Re-update guru info since it might have changed
            self._update_guru_info(idx_guru)

    def validate_and_accept(self):
        if not self.list_guru:
            QMessageBox.warning(self, "Peringatan", "Data Guru masih kosong. Silakan tambah data guru terlebih dahulu.")
            return
            
        if not self.list_mapel:
            QMessageBox.warning(self, "Peringatan", "Data Mata Pelajaran masih kosong.")
            return
            
        if not self.list_kelas:
            QMessageBox.warning(self, "Peringatan", "Data Kelas masih kosong.")
            return
            
        self.accept()

    def get_data(self) -> dict:
        return {
            "guru_id": self.input_guru.currentData(),
            "mapel_id": self.input_mapel.currentData(),
            "kelas_id": self.input_kelas.currentData(),
            "jam_per_minggu": self.input_jam.value()
        }
