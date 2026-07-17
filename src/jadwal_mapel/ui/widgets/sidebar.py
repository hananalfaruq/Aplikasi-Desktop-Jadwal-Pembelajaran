"""
Widget sidebar navigasi utama aplikasi.
Menampilkan judul aplikasi dan daftar menu navigasi halaman.
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QListWidget, QListWidgetItem
from PySide6.QtCore import Signal, Qt


class Sidebar(QWidget):
    """Sidebar navigasi aplikasi dengan daftar menu halaman."""

    # Signal yang dipancarkan saat item menu dipilih
    page_changed = Signal(int)

    # Daftar nama halaman yang tersedia di sidebar
    PAGE_ITEMS = [
        "Dashboard",
        "Data Guru",
        "Ketersediaan Guru",
        "Mata Pelajaran",
        "Data Kelas",
        "Ruang",
        "Struktur Waktu",
        "Penugasan",
        "Generate Jadwal",
        "Editor Jadwal",
        "Ekspor & Cetak",
        "Pengaturan",
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setFixedWidth(220)
        self._setup_ui()

    def _setup_ui(self):
        """Inisialisasi komponen UI sidebar."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ── Judul aplikasi ──
        title = QLabel("📅 Jadwal Mapel")
        title.setObjectName("sidebarTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(title)

        subtitle = QLabel("Penyusun Jadwal Otomatis")
        subtitle.setObjectName("sidebarSubtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(subtitle)

        # ── Daftar menu navigasi ──
        self.list_widget = QListWidget()
        self.list_widget.setObjectName("sidebarList")
        self.list_widget.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        for teks in self.PAGE_ITEMS:
            item = QListWidgetItem(teks)
            item.setSizeHint(item.sizeHint())
            self.list_widget.addItem(item)

        # Pilih item pertama secara default
        self.list_widget.setCurrentRow(0)

        # Hubungkan signal
        self.list_widget.currentRowChanged.connect(self.page_changed.emit)

        layout.addWidget(self.list_widget, stretch=1)

        # ── Spacer bawah ──
        versi_label = QLabel("v1.0.0")
        versi_label.setObjectName("statusLabel")
        versi_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(versi_label)
