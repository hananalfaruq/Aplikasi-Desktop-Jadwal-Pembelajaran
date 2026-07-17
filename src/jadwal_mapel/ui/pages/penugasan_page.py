"""
Halaman Manajemen Penugasan Guru.
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QMessageBox, QDialog
from jadwal_mapel.ui.widgets.data_table import DataTableWidget
from jadwal_mapel.ui.models.penugasan_table_model import PenugasanTableModel
from jadwal_mapel.ui.dialogs.penugasan_dialog import PenugasanDialog
from jadwal_mapel.services.penugasan_service import PenugasanService

class PenugasanPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("penugasanPage")
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Tabel Data
        self.data_table = DataTableWidget("Manajemen Penugasan Guru")
        self.table_model = PenugasanTableModel()
        self.data_table.set_model(self.table_model)
        
        # Connect signals
        self.data_table.add_clicked.connect(self._on_add)
        self.data_table.edit_clicked.connect(self._on_edit)
        self.data_table.delete_clicked.connect(self._on_delete)
        
        layout.addWidget(self.data_table)
        
        # Initial status update
        self.data_table.update_status(self.table_model.rowCount())

    def _on_add(self):
        dialog = PenugasanDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            try:
                PenugasanService.create(
                    guru_id=data["guru_id"],
                    mapel_id=data["mapel_id"],
                    kelas_id=data["kelas_id"],
                    jam_per_minggu=data["jam_per_minggu"]
                )
                self.data_table.refresh()
            except ValueError as e:
                QMessageBox.warning(self, "Gagal Menambah Penugasan", str(e))

    def _on_edit(self, row: int):
        penugasan = self.table_model.get_penugasan_at(row)
        if not penugasan:
            return
            
        dialog = PenugasanDialog(self, penugasan=penugasan)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            try:
                PenugasanService.update(
                    penugasan_id=penugasan.id,
                    guru_id=data["guru_id"],
                    mapel_id=data["mapel_id"],
                    kelas_id=data["kelas_id"],
                    jam_per_minggu=data["jam_per_minggu"]
                )
                self.data_table.refresh()
            except ValueError as e:
                QMessageBox.warning(self, "Gagal Mengedit Penugasan", str(e))

    def _on_delete(self, row: int):
        penugasan = self.table_model.get_penugasan_at(row)
        if not penugasan:
            return
            
        reply = QMessageBox.question(
            self, 'Konfirmasi Hapus',
            f'Apakah Anda yakin ingin menghapus penugasan ini?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                if PenugasanService.delete(penugasan.id):
                    self.data_table.refresh()
            except ValueError as e:
                QMessageBox.warning(self, "Gagal Menghapus Penugasan", str(e))
