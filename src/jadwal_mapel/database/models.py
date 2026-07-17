"""
Definisi semua tabel ORM (12 tabel) menggunakan SQLAlchemy 2.x declarative mapping.

Tabel:
1. Konfigurasi — Key-value settings sekolah
2. Guru — Data guru
3. MataPelajaran — Data mata pelajaran
4. Kelas — Data kelas
5. Ruang — Data ruang (opsional)
6. Hari — Hari sekolah (Senin-Sabtu)
7. BlokWaktu — Blok waktu dalam satu hari (Pertemuan/Istirahat/Ishoma)
8. SubSlot — Sub-slot dalam blok pertemuan
9. Penugasan — Guru-Mapel-Kelas assignment
10. KetersediaanGuru — Ketersediaan guru per sub-slot
11. VersiJadwal — Versi/snapshot jadwal
12. JadwalItem — Item jadwal (penugasan di sub-slot)
"""
from datetime import datetime
from typing import Optional, List

from sqlalchemy import String, Integer, Boolean, DateTime, ForeignKey, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class untuk semua ORM models."""
    pass


# ─────────────────────────────────────────────
# 1. Konfigurasi
# ─────────────────────────────────────────────
class Konfigurasi(Base):
    """Tabel key-value untuk pengaturan sekolah (nama, alamat, dsb)."""
    __tablename__ = "konfigurasi"

    id: Mapped[int] = mapped_column(primary_key=True)
    kunci: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    nilai: Mapped[str] = mapped_column(Text, default="")

    def __repr__(self) -> str:
        return f"<Konfigurasi(kunci='{self.kunci}', nilai='{self.nilai}')>"


# ─────────────────────────────────────────────
# 2. Guru
# ─────────────────────────────────────────────
class Guru(Base):
    """Data guru pengajar."""
    __tablename__ = "guru"

    id: Mapped[int] = mapped_column(primary_key=True)
    kode: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    nama: Mapped[str] = mapped_column(String(200), nullable=False)
    max_jam_per_minggu: Mapped[int] = mapped_column(Integer, default=24)

    # Relationships
    penugasan_list: Mapped[List["Penugasan"]] = relationship(
        back_populates="guru", cascade="all, delete-orphan"
    )
    ketersediaan_list: Mapped[List["KetersediaanGuru"]] = relationship(
        back_populates="guru", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Guru(kode='{self.kode}', nama='{self.nama}')>"


# ─────────────────────────────────────────────
# 3. Mata Pelajaran
# ─────────────────────────────────────────────
class MataPelajaran(Base):
    """Data mata pelajaran."""
    __tablename__ = "mata_pelajaran"

    id: Mapped[int] = mapped_column(primary_key=True)
    kode: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    nama: Mapped[str] = mapped_column(String(200), nullable=False)
    durasi_per_sesi: Mapped[int] = mapped_column(Integer, default=40, doc="Durasi per sesi dalam menit (40 atau 80)")
    jam_per_minggu_default: Mapped[int] = mapped_column(Integer, default=2, doc="Default jam per minggu per kelas")

    # Relationships
    penugasan_list: Mapped[List["Penugasan"]] = relationship(
        back_populates="mapel", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<MataPelajaran(kode='{self.kode}', nama='{self.nama}')>"


# ─────────────────────────────────────────────
# 4. Kelas
# ─────────────────────────────────────────────
class Kelas(Base):
    """Data kelas."""
    __tablename__ = "kelas"

    id: Mapped[int] = mapped_column(primary_key=True)
    kode: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    nama: Mapped[str] = mapped_column(String(100), nullable=False)
    tingkat: Mapped[str] = mapped_column(String(10), nullable=False, doc="7/8/9/10/11/12")

    # Relationships
    penugasan_list: Mapped[List["Penugasan"]] = relationship(
        back_populates="kelas", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Kelas(kode='{self.kode}', nama='{self.nama}')>"


# ─────────────────────────────────────────────
# 5. Ruang (Opsional)
# ─────────────────────────────────────────────
class Ruang(Base):
    """Data ruang kelas/lab (opsional, bisa dinonaktifkan)."""
    __tablename__ = "ruang"

    id: Mapped[int] = mapped_column(primary_key=True)
    kode: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    nama: Mapped[str] = mapped_column(String(100), nullable=False)
    kapasitas: Mapped[int] = mapped_column(Integer, default=40)
    aktif: Mapped[bool] = mapped_column(Boolean, default=True)

    # Relationships
    jadwal_items: Mapped[List["JadwalItem"]] = relationship(
        back_populates="ruang"
    )

    def __repr__(self) -> str:
        return f"<Ruang(kode='{self.kode}', nama='{self.nama}')>"


# ─────────────────────────────────────────────
# 6. Hari
# ─────────────────────────────────────────────
class Hari(Base):
    """Hari sekolah dalam seminggu."""
    __tablename__ = "hari"

    id: Mapped[int] = mapped_column(primary_key=True)
    nama: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    urutan: Mapped[int] = mapped_column(Integer, nullable=False, doc="1=Senin, 6=Sabtu")
    aktif: Mapped[bool] = mapped_column(Boolean, default=True)

    # Relationships
    blok_waktu_list: Mapped[List["BlokWaktu"]] = relationship(
        back_populates="hari", cascade="all, delete-orphan",
        order_by="BlokWaktu.urutan"
    )

    def __repr__(self) -> str:
        return f"<Hari(nama='{self.nama}', urutan={self.urutan})>"


# ─────────────────────────────────────────────
# 7. Blok Waktu
# ─────────────────────────────────────────────
class BlokWaktu(Base):
    """
    Blok waktu dalam satu hari sekolah.
    Tipe: PERTEMUAN, ISTIRAHAT, atau ISHOMA.
    Blok PERTEMUAN bisa dipecah menjadi beberapa sub-slot.
    """
    __tablename__ = "blok_waktu"

    id: Mapped[int] = mapped_column(primary_key=True)
    hari_id: Mapped[int] = mapped_column(ForeignKey("hari.id", ondelete="CASCADE"), nullable=False)
    urutan: Mapped[int] = mapped_column(Integer, nullable=False, doc="Urutan blok dalam hari")
    tipe: Mapped[str] = mapped_column(String(20), nullable=False, doc="PERTEMUAN / ISTIRAHAT / ISHOMA")
    durasi_total_menit: Mapped[int] = mapped_column(Integer, nullable=False, doc="Total durasi blok dalam menit")
    jumlah_sub_slot: Mapped[int] = mapped_column(Integer, default=1, doc="Jumlah sub-slot (hanya untuk PERTEMUAN)")
    label: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, doc="Label opsional, misal 'Pertemuan 1'")

    # Relationships
    hari: Mapped["Hari"] = relationship(back_populates="blok_waktu_list")
    sub_slot_list: Mapped[List["SubSlot"]] = relationship(
        back_populates="blok_waktu", cascade="all, delete-orphan",
        order_by="SubSlot.urutan_dalam_blok"
    )

    __table_args__ = (
        UniqueConstraint('hari_id', 'urutan', name='uq_blok_hari_urutan'),
    )

    def __repr__(self) -> str:
        return f"<BlokWaktu(hari_id={self.hari_id}, urutan={self.urutan}, tipe='{self.tipe}')>"


# ─────────────────────────────────────────────
# 8. Sub-Slot (Jam Pelajaran)
# ─────────────────────────────────────────────
class SubSlot(Base):
    """
    Sub-slot (jam pelajaran) dalam satu blok pertemuan.
    Ini adalah unit terkecil yang bisa diisi oleh satu penugasan (guru-mapel-kelas).
    """
    __tablename__ = "sub_slot"

    id: Mapped[int] = mapped_column(primary_key=True)
    blok_waktu_id: Mapped[int] = mapped_column(ForeignKey("blok_waktu.id", ondelete="CASCADE"), nullable=False)
    urutan_dalam_blok: Mapped[int] = mapped_column(Integer, nullable=False, doc="Urutan sub-slot dalam blok (1, 2, ...)")
    waktu_mulai: Mapped[str] = mapped_column(String(5), nullable=False, doc="Format HH:MM")
    waktu_selesai: Mapped[str] = mapped_column(String(5), nullable=False, doc="Format HH:MM")
    durasi_menit: Mapped[int] = mapped_column(Integer, nullable=False, default=40)

    # Relationships
    blok_waktu: Mapped["BlokWaktu"] = relationship(back_populates="sub_slot_list")
    ketersediaan_list: Mapped[List["KetersediaanGuru"]] = relationship(
        back_populates="sub_slot", cascade="all, delete-orphan"
    )
    jadwal_items: Mapped[List["JadwalItem"]] = relationship(
        back_populates="sub_slot"
    )

    __table_args__ = (
        UniqueConstraint('blok_waktu_id', 'urutan_dalam_blok', name='uq_subslot_blok_urutan'),
    )

    @property
    def hari(self) -> "Hari":
        """Akses hari melalui blok_waktu."""
        return self.blok_waktu.hari

    def __repr__(self) -> str:
        return f"<SubSlot(blok={self.blok_waktu_id}, urutan={self.urutan_dalam_blok}, {self.waktu_mulai}-{self.waktu_selesai})>"


# ─────────────────────────────────────────────
# 9. Penugasan (Assignment)
# ─────────────────────────────────────────────
class Penugasan(Base):
    """
    Penugasan mengajar: guru X mengajar mapel Y di kelas Z, sebanyak N jam/minggu.
    """
    __tablename__ = "penugasan"

    id: Mapped[int] = mapped_column(primary_key=True)
    guru_id: Mapped[int] = mapped_column(ForeignKey("guru.id", ondelete="CASCADE"), nullable=False)
    mapel_id: Mapped[int] = mapped_column(ForeignKey("mata_pelajaran.id", ondelete="CASCADE"), nullable=False)
    kelas_id: Mapped[int] = mapped_column(ForeignKey("kelas.id", ondelete="CASCADE"), nullable=False)
    jam_per_minggu: Mapped[int] = mapped_column(Integer, nullable=False, default=2)

    # Relationships
    guru: Mapped["Guru"] = relationship(back_populates="penugasan_list")
    mapel: Mapped["MataPelajaran"] = relationship(back_populates="penugasan_list")
    kelas: Mapped["Kelas"] = relationship(back_populates="penugasan_list")
    jadwal_items: Mapped[List["JadwalItem"]] = relationship(
        back_populates="penugasan", cascade="all, delete-orphan"
    )

    __table_args__ = (
        UniqueConstraint('guru_id', 'mapel_id', 'kelas_id', name='uq_penugasan'),
    )

    def __repr__(self) -> str:
        return f"<Penugasan(guru={self.guru_id}, mapel={self.mapel_id}, kelas={self.kelas_id}, jam={self.jam_per_minggu})>"


# ─────────────────────────────────────────────
# 10. Ketersediaan Guru
# ─────────────────────────────────────────────
class KetersediaanGuru(Base):
    """
    Ketersediaan mengajar guru per sub-slot.
    Hanya perlu dibuat untuk guru yang MEMILIKI pembatasan.
    Guru tanpa record di tabel ini = bebas kapan saja.
    """
    __tablename__ = "ketersediaan_guru"

    id: Mapped[int] = mapped_column(primary_key=True)
    guru_id: Mapped[int] = mapped_column(ForeignKey("guru.id", ondelete="CASCADE"), nullable=False)
    sub_slot_id: Mapped[int] = mapped_column(ForeignKey("sub_slot.id", ondelete="CASCADE"), nullable=False)
    tersedia: Mapped[bool] = mapped_column(Boolean, default=True)

    # Relationships
    guru: Mapped["Guru"] = relationship(back_populates="ketersediaan_list")
    sub_slot: Mapped["SubSlot"] = relationship(back_populates="ketersediaan_list")

    __table_args__ = (
        UniqueConstraint('guru_id', 'sub_slot_id', name='uq_ketersediaan'),
    )

    def __repr__(self) -> str:
        return f"<KetersediaanGuru(guru={self.guru_id}, slot={self.sub_slot_id}, tersedia={self.tersedia})>"


# ─────────────────────────────────────────────
# 11. Versi Jadwal
# ─────────────────────────────────────────────
class VersiJadwal(Base):
    """
    Versi/snapshot jadwal (misal per semester).
    Bisa ada beberapa versi sekaligus tanpa saling menimpa.
    """
    __tablename__ = "versi_jadwal"

    id: Mapped[int] = mapped_column(primary_key=True)
    nama: Mapped[str] = mapped_column(String(200), nullable=False)
    deskripsi: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    semester: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, doc="Ganjil / Genap")
    tahun_ajaran: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, doc="2025/2026")
    is_final: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)

    # Relationships
    jadwal_items: Mapped[List["JadwalItem"]] = relationship(
        back_populates="versi_jadwal", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<VersiJadwal(nama='{self.nama}', semester='{self.semester}')>"


# ─────────────────────────────────────────────
# 12. Jadwal Item
# ─────────────────────────────────────────────
class JadwalItem(Base):
    """
    Satu item jadwal: penugasan X ditempatkan di sub-slot Y (opsional di ruang Z).
    Ini adalah unit terkecil dari jadwal.
    """
    __tablename__ = "jadwal_item"

    id: Mapped[int] = mapped_column(primary_key=True)
    versi_jadwal_id: Mapped[int] = mapped_column(ForeignKey("versi_jadwal.id", ondelete="CASCADE"), nullable=False)
    penugasan_id: Mapped[int] = mapped_column(ForeignKey("penugasan.id", ondelete="CASCADE"), nullable=False)
    sub_slot_id: Mapped[int] = mapped_column(ForeignKey("sub_slot.id", ondelete="CASCADE"), nullable=False)
    ruang_id: Mapped[Optional[int]] = mapped_column(ForeignKey("ruang.id", ondelete="SET NULL"), nullable=True)

    # Relationships
    versi_jadwal: Mapped["VersiJadwal"] = relationship(back_populates="jadwal_items")
    penugasan: Mapped["Penugasan"] = relationship(back_populates="jadwal_items")
    sub_slot: Mapped["SubSlot"] = relationship(back_populates="jadwal_items")
    ruang: Mapped[Optional["Ruang"]] = relationship(back_populates="jadwal_items")

    __table_args__ = (
        # Satu sub-slot per versi hanya boleh diisi oleh satu kelas
        # (tapi bisa diisi lebih dari satu item jika beda kelas — itu bukan constraint di sini,
        #  conflict detection dilakukan di conflict_service)
        UniqueConstraint('versi_jadwal_id', 'penugasan_id', 'sub_slot_id', name='uq_jadwal_item'),
    )

    def __repr__(self) -> str:
        return f"<JadwalItem(versi={self.versi_jadwal_id}, penugasan={self.penugasan_id}, slot={self.sub_slot_id})>"
