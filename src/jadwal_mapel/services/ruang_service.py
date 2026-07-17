"""
Service layer untuk operasi CRUD data ruang.
Menyediakan operasi CRUD dan validasi bisnis.
"""
import logging
from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from jadwal_mapel.database.engine import get_session
from jadwal_mapel.database.models import Ruang

logger = logging.getLogger(__name__)


class RuangService:
    """Service untuk operasi CRUD dan logika bisnis data ruang."""

    @staticmethod
    def get_all() -> list[Ruang]:
        """Ambil semua data ruang, diurutkan berdasarkan kode."""
        session: Session = get_session()
        try:
            hasil = session.query(Ruang).order_by(Ruang.kode).all()
            session.expunge_all()
            return hasil
        except Exception as e:
            logger.error(f"Gagal mengambil semua data ruang: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def get_by_id(ruang_id: int) -> Optional[Ruang]:
        """Ambil data ruang berdasarkan ID."""
        session: Session = get_session()
        try:
            ruang = session.get(Ruang, ruang_id)
            if ruang:
                session.expunge(ruang)
            return ruang
        except Exception as e:
            logger.error(f"Gagal mengambil ruang dengan ID {ruang_id}: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def create(kode: str, nama: str, kapasitas: int = 40, aktif: bool = True) -> Ruang:
        """Buat data ruang baru."""
        if not kode or not kode.strip():
            raise ValueError("Kode ruang tidak boleh kosong.")
        if not nama or not nama.strip():
            raise ValueError("Nama ruang tidak boleh kosong.")

        kode = kode.strip()
        nama = nama.strip()

        session: Session = get_session()
        try:
            existing = session.query(Ruang).filter(Ruang.kode == kode).first()
            if existing:
                raise ValueError(f"Kode ruang '{kode}' sudah digunakan.")

            ruang = Ruang(kode=kode, nama=nama, kapasitas=kapasitas, aktif=aktif)
            session.add(ruang)
            session.commit()
            session.refresh(ruang)
            session.expunge(ruang)
            logger.info(f"Ruang baru berhasil dibuat: {ruang}")
            return ruang
        except ValueError:
            session.rollback()
            raise
        except Exception as e:
            session.rollback()
            logger.error(f"Gagal membuat ruang baru: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def update(ruang_id: int, kode: str, nama: str,
               kapasitas: int, aktif: bool) -> Ruang:
        """Perbarui data ruang."""
        if not kode or not kode.strip():
            raise ValueError("Kode ruang tidak boleh kosong.")
        if not nama or not nama.strip():
            raise ValueError("Nama ruang tidak boleh kosong.")

        kode = kode.strip()
        nama = nama.strip()

        session: Session = get_session()
        try:
            ruang = session.get(Ruang, ruang_id)
            if not ruang:
                raise ValueError(f"Ruang dengan ID {ruang_id} tidak ditemukan.")

            if ruang.kode != kode:
                existing = session.query(Ruang).filter(Ruang.kode == kode).first()
                if existing:
                    raise ValueError(f"Kode ruang '{kode}' sudah digunakan.")

            ruang.kode = kode
            ruang.nama = nama
            ruang.kapasitas = kapasitas
            ruang.aktif = aktif
            session.commit()
            session.refresh(ruang)
            session.expunge(ruang)
            logger.info(f"Ruang berhasil diperbarui: {ruang}")
            return ruang
        except ValueError:
            session.rollback()
            raise
        except Exception as e:
            session.rollback()
            logger.error(f"Gagal memperbarui ruang dengan ID {ruang_id}: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def delete(ruang_id: int) -> bool:
        """Hapus data ruang berdasarkan ID."""
        session: Session = get_session()
        try:
            ruang = session.get(Ruang, ruang_id)
            if not ruang:
                raise ValueError(f"Ruang dengan ID {ruang_id} tidak ditemukan.")

            session.delete(ruang)
            session.commit()
            logger.info(f"Ruang berhasil dihapus: ID {ruang_id}")
            return True
        except ValueError:
            session.rollback()
            raise
        except Exception as e:
            session.rollback()
            logger.error(f"Gagal menghapus ruang dengan ID {ruang_id}: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def count() -> int:
        """Hitung jumlah total ruang."""
        session: Session = get_session()
        try:
            return session.query(func.count(Ruang.id)).scalar()
        except Exception as e:
            logger.error(f"Gagal menghitung jumlah ruang: {e}")
            raise
        finally:
            session.close()
