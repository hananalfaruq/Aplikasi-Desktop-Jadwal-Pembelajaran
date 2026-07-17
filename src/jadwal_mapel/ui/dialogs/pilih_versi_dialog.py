"""
Dialog untuk memilih versi jadwal dari database.
"""
from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QListWidget, QPushButton, QLabel, QMessageBox
from PySide6.QtCore import Qt
from jadwal_mapel.services.editor_service import EditorService

class PilihVersiDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Pilih Versi Jadwal")
        self.setMinimumSize(400, 300)
        self.selected_versi_id = None
        
        self.list_versi = EditorService.get_all_versi()
        
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        layout.addWidget(QLabel("Silakan pilih versi jadwal yang ingin dibuka:"))
        
        self.list_widget = QListWidget()
        for v in self.list_versi:
            teks = f"{v.id} - {v.nama} ({v.created_at.strftime('%Y-%m-%d %H:%M')})"
            if v.is_final:
                teks += " [FINAL]"
            self.list_widget.addItem(teks)
        
        layout.addWidget(self.list_widget)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        btn_cancel = QPushButton("Batal")
        btn_cancel.clicked.connect(self.reject)
        
        btn_buka = QPushButton("Buka")
        btn_buka.setObjectName("primaryButton")
        btn_buka.clicked.connect(self._on_buka)
        
        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_buka)
        
        layout.addLayout(btn_layout)
        
        # Double click opens it directly
        self.list_widget.itemDoubleClicked.connect(self._on_buka)

    def _on_buka(self):
        idx = self.list_widget.currentRow()
        if idx < 0:
            QMessageBox.warning(self, "Peringatan", "Pilih salah satu versi terlebih dahulu.")
            return
            
        self.selected_versi_id = self.list_versi[idx].id
        self.accept()
