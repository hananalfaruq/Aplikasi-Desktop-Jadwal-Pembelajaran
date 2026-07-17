"""
Main Window aplikasi. Menggabungkan Sidebar dan QStackedWidget.
"""
from PySide6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QStackedWidget, QLabel
from PySide6.QtCore import Qt

from jadwal_mapel.ui.widgets.sidebar import Sidebar

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Jadwal Mapel — Penyusun Jadwal Mengajar Otomatis")
        self.setMinimumSize(1200, 700)

        # Setup central widget and layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QHBoxLayout(self.central_widget)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)

        # Create sidebar and stacked widget
        self.sidebar = Sidebar()
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setObjectName("main_stacked_widget")

        # Add to layout
        self.layout.addWidget(self.sidebar)
        self.layout.addWidget(self.stacked_widget)

        # Setup pages
        self._setup_pages()

        # Connect sidebar navigation
        self.sidebar.page_changed.connect(self.stacked_widget.setCurrentIndex)
        
        # Select first page by default
        self.sidebar.list_widget.setCurrentRow(0)

    def _setup_pages(self):
        """Inisialisasi semua halaman dan tambahkan ke QStackedWidget."""
        from jadwal_mapel.ui.pages.dashboard_page import DashboardPage
        from jadwal_mapel.ui.pages.guru_page import GuruPage
        from jadwal_mapel.ui.pages.ketersediaan_page import KetersediaanPage
        from jadwal_mapel.ui.pages.mapel_page import MapelPage
        from jadwal_mapel.ui.pages.kelas_page import KelasPage
        from jadwal_mapel.ui.pages.ruang_page import RuangPage
        from jadwal_mapel.ui.pages.waktu_page import WaktuPage
        from jadwal_mapel.ui.pages.penugasan_page import PenugasanPage
        from jadwal_mapel.ui.pages.generate_page import GeneratePage
        from jadwal_mapel.ui.pages.editor_page import EditorPage
        from jadwal_mapel.ui.pages.export_page import ExportPage
        from jadwal_mapel.ui.pages.pengaturan_page import PengaturanPage
        
        # 0: Dashboard
        self.stacked_widget.addWidget(DashboardPage(self))
        # 1: Data Guru
        self.stacked_widget.addWidget(GuruPage(self))
        # 2: Ketersediaan Guru
        self.stacked_widget.addWidget(KetersediaanPage(self))
        # 3: Mata Pelajaran
        self.stacked_widget.addWidget(MapelPage(self))
        # 4: Data Kelas
        self.stacked_widget.addWidget(KelasPage(self))
        # 5: Ruang
        self.stacked_widget.addWidget(RuangPage(self))
        # 6: Struktur Waktu
        self.stacked_widget.addWidget(WaktuPage(self))
        # 7: Penugasan
        self.stacked_widget.addWidget(PenugasanPage(self))
        # 8: Generate Jadwal
        self.stacked_widget.addWidget(GeneratePage(self))
        # 9: Editor Jadwal
        self.stacked_widget.addWidget(EditorPage(self))
        # 10: Ekspor & Cetak
        self.stacked_widget.addWidget(ExportPage(self))
            
        # 11: Pengaturan
        self.stacked_widget.addWidget(PengaturanPage(self))

    def _create_placeholder_page(self, text: str) -> QWidget:
        """Helper untuk membuat halaman sementara."""
        widget = QWidget()
        layout = QHBoxLayout(widget)
        label = QLabel(text)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("font-size: 24pt; color: #a6adc8;")
        layout.addWidget(label)
        return widget
