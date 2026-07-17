"""
Halaman Struktur Waktu (Blok Waktu & Sub-slot).
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, 
    QPushButton, QTableView, QHeaderView, QMessageBox, QDialog
)
from PySide6.QtCore import Qt, QAbstractTableModel, QModelIndex
from jadwal_mapel.ui.dialogs.blok_waktu_dialog import BlokWaktuDialog
from jadwal_mapel.services.waktu_service import WaktuService

class BlokWaktuTableModel(QAbstractTableModel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.header = ["Urutan", "Tipe", "Label", "Durasi (mnt)", "Sub-Slot", "Waktu"]
        self.data_list = []

    def set_data(self, data):
        self.beginResetModel()
        self.data_list = data
        self.endResetModel()

    def rowCount(self, parent=QModelIndex()):
        return len(self.data_list)

    def columnCount(self, parent=QModelIndex()):
        return len(self.header)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        
        if role == Qt.ItemDataRole.DisplayRole:
            row = index.row()
            col = index.column()
            blok = self.data_list[row]
            
            if col == 0:
                return str(blok.urutan)
            elif col == 1:
                return blok.tipe
            elif col == 2:
                return blok.label or "-"
            elif col == 3:
                return str(blok.durasi_total_menit)
            elif col == 4:
                return str(blok.jumlah_sub_slot) if blok.tipe == "PERTEMUAN" else "-"
            elif col == 5:
                if blok.sub_slot_list:
                    awal = blok.sub_slot_list[0].waktu_mulai
                    akhir = blok.sub_slot_list[-1].waktu_selesai
                    return f"{awal} - {akhir}"
                return "-"
                
        elif role == Qt.ItemDataRole.TextAlignmentRole:
            col = index.column()
            if col in (0, 3, 4):
                return int(Qt.AlignmentFlag.AlignCenter)
            return int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            
        return None

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole and orientation == Qt.Orientation.Horizontal:
            return self.header[section]
        return None

    def get_blok_at(self, row: int):
        if 0 <= row < len(self.data_list):
            return self.data_list[row]
        return None

class WaktuPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("waktuPage")
        self.hari_list = []
        self.current_hari_id = None
        self._setup_ui()
        self._load_hari()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 16)
        layout.setSpacing(12)

        # Header
        title = QLabel("Konfigurasi Struktur Waktu Harian")
        title.setObjectName("titleLabel")
        layout.addWidget(title)

        # Toolbar
        toolbar = QHBoxLayout()
        toolbar.addWidget(QLabel("Pilih Hari:"))
        
        self.combo_hari = QComboBox()
        self.combo_hari.currentIndexChanged.connect(self._on_hari_changed)
        toolbar.addWidget(self.combo_hari)
        
        toolbar.addStretch()
        
        self.btn_tambah = QPushButton("＋ Tambah Blok")
        self.btn_tambah.setObjectName("primaryButton")
        self.btn_tambah.clicked.connect(self._on_add)
        
        self.btn_edit = QPushButton("✏️ Edit")
        self.btn_edit.clicked.connect(self._on_edit)
        
        self.btn_hapus = QPushButton("🗑️ Hapus")
        self.btn_hapus.setObjectName("dangerButton")
        self.btn_hapus.clicked.connect(self._on_delete)
        
        toolbar.addWidget(self.btn_tambah)
        toolbar.addWidget(self.btn_edit)
        toolbar.addWidget(self.btn_hapus)
        
        layout.addLayout(toolbar)

        # Tabel Blok Waktu
        self.table_view = QTableView()
        self.table_view.setObjectName("dataTable")
        self.table_model = BlokWaktuTableModel()
        self.table_view.setModel(self.table_model)
        
        self.table_view.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        self.table_view.setSelectionMode(QTableView.SelectionMode.SingleSelection)
        self.table_view.verticalHeader().setVisible(False)
        self.table_view.horizontalHeader().setStretchLastSection(True)
        
        layout.addWidget(self.table_view)

    def _load_hari(self):
        self.hari_list = WaktuService.get_all_hari()
        self.combo_hari.clear()
        for hari in self.hari_list:
            self.combo_hari.addItem(hari.nama, hari.id)
            
        if self.hari_list:
            self.combo_hari.setCurrentIndex(0)
            self._load_blok_waktu()

    def _on_hari_changed(self, index):
        if index >= 0:
            self.current_hari_id = self.combo_hari.itemData(index)
            self._load_blok_waktu()

    def _load_blok_waktu(self):
        if self.current_hari_id:
            blok_list = WaktuService.get_blok_waktu_by_hari(self.current_hari_id)
            self.table_model.set_data(blok_list)

    def _get_selected_row(self) -> int:
        indexes = self.table_view.selectionModel().selectedRows()
        if indexes:
            return indexes[0].row()
        return -1

    def _on_add(self):
        if not self.current_hari_id:
            return
            
        dialog = BlokWaktuDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            try:
                # Tentukan urutan terakhir
                blok_list = WaktuService.get_blok_waktu_by_hari(self.current_hari_id)
                urutan = len(blok_list) + 1
                
                WaktuService.create_blok_waktu(
                    hari_id=self.current_hari_id,
                    urutan=urutan,
                    tipe=data["tipe"],
                    durasi_total_menit=data["durasi_total_menit"],
                    jumlah_sub_slot=data["jumlah_sub_slot"],
                    label=data["label"],
                    waktu_mulai=data["waktu_mulai"]
                )
                self._load_blok_waktu()
            except ValueError as e:
                QMessageBox.warning(self, "Gagal Menambah Blok Waktu", str(e))

    def _on_edit(self):
        row = self._get_selected_row()
        if row < 0:
            return
            
        blok = self.table_model.get_blok_at(row)
        if not blok:
            return
            
        dialog = BlokWaktuDialog(self, blok=blok)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            try:
                WaktuService.update_blok_waktu(
                    id=blok.id,
                    tipe=data["tipe"],
                    durasi_total_menit=data["durasi_total_menit"],
                    jumlah_sub_slot=data["jumlah_sub_slot"],
                    label=data["label"],
                    waktu_mulai=data["waktu_mulai"]
                )
                self._load_blok_waktu()
            except ValueError as e:
                QMessageBox.warning(self, "Gagal Mengedit Blok Waktu", str(e))

    def _on_delete(self):
        row = self._get_selected_row()
        if row < 0:
            return
            
        blok = self.table_model.get_blok_at(row)
        if not blok:
            return
            
        reply = QMessageBox.question(
            self, 'Konfirmasi Hapus',
            f'Apakah Anda yakin ingin menghapus blok waktu ini?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                if WaktuService.delete_blok_waktu(blok.id):
                    self._load_blok_waktu()
            except ValueError as e:
                QMessageBox.warning(self, "Gagal Menghapus Blok Waktu", str(e))
