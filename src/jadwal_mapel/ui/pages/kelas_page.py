"""
Halaman Data Kelas.
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QMessageBox, QDialog
from jadwal_mapel.ui.widgets.data_table import DataTableWidget
from jadwal_mapel.ui.models.kelas_table_model import KelasTableModel
from jadwal_mapel.ui.dialogs.kelas_dialog import KelasDialog
from jadwal_mapel.services.kelas_service import KelasService

class KelasPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("kelasPage")
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Tabel Data
        self.data_table = DataTableWidget("Manajemen Data Kelas")
        self.table_model = KelasTableModel()
        self.data_table.set_model(self.table_model)
        
        # Connect signals
        self.data_table.add_clicked.connect(self._on_add)
        self.data_table.edit_clicked.connect(self._on_edit)
        self.data_table.delete_clicked.connect(self._on_delete)
        
        layout.addWidget(self.data_table)
        
        # Initial status update
        self.data_table.update_status(self.table_model.rowCount())

    def _on_add(self):
        dialog = KelasDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            try:
                KelasService.create(
                    kode=data["kode"],
                    nama=data["nama"],
                    tingkat=data["tingkat"]
                )
                self.data_table.refresh()
            except ValueError as e:
                QMessageBox.warning(self, "Gagal Menambah Kelas", str(e))

    def _on_edit(self, row: int):
        kelas = self.table_model.get_kelas_at(row)
        if not kelas:
            return
            
        dialog = KelasDialog(self, kelas=kelas)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            try:
                KelasService.update(
                    id=kelas.id,
                    kode=data["kode"],
                    nama=data["nama"],
                    tingkat=data["tingkat"]
                )
                self.data_table.refresh()
            except ValueError as e:
                QMessageBox.warning(self, "Gagal Mengedit Kelas", str(e))

    def _on_delete(self, row: int):
        kelas = self.table_model.get_kelas_at(row)
        if not kelas:
            return
            
        reply = QMessageBox.question(
            self, 'Konfirmasi Hapus',
            f'Apakah Anda yakin ingin menghapus kelas {kelas.nama} ({kelas.kode})?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                if KelasService.delete(kelas.id):
                    self.data_table.refresh()
            except ValueError as e:
                QMessageBox.warning(self, "Gagal Menghapus Kelas", str(e))
