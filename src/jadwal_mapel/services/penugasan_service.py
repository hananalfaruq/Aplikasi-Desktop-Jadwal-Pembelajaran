"""
Service layer untuk operasi CRUD data Penugasan.
Menyediakan operasi CRUD dan validasi jam mengajar guru.
"""
import logging
from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from jadwal_mapel.database.engine import get_session
from jadwal_mapel.database.models import Penugasan, Guru

logger = logging.getLogger(__name__)


class PenugasanService:
    """Operasi bisnis terkait data penugasan."""

    @staticmethod
    def get_all() -> list[Penugasan]:
        """Ambil semua data penugasan beserta relasi (guru, mapel, kelas)."""
        session: Session = get_session()
        try:
            # Eager load related tables to avoid N+1 queries and detached instance errors
            hasil = session.query(Penugasan).options(
                joinedload(Penugasan.guru),
                joinedload(Penugasan.mapel),
                joinedload(Penugasan.kelas)
            ).all()
            session.expunge_all()
            return hasil
        except Exception as e:
            logger.error(f"Gagal mengambil semua data penugasan: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def get_by_id(penugasan_id: int) -> Optional[Penugasan]:
        """Ambil satu penugasan berdasarkan ID."""
        session: Session = get_session()
        try:
            penugasan = session.query(Penugasan).options(
                joinedload(Penugasan.guru),
                joinedload(Penugasan.mapel),
                joinedload(Penugasan.kelas)
            ).filter_by(id=penugasan_id).first()
            
            if penugasan:
                session.expunge_all()
            return penugasan
        except Exception as e:
            logger.error(f"Gagal mengambil penugasan dengan ID {penugasan_id}: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def get_total_jam_guru(guru_id: int, exclude_penugasan_id: Optional[int] = None) -> int:
        """Menghitung total jam mengajar seorang guru, mengabaikan penugasan tertentu jika diedit."""
        session: Session = get_session()
        try:
            query = session.query(func.sum(Penugasan.jam_per_minggu)).filter(Penugasan.guru_id == guru_id)
            if exclude_penugasan_id:
                query = query.filter(Penugasan.id != exclude_penugasan_id)
            
            total = query.scalar()
            return total if total else 0
        finally:
            session.close()

    @staticmethod
    def create(guru_id: int, mapel_id: int, kelas_id: int, jam_per_minggu: int) -> Penugasan:
        """Buat data penugasan baru."""
        if jam_per_minggu <= 0:
            raise ValueError("Jam per minggu harus lebih dari 0.")

        session: Session = get_session()
        try:
            # Cek duplikasi
            existing = session.query(Penugasan).filter_by(
                guru_id=guru_id, mapel_id=mapel_id, kelas_id=kelas_id
            ).first()
            
            if existing:
                raise ValueError("Penugasan untuk guru, mata pelajaran, dan kelas ini sudah ada.")

            # Validasi max jam guru
            guru = session.get(Guru, guru_id)
            if not guru:
                raise ValueError(f"Guru dengan ID {guru_id} tidak ditemukan.")
                
            current_total = PenugasanService.get_total_jam_guru(guru_id)
            if current_total + jam_per_minggu > guru.max_jam_per_minggu:
                raise ValueError(
                    f"Total jam mengajar ({current_total + jam_per_minggu}) melebihi batas "
                    f"maksimal guru '{guru.nama}' ({guru.max_jam_per_minggu} jam)."
                )

            penugasan = Penugasan(
                guru_id=guru_id, 
                mapel_id=mapel_id, 
                kelas_id=kelas_id, 
                jam_per_minggu=jam_per_minggu
            )
            session.add(penugasan)
            session.commit()
            
            # Refresh to get eager loaded relations for UI
            penugasan = session.query(Penugasan).options(
                joinedload(Penugasan.guru),
                joinedload(Penugasan.mapel),
                joinedload(Penugasan.kelas)
            ).filter_by(id=penugasan.id).first()
            session.expunge_all()
            
            logger.info(f"Penugasan baru berhasil dibuat: {penugasan}")
            return penugasan
        except ValueError:
            session.rollback()
            raise
        except Exception as e:
            session.rollback()
            logger.error(f"Gagal membuat penugasan baru: {e}")
            raise ValueError("Gagal menyimpan penugasan karena kesalahan sistem (kemungkinan duplikat kombinasi).")
        finally:
            session.close()

    @staticmethod
    def update(penugasan_id: int, guru_id: int, mapel_id: int, kelas_id: int, jam_per_minggu: int) -> Penugasan:
        """Update data penugasan yang sudah ada."""
        if jam_per_minggu <= 0:
            raise ValueError("Jam per minggu harus lebih dari 0.")

        session: Session = get_session()
        try:
            penugasan = session.get(Penugasan, penugasan_id)
            if not penugasan:
                raise ValueError(f"Penugasan dengan ID {penugasan_id} tidak ditemukan.")

            # Cek duplikasi jika kombinasi diubah
            if penugasan.guru_id != guru_id or penugasan.mapel_id != mapel_id or penugasan.kelas_id != kelas_id:
                existing = session.query(Penugasan).filter_by(
                    guru_id=guru_id, mapel_id=mapel_id, kelas_id=kelas_id
                ).first()
                if existing:
                    raise ValueError("Penugasan untuk guru, mata pelajaran, dan kelas ini sudah ada.")

            # Validasi max jam guru
            guru = session.get(Guru, guru_id)
            if not guru:
                raise ValueError(f"Guru dengan ID {guru_id} tidak ditemukan.")
                
            current_total = PenugasanService.get_total_jam_guru(guru_id, exclude_penugasan_id=penugasan_id)
            if current_total + jam_per_minggu > guru.max_jam_per_minggu:
                raise ValueError(
                    f"Total jam mengajar ({current_total + jam_per_minggu}) melebihi batas "
                    f"maksimal guru '{guru.nama}' ({guru.max_jam_per_minggu} jam)."
                )

            penugasan.guru_id = guru_id
            penugasan.mapel_id = mapel_id
            penugasan.kelas_id = kelas_id
            penugasan.jam_per_minggu = jam_per_minggu
            
            session.commit()
            
            # Refresh to get eager loaded relations for UI
            penugasan = session.query(Penugasan).options(
                joinedload(Penugasan.guru),
                joinedload(Penugasan.mapel),
                joinedload(Penugasan.kelas)
            ).filter_by(id=penugasan.id).first()
            session.expunge_all()
            
            logger.info(f"Penugasan berhasil diperbarui: {penugasan}")
            return penugasan
        except ValueError:
            session.rollback()
            raise
        except Exception as e:
            session.rollback()
            logger.error(f"Gagal memperbarui penugasan dengan ID {penugasan_id}: {e}")
            raise ValueError("Gagal memperbarui penugasan karena kesalahan sistem.")
        finally:
            session.close()

    @staticmethod
    def delete(penugasan_id: int) -> bool:
        """Hapus data penugasan berdasarkan ID."""
        session: Session = get_session()
        try:
            penugasan = session.get(Penugasan, penugasan_id)
            if not penugasan:
                raise ValueError(f"Penugasan dengan ID {penugasan_id} tidak ditemukan.")

            session.delete(penugasan)
            session.commit()
            logger.info(f"Penugasan berhasil dihapus: ID {penugasan_id}")
            return True
        except Exception as e:
            session.rollback()
            logger.error(f"Gagal menghapus penugasan dengan ID {penugasan_id}: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def count() -> int:
        """Hitung jumlah total penugasan."""
        session: Session = get_session()
        try:
            return session.query(func.count(Penugasan.id)).scalar()
        except Exception as e:
            logger.error(f"Gagal menghitung jumlah penugasan: {e}")
            raise
        finally:
            session.close()
