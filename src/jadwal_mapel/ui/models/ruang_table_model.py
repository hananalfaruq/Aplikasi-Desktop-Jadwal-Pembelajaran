"""
TableModel untuk tabel Ruang.
"""
from PySide6.QtCore import Qt, QAbstractTableModel, QModelIndex
from jadwal_mapel.services.ruang_service import RuangService

class RuangTableModel(QAbstractTableModel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.header = ["No", "Kode Ruang", "Nama Ruang", "Kapasitas", "Status"]
        self.data_list = []
        self.refresh()

    def refresh(self):
        self.beginResetModel()
        self.data_list = RuangService.get_all()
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
            ruang = self.data_list[row]
            
            if col == 0:
                return str(row + 1)
            elif col == 1:
                return ruang.kode
            elif col == 2:
                return ruang.nama
            elif col == 3:
                return str(ruang.kapasitas)
            elif col == 4:
                return "Aktif" if ruang.aktif else "Tidak Aktif"
        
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

    def get_ruang_at(self, row: int):
        if 0 <= row < len(self.data_list):
            return self.data_list[row]
        return None
