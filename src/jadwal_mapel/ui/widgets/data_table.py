"""
Widget tabel data reusable dengan toolbar CRUD.
Digunakan oleh halaman Guru, Mapel, Kelas, Ruang, dsb.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QTableView, QAbstractItemView,
    QHeaderView,
)
from PySide6.QtCore import Signal, Qt


class DataTableWidget(QWidget):
    """Widget tabel CRUD reusable dengan search bar, toolbar, dan status bar."""

    # Sinyal-sinyal yang dipancarkan oleh toolbar
    add_clicked = Signal()
    edit_clicked = Signal(int)
    delete_clicked = Signal(int)
    search_changed = Signal(str)

    def __init__(self, title: str = "Data", parent=None):
        super().__init__(parent)
        self.setObjectName("dataTableWidget")
        self._title_text = title
        self._setup_ui()

    def _setup_ui(self):
        """Inisialisasi seluruh komponen UI tabel data."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 16)
        layout.setSpacing(12)

        # ── Judul halaman ──
        self.title_label = QLabel(self._title_text)
        self.title_label.setObjectName("titleLabel")
        layout.addWidget(self.title_label)

        # ── Baris toolbar: Search + Tombol aksi ──
        toolbar = QWidget()
        toolbar.setObjectName("toolbar")
        toolbar_layout = QHBoxLayout(toolbar)
        toolbar_layout.setContentsMargins(0, 0, 0, 0)
        toolbar_layout.setSpacing(8)

        # Search bar
        self.search_input = QLineEdit()
        self.search_input.setObjectName("searchInput")
        self.search_input.setPlaceholderText("🔍  Cari...")
        self.search_input.setClearButtonEnabled(True)
        self.search_input.textChanged.connect(self.search_changed.emit)
        toolbar_layout.addWidget(self.search_input)

        toolbar_layout.addStretch()

        # Tombol Tambah
        self.btn_tambah = QPushButton("＋  Tambah")
        self.btn_tambah.setObjectName("primaryButton")
        self.btn_tambah.setToolTip("Tambah data baru")
        self.btn_tambah.clicked.connect(self.add_clicked.emit)
        toolbar_layout.addWidget(self.btn_tambah)

        # Tombol Edit
        self.btn_edit = QPushButton("✏️  Edit")
        self.btn_edit.setToolTip("Edit data yang dipilih")
        self.btn_edit.clicked.connect(self._on_edit_clicked)
        toolbar_layout.addWidget(self.btn_edit)

        # Tombol Hapus
        self.btn_hapus = QPushButton("🗑️  Hapus")
        self.btn_hapus.setObjectName("dangerButton")
        self.btn_hapus.setToolTip("Hapus data yang dipilih")
        self.btn_hapus.clicked.connect(self._on_delete_clicked)
        toolbar_layout.addWidget(self.btn_hapus)

        # Tombol Refresh
        self.btn_refresh = QPushButton("🔄  Refresh")
        self.btn_refresh.setToolTip("Muat ulang data")
        self.btn_refresh.clicked.connect(self.refresh)
        toolbar_layout.addWidget(self.btn_refresh)

        layout.addWidget(toolbar)

        # ── Tabel data ──
        self.table_view = QTableView()
        self.table_view.setObjectName("dataTable")
        self.table_view.setAlternatingRowColors(True)
        self.table_view.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table_view.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table_view.setSortingEnabled(True)
        self.table_view.verticalHeader().setVisible(False)
        self.table_view.horizontalHeader().setStretchLastSection(True)
        self.table_view.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.table_view.setShowGrid(False)
        self.table_view.doubleClicked.connect(
            lambda idx: self.edit_clicked.emit(idx.row())
        )
        layout.addWidget(self.table_view, stretch=1)

        # ── Status bar ──
        self.status_label = QLabel("0 data")
        self.status_label.setObjectName("statusLabel")
        layout.addWidget(self.status_label)

    def set_model(self, model):
        """Pasang model tabel ke QTableView."""
        self.table_view.setModel(model)

    def get_selected_row(self) -> int:
        """Ambil indeks baris yang sedang dipilih. Kembalikan -1 jika tidak ada."""
        indexes = self.table_view.selectionModel().selectedRows()
        if indexes:
            return indexes[0].row()
        return -1

    def refresh(self):
        """Muat ulang data dari model (panggil refresh pada model)."""
        model = self.table_view.model()
        if model and hasattr(model, "refresh"):
            model.refresh()
            count = model.rowCount()
            self.status_label.setText(f"{count} data")

    def update_status(self, count: int):
        """Perbarui label status dengan jumlah data."""
        self.status_label.setText(f"{count} data")

    def _on_edit_clicked(self):
        """Handler internal untuk tombol Edit."""
        row = self.get_selected_row()
        if row >= 0:
            self.edit_clicked.emit(row)

    def _on_delete_clicked(self):
        """Handler internal untuk tombol Hapus."""
        row = self.get_selected_row()
        if row >= 0:
            self.delete_clicked.emit(row)
