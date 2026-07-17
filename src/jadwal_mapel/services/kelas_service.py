"""
Service layer untuk pengelolaan data Kelas.
Menyediakan operasi CRUD dan validasi bisnis.
"""
import logging
from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from jadwal_mapel.database.engine import get_session
from jadwal_mapel.database.models import Kelas, Penugasan

logger = logging.getLogger(__name__)


class KelasService:
    """Service untuk operasi CRUD dan logika bisnis data kelas."""

    @staticmethod
    def get_all() -> list[Kelas]:
        """Ambil semua data kelas, diurutkan berdasarkan tingkat lalu kode."""
        session: Session = get_session()
        try:
            hasil = (
                session.query(Kelas)
                .order_by(Kelas.tingkat, Kelas.kode)
                .all()
            )
            session.expunge_all()
            return hasil
        except Exception as e:
            logger.error(f"Gagal mengambil semua data kelas: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def get_by_id(id: int) -> Optional[Kelas]:
        """
        Ambil data kelas berdasarkan ID.

        Args:
            id: ID kelas yang dicari.

        Returns:
            Objek Kelas jika ditemukan, None jika tidak ada.
        """
        session: Session = get_session()
        try:
            kelas = session.get(Kelas, id)
            if kelas:
                session.expunge(kelas)
            return kelas
        except Exception as e:
            logger.error(f"Gagal mengambil kelas dengan ID {id}: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def create(kode: str, nama: str, tingkat: str) -> Kelas:
        """
        Buat data kelas baru.

        Args:
            kode: Kode unik kelas (misal '7A').
            nama: Nama kelas (misal 'Kelas 7A').
            tingkat: Tingkat kelas (7/8/9/10/11/12).

        Returns:
            Objek Kelas yang baru dibuat.

        Raises:
            ValueError: Jika validasi gagal.
        """
        if not kode or not kode.strip():
            raise ValueError("Kode kelas tidak boleh kosong.")
        if not nama or not nama.strip():
            raise ValueError("Nama kelas tidak boleh kosong.")
        if not tingkat or not tingkat.strip():
            raise ValueError("Tingkat kelas tidak boleh kosong.")

        kode = kode.strip()
        nama = nama.strip()
        tingkat = tingkat.strip()

        session: Session = get_session()
        try:
            # Cek keunikan kode
            existing = session.query(Kelas).filter(Kelas.kode == kode).first()
            if existing:
                raise ValueError(f"Kode kelas '{kode}' sudah digunakan.")

            kelas_baru = Kelas(
                kode=kode,
                nama=nama,
                tingkat=tingkat,
            )
            session.add(kelas_baru)
            session.commit()
            session.refresh(kelas_baru)
            session.expunge(kelas_baru)
            logger.info(f"Kelas baru berhasil dibuat: {kelas_baru}")
            return kelas_baru
        except ValueError:
            session.rollback()
            raise
        except Exception as e:
            session.rollback()
            logger.error(f"Gagal membuat kelas baru: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def update(id: int, kode: str, nama: str, tingkat: str) -> Kelas:
        """
        Perbarui data kelas.

        Args:
            id: ID kelas yang akan diperbarui.
            kode: Kode baru kelas.
            nama: Nama baru kelas.
            tingkat: Tingkat baru kelas.

        Returns:
            Objek Kelas yang sudah diperbarui.

        Raises:
            ValueError: Jika kelas tidak ditemukan atau validasi gagal.
        """
        if not kode or not kode.strip():
            raise ValueError("Kode kelas tidak boleh kosong.")
        if not nama or not nama.strip():
            raise ValueError("Nama kelas tidak boleh kosong.")
        if not tingkat or not tingkat.strip():
            raise ValueError("Tingkat kelas tidak boleh kosong.")

        kode = kode.strip()
        nama = nama.strip()
        tingkat = tingkat.strip()

        session: Session = get_session()
        try:
            kelas = session.get(Kelas, id)
            if not kelas:
                raise ValueError(f"Kelas dengan ID {id} tidak ditemukan.")

            # Cek keunikan kode (jika berubah)
            if kelas.kode != kode:
                existing = session.query(Kelas).filter(Kelas.kode == kode).first()
                if existing:
                    raise ValueError(f"Kode kelas '{kode}' sudah digunakan.")

            kelas.kode = kode
            kelas.nama = nama
            kelas.tingkat = tingkat
            session.commit()
            session.refresh(kelas)
            session.expunge(kelas)
            logger.info(f"Kelas berhasil diperbarui: {kelas}")
            return kelas
        except ValueError:
            session.rollback()
            raise
        except Exception as e:
            session.rollback()
            logger.error(f"Gagal memperbarui kelas dengan ID {id}: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def delete(id: int) -> bool:
        """
        Hapus data kelas berdasarkan ID.
        Kelas yang masih memiliki penugasan tidak bisa dihapus.

        Args:
            id: ID kelas yang akan dihapus.

        Returns:
            True jika berhasil dihapus.

        Raises:
            ValueError: Jika kelas tidak ditemukan atau masih memiliki penugasan.
        """
        session: Session = get_session()
        try:
            kelas = session.get(Kelas, id)
            if not kelas:
                raise ValueError(f"Kelas dengan ID {id} tidak ditemukan.")

            # Cek apakah kelas masih punya penugasan
            jumlah_penugasan = (
                session.query(func.count(Penugasan.id))
                .filter(Penugasan.kelas_id == id)
                .scalar()
            )
            if jumlah_penugasan > 0:
                raise ValueError(
                    f"Kelas '{kelas.nama}' tidak bisa dihapus karena masih memiliki "
                    f"{jumlah_penugasan} penugasan mengajar."
                )

            session.delete(kelas)
            session.commit()
            logger.info(f"Kelas berhasil dihapus: ID {id}")
            return True
        except ValueError:
            session.rollback()
            raise
        except Exception as e:
            session.rollback()
            logger.error(f"Gagal menghapus kelas dengan ID {id}: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def count() -> int:
        """Hitung jumlah total kelas."""
        session: Session = get_session()
        try:
            return session.query(func.count(Kelas.id)).scalar()
        except Exception as e:
            logger.error(f"Gagal menghitung jumlah kelas: {e}")
            raise
        finally:
            session.close()
