"""
TableModel untuk tabel Guru.
Menghubungkan data dari GuruService ke QTableView.
"""
from PySide6.QtCore import Qt, QAbstractTableModel, QModelIndex
from jadwal_mapel.services.guru_service import GuruService

class GuruTableModel(QAbstractTableModel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.header = ["No", "Kode Guru", "Nama Guru", "Maks Jam/Minggu"]
        self.data_list = []
        self.refresh()

    def refresh(self):
        """Memuat ulang data dari database."""
        self.beginResetModel()
        self.data_list = GuruService.get_all()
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
            guru = self.data_list[row]
            
            if col == 0:
                return str(row + 1)
            elif col == 1:
                return guru.kode
            elif col == 2:
                return guru.nama
            elif col == 3:
                return str(guru.max_jam_per_minggu)
        
        elif role == Qt.ItemDataRole.TextAlignmentRole:
            col = index.column()
            if col in (0, 3):
                return int(Qt.AlignmentFlag.AlignCenter)
            return int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            
        return None

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole and orientation == Qt.Orientation.Horizontal:
            return self.header[section]
        return None

    def get_guru_at(self, row: int):
        """Dapatkan object Guru pada baris tertentu."""
        if 0 <= row < len(self.data_list):
            return self.data_list[row]
        return None
