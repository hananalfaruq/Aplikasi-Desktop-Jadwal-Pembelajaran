"""
Halaman Editor Jadwal Visual.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QDialog
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QColor, QBrush, QFont

from jadwal_mapel.services.ketersediaan_service import KetersediaanService
from jadwal_mapel.services.guru_service import GuruService
from jadwal_mapel.services.kelas_service import KelasService
from jadwal_mapel.services.editor_service import EditorService
from jadwal_mapel.services.conflict_service import ConflictService

from jadwal_mapel.ui.dialogs.pilih_versi_dialog import PilihVersiDialog
from jadwal_mapel.ui.dialogs.move_jadwal_dialog import MoveJadwalDialog


class EditorPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("editorPage")
        
        self.current_versi_id = None
        self.struktur_hari = KetersediaanService.get_struktur_waktu()
        self.list_guru = GuruService.get_all()
        self.list_kelas = KelasService.get_all()
        
        self.jadwal_data = {} # { sub_slot_id: [JadwalItem, ...] }
        
        self._setup_ui()
        self._build_grid_structure()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # ─── HEADER & TOOLBAR ───
        header_layout = QHBoxLayout()
        
        self.lbl_versi = QLabel("Belum ada versi jadwal yang dipilih")
        self.lbl_versi.setStyleSheet("font-size: 14pt; font-weight: bold;")
        header_layout.addWidget(self.lbl_versi)
        
        header_layout.addStretch()
        
        btn_pilih_versi = QPushButton("Pilih Versi Jadwal")
        btn_pilih_versi.setObjectName("primaryButton")
        btn_pilih_versi.clicked.connect(self._on_pilih_versi)
        header_layout.addWidget(btn_pilih_versi)
        
        layout.addLayout(header_layout)
        
        # ─── FILTER BAR ───
        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Tampilkan Jadwal:"))
        
        self.combo_mode = QComboBox()
        self.combo_mode.addItems(["KELAS", "GURU"])
        self.combo_mode.currentIndexChanged.connect(self._on_mode_changed)
        filter_layout.addWidget(self.combo_mode)
        
        self.combo_target = QComboBox()
        self.combo_target.setMinimumWidth(200)
        self.combo_target.currentIndexChanged.connect(self._load_jadwal)
        filter_layout.addWidget(self.combo_target)
        
        filter_layout.addStretch()
        
        self.btn_cek_bentrok = QPushButton("Cek Bentrok")
        self.btn_cek_bentrok.clicked.connect(self._on_cek_bentrok)
        self.btn_cek_bentrok.setEnabled(False)
        filter_layout.addWidget(self.btn_cek_bentrok)
        
        layout.addLayout(filter_layout)
        
        # ─── TABLE GRID ───
        self.table = QTableWidget()
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #1e1e2e;
                gridline-color: #313244;
                border: 1px solid #313244;
            }
            QTableWidget::item {
                padding: 5px;
            }
        """)
        
        # Double click event to move/edit item
        self.table.itemDoubleClicked.connect(self._on_item_double_clicked)
        
        layout.addWidget(self.table)
        
        # Init Filter
        self._on_mode_changed()

    def _on_mode_changed(self):
        self.combo_target.blockSignals(True)
        self.combo_target.clear()
        
        mode = self.combo_mode.currentText()
        if mode == "KELAS":
            for k in self.list_kelas:
                self.combo_target.addItem(f"{k.tingkat} - {k.nama}", k.id)
        elif mode == "GURU":
            for g in self.list_guru:
                self.combo_target.addItem(f"{g.kode} - {g.nama}", g.id)
                
        self.combo_target.blockSignals(False)
        self._load_jadwal()

    def _on_pilih_versi(self):
        dialog = PilihVersiDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted and dialog.selected_versi_id:
            self.current_versi_id = dialog.selected_versi_id
            self.lbl_versi.setText(f"Versi Jadwal Aktif: {self.current_versi_id}")
            self.btn_cek_bentrok.setEnabled(True)
            self._load_jadwal()

    def _build_grid_structure(self):
        """Membangun kerangka QTableWidget berdasarkan struktur hari & sub_slot."""
        if not self.struktur_hari:
            return
            
        # Kolom = Hari
        self.table.setColumnCount(len(self.struktur_hari))
        headers = [h.nama for h in self.struktur_hari]
        self.table.setHorizontalHeaderLabels(headers)
        
        # Baris = Maksimal jumlah sub_slot dalam satu hari
        max_rows = 0
        for h in self.struktur_hari:
            count = sum(1 for b in h.blok_waktu_list for s in b.sub_slot_list)
            max_rows = max(max_rows, count)
            
        self.table.setRowCount(max_rows)
        
        # Simpan pemetaan (row, col) ke sub_slot_id dan sebaliknya
        self.cell_to_subslot = {} # {(row, col): sub_slot}
        self.subslot_to_cell = {} # {sub_slot_id: (row, col)}
        
        for col, h in enumerate(self.struktur_hari):
            row = 0
            for b in h.blok_waktu_list:
                for s in b.sub_slot_list:
                    self.cell_to_subslot[(row, col)] = s
                    self.subslot_to_cell[s.id] = (row, col)
                    row += 1

    def _load_jadwal(self):
        if not self.current_versi_id or self.combo_target.currentIndex() < 0:
            self.table.clearContents()
            return
            
        mode = self.combo_mode.currentText()
        target_id = self.combo_target.currentData()
        
        self.jadwal_data = EditorService.get_jadwal_grid(self.current_versi_id, mode, target_id)
        self._render_grid()

    def _render_grid(self):
        self.table.clearContents()
        
        mode = self.combo_mode.currentText()
        
        for row in range(self.table.rowCount()):
            for col in range(self.table.columnCount()):
                sub_slot = self.cell_to_subslot.get((row, col))
                
                if not sub_slot:
                    # Cell kosong (misal Jumat yang slotnya lebih sedikit)
                    item = QTableWidgetItem("")
                    item.setBackground(QBrush(QColor("#181825"))) # Crust
                    item.setFlags(Qt.ItemFlag.NoItemFlags)
                    self.table.setItem(row, col, item)
                    continue
                    
                items = self.jadwal_data.get(sub_slot.id, [])
                
                # Buat QTableWidgetItem
                cell_text = f"[{sub_slot.waktu_mulai}]\n"
                
                if not items:
                    cell_text += "-"
                    bg_color = QColor("#313244") # Surface0
                    item_ui = QTableWidgetItem(cell_text)
                    item_ui.setData(Qt.ItemDataRole.UserRole, None)
                else:
                    # Jika ada bentrok (lebih dari 1 item di cell yang sama untuk 1 target)
                    if len(items) > 1:
                        bg_color = QColor("#f38ba8") # Red
                        cell_text += "BENTROK!\n" + "\n".join([i.penugasan.mapel.nama for i in items])
                        item_ui = QTableWidgetItem(cell_text)
                        item_ui.setData(Qt.ItemDataRole.UserRole, items[0]) # Ambil item pertama utk referensi move
                    else:
                        j_item = items[0]
                        bg_color = QColor("#89b4fa") # Blue
                        if mode == "KELAS":
                            cell_text += f"{j_item.penugasan.mapel.nama}\n{j_item.penugasan.guru.nama}"
                        else:
                            cell_text += f"{j_item.penugasan.mapel.nama}\nKls: {j_item.penugasan.kelas.nama}"
                            
                        item_ui = QTableWidgetItem(cell_text)
                        item_ui.setData(Qt.ItemDataRole.UserRole, j_item)
                
                item_ui.setBackground(QBrush(bg_color))
                item_ui.setForeground(QBrush(QColor("#11111b"))) # Dark text
                item_ui.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                
                # Biar tulisannya muat
                font = QFont()
                font.setPointSize(9)
                item_ui.setFont(font)
                
                self.table.setItem(row, col, item_ui)

    def _on_item_double_clicked(self, item_ui: QTableWidgetItem):
        j_item = item_ui.data(Qt.ItemDataRole.UserRole)
        if not j_item:
            return
            
        dialog = MoveJadwalDialog(self, j_item)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            new_sub_slot_id = dialog.selected_sub_slot_id
            try:
                EditorService.move_jadwal(j_item.id, new_sub_slot_id)
                self._load_jadwal()
            except ValueError as e:
                QMessageBox.warning(self, "Gagal Memindah", str(e))

    def _on_cek_bentrok(self):
        if not self.current_versi_id:
            return
            
        result = ConflictService.check_versi_jadwal(self.current_versi_id)
        
        if not result.has_conflict:
            QMessageBox.information(self, "Bebas Bentrok", "Luar biasa! Tidak ada bentrok pada versi jadwal ini.")
        else:
            msg = "Ditemukan Bentrok:\n\n"
            for c in result.guru_conflicts:
                msg += f"• {c}\n"
            for c in result.kelas_conflicts:
                msg += f"• {c}\n"
            for c in result.ketersediaan_conflicts:
                msg += f"• {c}\n"
                
            # Scrollable message box
            box = QMessageBox(self)
            box.setIcon(QMessageBox.Icon.Warning)
            box.setWindowTitle("Hasil Cek Bentrok")
            box.setText("Terdapat bentrok pada jadwal.")
            box.setDetailedText(msg)
            box.exec()
