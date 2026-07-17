"""
Halaman Dashboard.
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame
from PySide6.QtCore import Qt

from jadwal_mapel.services.guru_service import GuruService
from jadwal_mapel.services.mapel_service import MapelService
from jadwal_mapel.services.kelas_service import KelasService
from jadwal_mapel.services.waktu_service import WaktuService
from jadwal_mapel.services.pengaturan_service import PengaturanService

class DashboardPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("dashboardPage")
        self._setup_ui()
        self.refresh()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Welcome Text
        self.title_label = QLabel("Dashboard")
        self.title_label.setObjectName("titleLabel")
        self.title_label.setStyleSheet("font-size: 24pt; color: #89b4fa; font-weight: bold;")
        
        self.subtitle_label = QLabel("Memuat...")
        self.subtitle_label.setObjectName("subtitleLabel")
        self.subtitle_label.setStyleSheet("font-size: 14pt; color: #a6adc8;")
        
        layout.addWidget(self.title_label)
        layout.addWidget(self.subtitle_label)

        # Stat Cards
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(20)
        
        self.card_guru = self._create_stat_card("Total Guru", "0", "#a6e3a1")
        self.card_mapel = self._create_stat_card("Mata Pelajaran", "0", "#f9e2af")
        self.card_kelas = self._create_stat_card("Total Kelas", "0", "#fab387")
        self.card_waktu = self._create_stat_card("Sub-slot / Minggu", "0", "#cba6f7")
        
        cards_layout.addWidget(self.card_guru)
        cards_layout.addWidget(self.card_mapel)
        cards_layout.addWidget(self.card_kelas)
        cards_layout.addWidget(self.card_waktu)
        
        layout.addLayout(cards_layout)
        layout.addStretch()

    def _create_stat_card(self, title: str, value: str, color: str) -> QFrame:
        frame = QFrame()
        frame.setObjectName("statCard")
        frame.setStyleSheet(f"""
            QFrame#statCard {{
                background-color: #313244;
                border-radius: 10px;
                border-left: 5px solid {color};
            }}
        """)
        
        layout = QVBoxLayout(frame)
        
        lbl_value = QLabel(value)
        lbl_value.setStyleSheet(f"font-size: 32pt; font-weight: bold; color: {color};")
        
        lbl_title = QLabel(title)
        lbl_title.setStyleSheet("font-size: 11pt; color: #a6adc8;")
        
        layout.addWidget(lbl_value)
        layout.addWidget(lbl_title)
        
        # Simpan reference ke label value di dalam object frame agar bisa diupdate
        frame.lbl_value = lbl_value
        
        return frame

    def refresh(self):
        """Memuat data statistik dari database."""
        nama_sekolah = PengaturanService.get("nama_sekolah") or "Nama Sekolah Belum Diatur"
        tahun_ajaran = PengaturanService.get("tahun_ajaran") or "-"
        semester = PengaturanService.get("semester") or "-"
        
        self.subtitle_label.setText(f"{nama_sekolah} — Tahun Ajaran {tahun_ajaran} ({semester})")
        
        self.card_guru.lbl_value.setText(str(GuruService.count()))
        self.card_mapel.lbl_value.setText(str(MapelService.count()))
        self.card_kelas.lbl_value.setText(str(KelasService.count()))
        self.card_waktu.lbl_value.setText(str(WaktuService.count_sub_slots()))
