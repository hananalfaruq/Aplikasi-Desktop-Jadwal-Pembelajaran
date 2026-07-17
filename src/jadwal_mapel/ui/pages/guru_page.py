"""
Halaman Data Guru.
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QMessageBox, QDialog
from jadwal_mapel.ui.widgets.data_table import DataTableWidget
from jadwal_mapel.ui.models.guru_table_model import GuruTableModel
from jadwal_mapel.ui.dialogs.guru_dialog import GuruDialog
from jadwal_mapel.services.guru_service import GuruService

class GuruPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("guruPage")
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Tabel Data
        self.data_table = DataTableWidget("Manajemen Data Guru")
        self.table_model = GuruTableModel()
        self.data_table.set_model(self.table_model)
        
        # Connect signals
        self.data_table.add_clicked.connect(self._on_add)
        self.data_table.edit_clicked.connect(self._on_edit)
        self.data_table.delete_clicked.connect(self._on_delete)
        
        layout.addWidget(self.data_table)
        
        # Initial status update
        self.data_table.update_status(self.table_model.rowCount())

    def _on_add(self):
        dialog = GuruDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            try:
                GuruService.create(
                    kode=data["kode"],
                    nama=data["nama"],
                    max_jam_per_minggu=data["max_jam_per_minggu"]
                )
                self.data_table.refresh()
            except ValueError as e:
                QMessageBox.warning(self, "Gagal Menambah Guru", str(e))

    def _on_edit(self, row: int):
        guru = self.table_model.get_guru_at(row)
        if not guru:
            return
            
        dialog = GuruDialog(self, guru=guru)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            try:
                GuruService.update(
                    id=guru.id,
                    kode=data["kode"],
                    nama=data["nama"],
                    max_jam_per_minggu=data["max_jam_per_minggu"]
                )
                self.data_table.refresh()
            except ValueError as e:
                QMessageBox.warning(self, "Gagal Mengedit Guru", str(e))

    def _on_delete(self, row: int):
        guru = self.table_model.get_guru_at(row)
        if not guru:
            return
            
        reply = QMessageBox.question(
            self, 'Konfirmasi Hapus',
            f'Apakah Anda yakin ingin menghapus guru {guru.nama} ({guru.kode})?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                if GuruService.delete(guru.id):
                    self.data_table.refresh()
            except ValueError as e:
                QMessageBox.warning(self, "Gagal Menghapus Guru", str(e))
