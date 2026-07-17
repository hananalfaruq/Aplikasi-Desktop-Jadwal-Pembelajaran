"""
Halaman Data Mata Pelajaran.
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QMessageBox, QDialog
from jadwal_mapel.ui.widgets.data_table import DataTableWidget
from jadwal_mapel.ui.models.mapel_table_model import MapelTableModel
from jadwal_mapel.ui.dialogs.mapel_dialog import MapelDialog
from jadwal_mapel.services.mapel_service import MapelService

class MapelPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("mapelPage")
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Tabel Data
        self.data_table = DataTableWidget("Manajemen Data Mata Pelajaran")
        self.table_model = MapelTableModel()
        self.data_table.set_model(self.table_model)
        
        # Connect signals
        self.data_table.add_clicked.connect(self._on_add)
        self.data_table.edit_clicked.connect(self._on_edit)
        self.data_table.delete_clicked.connect(self._on_delete)
        
        layout.addWidget(self.data_table)
        
        # Initial status update
        self.data_table.update_status(self.table_model.rowCount())

    def _on_add(self):
        dialog = MapelDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            try:
                MapelService.create(
                    kode=data["kode"],
                    nama=data["nama"],
                    durasi_per_sesi=data["durasi_per_sesi"],
                    jam_per_minggu_default=data["jam_per_minggu_default"]
                )
                self.data_table.refresh()
            except ValueError as e:
                QMessageBox.warning(self, "Gagal Menambah Mapel", str(e))

    def _on_edit(self, row: int):
        mapel = self.table_model.get_mapel_at(row)
        if not mapel:
            return
            
        dialog = MapelDialog(self, mapel=mapel)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            try:
                MapelService.update(
                    id=mapel.id,
                    kode=data["kode"],
                    nama=data["nama"],
                    durasi_per_sesi=data["durasi_per_sesi"],
                    jam_per_minggu_default=data["jam_per_minggu_default"]
                )
                self.data_table.refresh()
            except ValueError as e:
                QMessageBox.warning(self, "Gagal Mengedit Mapel", str(e))

    def _on_delete(self, row: int):
        mapel = self.table_model.get_mapel_at(row)
        if not mapel:
            return
            
        reply = QMessageBox.question(
            self, 'Konfirmasi Hapus',
            f'Apakah Anda yakin ingin menghapus mapel {mapel.nama} ({mapel.kode})?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                if MapelService.delete(mapel.id):
                    self.data_table.refresh()
            except ValueError as e:
                QMessageBox.warning(self, "Gagal Menghapus Mapel", str(e))
