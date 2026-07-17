"""
Service layer untuk operasi CRUD data guru.
Menyediakan operasi CRUD dan validasi bisnis.
"""
import logging
from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from jadwal_mapel.database.engine import get_session
from jadwal_mapel.database.models import Guru, Penugasan

logger = logging.getLogger(__name__)


class GuruService:
    """Operasi bisnis terkait data guru."""

    @staticmethod
    def get_all() -> list[Guru]:
        """Ambil semua data guru, urut berdasarkan nama."""
        session: Session = get_session()
        try:
            hasil = session.query(Guru).order_by(Guru.nama).all()
            session.expunge_all()
            return hasil
        except Exception as e:
            logger.error(f"Gagal mengambil semua data guru: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def get_by_id(guru_id: int) -> Optional[Guru]:
        """Ambil satu guru berdasarkan ID."""
        session: Session = get_session()
        try:
            guru = session.get(Guru, guru_id)
            if guru:
                session.expunge(guru)
            return guru
        except Exception as e:
            logger.error(f"Gagal mengambil guru dengan ID {guru_id}: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def create(kode: str, nama: str, max_jam_per_minggu: int = 24) -> Guru:
        """Buat data guru baru."""
        if not kode or not kode.strip():
            raise ValueError("Kode guru tidak boleh kosong.")
        if not nama or not nama.strip():
            raise ValueError("Nama guru tidak boleh kosong.")

        kode = kode.strip()
        nama = nama.strip()

        session: Session = get_session()
        try:
            existing = session.query(Guru).filter(Guru.kode == kode).first()
            if existing:
                raise ValueError(f"Kode guru '{kode}' sudah digunakan.")

            guru = Guru(kode=kode, nama=nama, max_jam_per_minggu=max_jam_per_minggu)
            session.add(guru)
            session.commit()
            session.refresh(guru)
            session.expunge(guru)
            logger.info(f"Guru baru berhasil dibuat: {guru}")
            return guru
        except ValueError:
            session.rollback()
            raise
        except Exception as e:
            session.rollback()
            logger.error(f"Gagal membuat guru baru: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def update(guru_id: int, kode: str, nama: str, max_jam_per_minggu: int) -> Guru:
        """Update data guru yang sudah ada."""
        if not kode or not kode.strip():
            raise ValueError("Kode guru tidak boleh kosong.")
        if not nama or not nama.strip():
            raise ValueError("Nama guru tidak boleh kosong.")

        kode = kode.strip()
        nama = nama.strip()

        session: Session = get_session()
        try:
            guru = session.get(Guru, guru_id)
            if guru is None:
                raise ValueError(f"Guru dengan ID {guru_id} tidak ditemukan.")

            if guru.kode != kode:
                existing = session.query(Guru).filter(Guru.kode == kode).first()
                if existing:
                    raise ValueError(f"Kode guru '{kode}' sudah digunakan.")

            guru.kode = kode
            guru.nama = nama
            guru.max_jam_per_minggu = max_jam_per_minggu
            session.commit()
            session.refresh(guru)
            session.expunge(guru)
            logger.info(f"Guru berhasil diperbarui: {guru}")
            return guru
        except ValueError:
            session.rollback()
            raise
        except Exception as e:
            session.rollback()
            logger.error(f"Gagal memperbarui guru dengan ID {guru_id}: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def delete(guru_id: int) -> bool:
        """Hapus data guru berdasarkan ID."""
        session: Session = get_session()
        try:
            guru = session.get(Guru, guru_id)
            if guru is None:
                raise ValueError(f"Guru dengan ID {guru_id} tidak ditemukan.")

            jumlah_penugasan = (
                session.query(func.count(Penugasan.id))
                .filter(Penugasan.guru_id == guru_id)
                .scalar()
            )
            if jumlah_penugasan > 0:
                raise ValueError(
                    f"Guru '{guru.nama}' tidak bisa dihapus karena masih memiliki "
                    f"{jumlah_penugasan} penugasan mengajar."
                )

            session.delete(guru)
            session.commit()
            logger.info(f"Guru berhasil dihapus: ID {guru_id}")
            return True
        except ValueError:
            session.rollback()
            raise
        except Exception as e:
            session.rollback()
            logger.error(f"Gagal menghapus guru dengan ID {guru_id}: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def count() -> int:
        """Hitung jumlah total guru."""
        session: Session = get_session()
        try:
            return session.query(func.count(Guru.id)).scalar()
        except Exception as e:
            logger.error(f"Gagal menghitung jumlah guru: {e}")
            raise
        finally:
            session.close()
