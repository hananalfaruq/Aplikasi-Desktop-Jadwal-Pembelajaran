"""
TableModel untuk tabel Penugasan.
"""
from PySide6.QtCore import Qt, QAbstractTableModel, QModelIndex
from jadwal_mapel.services.penugasan_service import PenugasanService

class PenugasanTableModel(QAbstractTableModel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.header = ["No", "Kode Guru", "Nama Guru", "Mata Pelajaran", "Kelas", "Jam / Minggu"]
        self.data_list = []
        self.refresh()

    def refresh(self):
        self.beginResetModel()
        self.data_list = PenugasanService.get_all()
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
            penugasan = self.data_list[row]
            
            if col == 0:
                return str(row + 1)
            elif col == 1:
                return penugasan.guru.kode if penugasan.guru else "-"
            elif col == 2:
                return penugasan.guru.nama if penugasan.guru else "-"
            elif col == 3:
                return penugasan.mapel.nama if penugasan.mapel else "-"
            elif col == 4:
                return penugasan.kelas.nama if penugasan.kelas else "-"
            elif col == 5:
                return str(penugasan.jam_per_minggu)
        
        elif role == Qt.ItemDataRole.TextAlignmentRole:
            col = index.column()
            if col in (0, 1, 5):
                return int(Qt.AlignmentFlag.AlignCenter)
            return int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            
        return None

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole and orientation == Qt.Orientation.Horizontal:
            return self.header[section]
        return None

    def get_penugasan_at(self, row: int):
        if 0 <= row < len(self.data_list):
            return self.data_list[row]
        return None
