"""
Service layer untuk pengelolaan data Mata Pelajaran.
Menyediakan operasi CRUD dan validasi bisnis.
"""
import logging
from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from jadwal_mapel.database.engine import get_session
from jadwal_mapel.database.models import MataPelajaran, Penugasan

logger = logging.getLogger(__name__)


class MapelService:
    """Service untuk operasi CRUD dan logika bisnis data mata pelajaran."""

    @staticmethod
    def get_all() -> list[MataPelajaran]:
        """Ambil semua data mata pelajaran, diurutkan berdasarkan nama."""
        session: Session = get_session()
        try:
            hasil = session.query(MataPelajaran).order_by(MataPelajaran.nama).all()
            session.expunge_all()
            return hasil
        except Exception as e:
            logger.error(f"Gagal mengambil semua data mata pelajaran: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def get_by_id(id: int) -> Optional[MataPelajaran]:
        """
        Ambil data mata pelajaran berdasarkan ID.

        Args:
            id: ID mata pelajaran yang dicari.

        Returns:
            Objek MataPelajaran jika ditemukan, None jika tidak ada.
        """
        session: Session = get_session()
        try:
            mapel = session.get(MataPelajaran, id)
            if mapel:
                session.expunge(mapel)
            return mapel
        except Exception as e:
            logger.error(f"Gagal mengambil mata pelajaran dengan ID {id}: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def create(
        kode: str,
        nama: str,
        durasi_per_sesi: int = 40,
        jam_per_minggu_default: int = 2,
    ) -> MataPelajaran:
        """
        Buat data mata pelajaran baru.

        Args:
            kode: Kode unik mata pelajaran (misal 'MTK').
            nama: Nama lengkap mata pelajaran.
            durasi_per_sesi: Durasi per sesi dalam menit (misal 40 atau 80).
            jam_per_minggu_default: Default jam per minggu per kelas.

        Returns:
            Objek MataPelajaran yang baru dibuat.

        Raises:
            ValueError: Jika validasi gagal.
        """
        if not kode or not kode.strip():
            raise ValueError("Kode mata pelajaran tidak boleh kosong.")
        if not nama or not nama.strip():
            raise ValueError("Nama mata pelajaran tidak boleh kosong.")
        if durasi_per_sesi <= 0:
            raise ValueError("Durasi per sesi harus lebih dari 0 menit.")
        if jam_per_minggu_default <= 0:
            raise ValueError("Jam per minggu default harus lebih dari 0.")

        kode = kode.strip()
        nama = nama.strip()

        session: Session = get_session()
        try:
            # Cek keunikan kode
            existing = session.query(MataPelajaran).filter(MataPelajaran.kode == kode).first()
            if existing:
                raise ValueError(f"Kode mata pelajaran '{kode}' sudah digunakan.")

            mapel_baru = MataPelajaran(
                kode=kode,
                nama=nama,
                durasi_per_sesi=durasi_per_sesi,
                jam_per_minggu_default=jam_per_minggu_default,
            )
            session.add(mapel_baru)
            session.commit()
            session.refresh(mapel_baru)
            session.expunge(mapel_baru)
            logger.info(f"Mata pelajaran baru berhasil dibuat: {mapel_baru}")
            return mapel_baru
        except ValueError:
            session.rollback()
            raise
        except Exception as e:
            session.rollback()
            logger.error(f"Gagal membuat mata pelajaran baru: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def update(
        id: int,
        kode: str,
        nama: str,
        durasi_per_sesi: int,
        jam_per_minggu_default: int,
    ) -> MataPelajaran:
        """
        Perbarui data mata pelajaran.

        Args:
            id: ID mata pelajaran yang akan diperbarui.
            kode: Kode baru mata pelajaran.
            nama: Nama baru mata pelajaran.
            durasi_per_sesi: Durasi per sesi baru dalam menit.
            jam_per_minggu_default: Default jam per minggu baru.

        Returns:
            Objek MataPelajaran yang sudah diperbarui.

        Raises:
            ValueError: Jika mata pelajaran tidak ditemukan atau validasi gagal.
        """
        if not kode or not kode.strip():
            raise ValueError("Kode mata pelajaran tidak boleh kosong.")
        if not nama or not nama.strip():
            raise ValueError("Nama mata pelajaran tidak boleh kosong.")
        if durasi_per_sesi <= 0:
            raise ValueError("Durasi per sesi harus lebih dari 0 menit.")
        if jam_per_minggu_default <= 0:
            raise ValueError("Jam per minggu default harus lebih dari 0.")

        kode = kode.strip()
        nama = nama.strip()

        session: Session = get_session()
        try:
            mapel = session.get(MataPelajaran, id)
            if not mapel:
                raise ValueError(f"Mata pelajaran dengan ID {id} tidak ditemukan.")

            # Cek keunikan kode (jika berubah)
            if mapel.kode != kode:
                existing = session.query(MataPelajaran).filter(MataPelajaran.kode == kode).first()
                if existing:
                    raise ValueError(f"Kode mata pelajaran '{kode}' sudah digunakan.")

            mapel.kode = kode
            mapel.nama = nama
            mapel.durasi_per_sesi = durasi_per_sesi
            mapel.jam_per_minggu_default = jam_per_minggu_default
            session.commit()
            session.refresh(mapel)
            session.expunge(mapel)
            logger.info(f"Mata pelajaran berhasil diperbarui: {mapel}")
            return mapel
        except ValueError:
            session.rollback()
            raise
        except Exception as e:
            session.rollback()
            logger.error(f"Gagal memperbarui mata pelajaran dengan ID {id}: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def delete(id: int) -> bool:
        """
        Hapus data mata pelajaran berdasarkan ID.
        Mata pelajaran yang masih memiliki penugasan tidak bisa dihapus.

        Args:
            id: ID mata pelajaran yang akan dihapus.

        Returns:
            True jika berhasil dihapus.

        Raises:
            ValueError: Jika mata pelajaran tidak ditemukan atau masih memiliki penugasan.
        """
        session: Session = get_session()
        try:
            mapel = session.get(MataPelajaran, id)
            if not mapel:
                raise ValueError(f"Mata pelajaran dengan ID {id} tidak ditemukan.")

            # Cek apakah mapel masih punya penugasan
            jumlah_penugasan = (
                session.query(func.count(Penugasan.id))
                .filter(Penugasan.mapel_id == id)
                .scalar()
            )
            if jumlah_penugasan > 0:
                raise ValueError(
                    f"Mata pelajaran '{mapel.nama}' tidak bisa dihapus karena masih memiliki "
                    f"{jumlah_penugasan} penugasan mengajar."
                )

            session.delete(mapel)
            session.commit()
            logger.info(f"Mata pelajaran berhasil dihapus: ID {id}")
            return True
        except ValueError:
            session.rollback()
            raise
        except Exception as e:
            session.rollback()
            logger.error(f"Gagal menghapus mata pelajaran dengan ID {id}: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def count() -> int:
        """Hitung jumlah total mata pelajaran."""
        session: Session = get_session()
        try:
            return session.query(func.count(MataPelajaran.id)).scalar()
        except Exception as e:
            logger.error(f"Gagal menghitung jumlah mata pelajaran: {e}")
            raise
        finally:
            session.close()
