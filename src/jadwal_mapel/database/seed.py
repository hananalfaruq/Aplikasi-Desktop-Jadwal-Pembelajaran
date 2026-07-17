"""
Data awal (seed) untuk database.
Berisi: konfigurasi default, hari sekolah, dan struktur waktu harian.
"""
import logging
from sqlalchemy.orm import Session

from jadwal_mapel.database.models import Konfigurasi, Hari, BlokWaktu, SubSlot

logger = logging.getLogger(__name__)


def seed_konfigurasi(session: Session) -> None:
    """Isi konfigurasi default jika belum ada."""
    defaults = {
        "nama_sekolah": "Nama Sekolah",
        "alamat_sekolah": "Alamat Sekolah",
        "kepala_sekolah": "Nama Kepala Sekolah",
        "nip_kepala_sekolah": "",
        "tahun_ajaran": "2025/2026",
        "semester": "Ganjil",
    }
    for kunci, nilai in defaults.items():
        existing = session.query(Konfigurasi).filter_by(kunci=kunci).first()
        if existing is None:
            session.add(Konfigurasi(kunci=kunci, nilai=nilai))
    session.commit()
    logger.info("Seed konfigurasi selesai.")


def seed_hari(session: Session) -> None:
    """Isi hari sekolah (Senin-Sabtu) jika belum ada."""
    if session.query(Hari).count() > 0:
        return

    hari_list = [
        Hari(nama="Senin", urutan=1, aktif=True),
        Hari(nama="Selasa", urutan=2, aktif=True),
        Hari(nama="Rabu", urutan=3, aktif=True),
        Hari(nama="Kamis", urutan=4, aktif=True),
        Hari(nama="Jumat", urutan=5, aktif=True),
        Hari(nama="Sabtu", urutan=6, aktif=True),
    ]
    session.add_all(hari_list)
    session.commit()
    logger.info("Seed hari sekolah selesai (Senin-Sabtu).")


def _buat_sub_slot_untuk_blok(blok: BlokWaktu, waktu_mulai_str: str, durasi_per_slot: int) -> None:
    """Helper: buat sub-slot untuk satu blok pertemuan."""
    jam, menit = map(int, waktu_mulai_str.split(":"))

    for i in range(blok.jumlah_sub_slot):
        mulai = f"{jam:02d}:{menit:02d}"
        menit += durasi_per_slot
        if menit >= 60:
            jam += menit // 60
            menit = menit % 60
        selesai = f"{jam:02d}:{menit:02d}"

        sub_slot = SubSlot(
            blok_waktu=blok,
            urutan_dalam_blok=i + 1,
            waktu_mulai=mulai,
            waktu_selesai=selesai,
            durasi_menit=durasi_per_slot,
        )
        blok.sub_slot_list.append(sub_slot)


def seed_struktur_waktu(session: Session) -> None:
    """
    Isi struktur waktu harian default jika belum ada.
    
    Senin-Kamis & Sabtu (pola sama):
      Pertemuan 1 (07:30-08:50, 2×40') → Istirahat 1 (08:50-09:20, 30')
      → Pertemuan 2 (09:20-10:40, 2×40') → Pertemuan 3 (10:40-12:00, 2×40')
      → Istirahat 2/Ishoma (12:00-13:30, 90') → Pertemuan 4 (13:30-14:50, 2×40')
    
    Jumat (pola berbeda):
      Pertemuan 1 (07:30-08:50, 2×40') → Istirahat 1 (08:50-09:20, 30')
      → Pertemuan 2 (09:20-10:40, 2×40') → Istirahat 2/Sholat Jumat (10:40-14:00, 200')
      → Pertemuan 3 (14:00-15:20, 2×40')
    """
    # Cek apakah sudah ada blok waktu
    if session.query(BlokWaktu).count() > 0:
        return

    hari_list = session.query(Hari).order_by(Hari.urutan).all()

    for hari in hari_list:
        if hari.nama == "Jumat":
            _seed_struktur_jumat(session, hari)
        else:
            _seed_struktur_reguler(session, hari)

    session.commit()
    logger.info("Seed struktur waktu harian selesai.")


def _seed_struktur_reguler(session: Session, hari: Hari) -> None:
    """Struktur waktu untuk Senin-Kamis & Sabtu."""
    blok_defs = [
        # (urutan, tipe, durasi_total, jumlah_sub_slot, label, waktu_mulai_slot)
        (1, "PERTEMUAN", 80, 2, "Pertemuan 1", "07:30"),
        (2, "ISTIRAHAT", 30, 0, "Istirahat 1", None),
        (3, "PERTEMUAN", 80, 2, "Pertemuan 2", "09:20"),
        (4, "PERTEMUAN", 80, 2, "Pertemuan 3", "10:40"),
        (5, "ISHOMA", 90, 0, "Ishoma", None),
        (6, "PERTEMUAN", 80, 2, "Pertemuan 4", "13:30"),
    ]

    for urutan, tipe, durasi, jml_slot, label, waktu_mulai in blok_defs:
        blok = BlokWaktu(
            hari=hari,
            urutan=urutan,
            tipe=tipe,
            durasi_total_menit=durasi,
            jumlah_sub_slot=jml_slot if tipe == "PERTEMUAN" else 0,
            label=label,
        )
        session.add(blok)

        if tipe == "PERTEMUAN" and waktu_mulai:
            _buat_sub_slot_untuk_blok(blok, waktu_mulai, durasi_per_slot=40)


def _seed_struktur_jumat(session: Session, hari: Hari) -> None:
    """Struktur waktu untuk hari Jumat (3 pertemuan, istirahat panjang sholat Jumat)."""
    blok_defs = [
        (1, "PERTEMUAN", 80, 2, "Pertemuan 1", "07:30"),
        (2, "ISTIRAHAT", 30, 0, "Istirahat 1", None),
        (3, "PERTEMUAN", 80, 2, "Pertemuan 2", "09:20"),
        (4, "ISHOMA", 200, 0, "Sholat Jumat & Istirahat", None),
        (5, "PERTEMUAN", 80, 2, "Pertemuan 3", "14:00"),
    ]

    for urutan, tipe, durasi, jml_slot, label, waktu_mulai in blok_defs:
        blok = BlokWaktu(
            hari=hari,
            urutan=urutan,
            tipe=tipe,
            durasi_total_menit=durasi,
            jumlah_sub_slot=jml_slot if tipe == "PERTEMUAN" else 0,
            label=label,
        )
        session.add(blok)

        if tipe == "PERTEMUAN" and waktu_mulai:
            _buat_sub_slot_untuk_blok(blok, waktu_mulai, durasi_per_slot=40)


def run_all_seeds(session: Session) -> None:
    """Jalankan semua seed data."""
    seed_konfigurasi(session)
    seed_hari(session)
    seed_struktur_waktu(session)
    logger.info("Semua seed data selesai.")
