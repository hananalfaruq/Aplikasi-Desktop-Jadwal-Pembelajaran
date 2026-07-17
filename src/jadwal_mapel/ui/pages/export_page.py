"""
Halaman Ekspor & Cetak Jadwal.
"""
import os
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QMessageBox, QFileDialog, QDialog
)
from PySide6.QtCore import Qt

from jadwal_mapel.ui.dialogs.pilih_versi_dialog import PilihVersiDialog
from jadwal_mapel.services.export_service import ExportService

class ExportPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("exportPage")
        self.current_versi_id = None
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)

        # Header
        title = QLabel("Ekspor & Cetak Jadwal")
        title.setObjectName("titleLabel")
        layout.addWidget(title)
        
        desc = QLabel("Cetak jadwal pelajaran yang telah selesai dibuat ke dalam format PDF (untuk dicetak dan ditempel di mading) atau Excel (untuk diarsipkan).")
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #a6adc8; font-size: 11pt;")
        layout.addWidget(desc)
        
        layout.addSpacing(20)
        
        # Versi Selection
        versi_layout = QHBoxLayout()
        self.lbl_versi = QLabel("Versi Jadwal: Belum dipilih")
        self.lbl_versi.setStyleSheet("font-size: 12pt; font-weight: bold;")
        versi_layout.addWidget(self.lbl_versi)
        
        versi_layout.addStretch()
        
        btn_pilih = QPushButton("Pilih Versi")
        btn_pilih.clicked.connect(self._on_pilih_versi)
        versi_layout.addWidget(btn_pilih)
        
        layout.addLayout(versi_layout)
        layout.addSpacing(30)
        
        # Action Buttons
        btn_layout = QHBoxLayout()
        
        self.btn_pdf = QPushButton("📄 Ekspor ke PDF")
        self.btn_pdf.setObjectName("primaryButton")
        self.btn_pdf.setMinimumHeight(60)
        self.btn_pdf.setStyleSheet("font-size: 14pt; font-weight: bold;")
        self.btn_pdf.setEnabled(False)
        self.btn_pdf.clicked.connect(self._on_export_pdf)
        
        self.btn_excel = QPushButton("📊 Ekspor ke Excel")
        self.btn_excel.setMinimumHeight(60)
        self.btn_excel.setStyleSheet("font-size: 14pt; font-weight: bold; background-color: #a6e3a1; color: #11111b;")
        self.btn_excel.setEnabled(False)
        self.btn_excel.clicked.connect(self._on_export_excel)
        
        btn_layout.addWidget(self.btn_pdf)
        btn_layout.addWidget(self.btn_excel)
        
        layout.addLayout(btn_layout)
        layout.addStretch()

    def _on_pilih_versi(self):
        dialog = PilihVersiDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted and dialog.selected_versi_id:
            self.current_versi_id = dialog.selected_versi_id
            self.lbl_versi.setText(f"Versi Jadwal: ID {self.current_versi_id}")
            self.btn_pdf.setEnabled(True)
            self.btn_excel.setEnabled(True)

    def _on_export_pdf(self):
        if not self.current_versi_id:
            return
            
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Simpan sebagai PDF", 
            os.path.join(os.path.expanduser("~"), "Jadwal_Pelajaran.pdf"), 
            "PDF Files (*.pdf)"
        )
        
        if filepath:
            try:
                ExportService.export_to_pdf(self.current_versi_id, filepath)
                QMessageBox.information(self, "Berhasil", f"Jadwal berhasil diekspor ke:\n{filepath}")
            except Exception as e:
                QMessageBox.critical(self, "Gagal", str(e))

    def _on_export_excel(self):
        if not self.current_versi_id:
            return
            
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Simpan sebagai Excel", 
            os.path.join(os.path.expanduser("~"), "Jadwal_Pelajaran.xlsx"), 
            "Excel Files (*.xlsx)"
        )
        
        if filepath:
            try:
                ExportService.export_to_excel(self.current_versi_id, filepath)
                QMessageBox.information(self, "Berhasil", f"Jadwal berhasil diekspor ke:\n{filepath}")
            except Exception as e:
                QMessageBox.critical(self, "Gagal", str(e))
