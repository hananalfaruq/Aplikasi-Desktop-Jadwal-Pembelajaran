"""
Halaman Data Ruang.
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QMessageBox, QDialog
from jadwal_mapel.ui.widgets.data_table import DataTableWidget
from jadwal_mapel.ui.models.ruang_table_model import RuangTableModel
from jadwal_mapel.ui.dialogs.ruang_dialog import RuangDialog
from jadwal_mapel.services.ruang_service import RuangService

class RuangPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("ruangPage")
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Tabel Data
        self.data_table = DataTableWidget("Manajemen Data Ruang")
        self.table_model = RuangTableModel()
        self.data_table.set_model(self.table_model)
        
        # Connect signals
        self.data_table.add_clicked.connect(self._on_add)
        self.data_table.edit_clicked.connect(self._on_edit)
        self.data_table.delete_clicked.connect(self._on_delete)
        
        layout.addWidget(self.data_table)
        
        # Initial status update
        self.data_table.update_status(self.table_model.rowCount())

    def _on_add(self):
        dialog = RuangDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            try:
                RuangService.create(
                    kode=data["kode"],
                    nama=data["nama"],
                    kapasitas=data["kapasitas"],
                    aktif=data["aktif"]
                )
                self.data_table.refresh()
            except ValueError as e:
                QMessageBox.warning(self, "Gagal Menambah Ruang", str(e))

    def _on_edit(self, row: int):
        ruang = self.table_model.get_ruang_at(row)
        if not ruang:
            return
            
        dialog = RuangDialog(self, ruang=ruang)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            try:
                RuangService.update(
                    id=ruang.id,
                    kode=data["kode"],
                    nama=data["nama"],
                    kapasitas=data["kapasitas"],
                    aktif=data["aktif"]
                )
                self.data_table.refresh()
            except ValueError as e:
                QMessageBox.warning(self, "Gagal Mengedit Ruang", str(e))

    def _on_delete(self, row: int):
        ruang = self.table_model.get_ruang_at(row)
        if not ruang:
            return
            
        reply = QMessageBox.question(
            self, 'Konfirmasi Hapus',
            f'Apakah Anda yakin ingin menghapus ruang {ruang.nama} ({ruang.kode})?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                if RuangService.delete(ruang.id):
                    self.data_table.refresh()
            except ValueError as e:
                QMessageBox.warning(self, "Gagal Menghapus Ruang", str(e))
