"""
Service layer untuk pengelolaan struktur waktu (Hari, BlokWaktu, SubSlot).
"""
import logging
from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from jadwal_mapel.database.engine import get_session
from jadwal_mapel.database.models import Hari, BlokWaktu, SubSlot

logger = logging.getLogger(__name__)


class WaktuService:
    """Service untuk operasi pada struktur waktu harian."""

    @staticmethod
    def get_all_hari() -> list[Hari]:
        """Ambil semua hari, urut berdasarkan urutan."""
        session: Session = get_session()
        try:
            hasil = session.query(Hari).order_by(Hari.urutan).all()
            session.expunge_all()
            return hasil
        except Exception as e:
            logger.error(f"Gagal mengambil data hari: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def get_blok_waktu_by_hari(hari_id: int) -> list[BlokWaktu]:
        """Ambil semua blok waktu untuk hari tertentu, urut berdasarkan urutan."""
        session: Session = get_session()
        try:
            hasil = (
                session.query(BlokWaktu)
                .options(joinedload(BlokWaktu.sub_slot_list))
                .filter(BlokWaktu.hari_id == hari_id)
                .order_by(BlokWaktu.urutan)
                .all()
            )
            session.expunge_all()
            return hasil
        except Exception as e:
            logger.error(f"Gagal mengambil blok waktu untuk hari {hari_id}: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def get_sub_slots_by_hari(hari_id: int) -> list[SubSlot]:
        """Ambil semua sub-slot untuk hari tertentu, urut berdasarkan waktu."""
        session: Session = get_session()
        try:
            hasil = (
                session.query(SubSlot)
                .join(BlokWaktu)
                .filter(BlokWaktu.hari_id == hari_id)
                .order_by(BlokWaktu.urutan, SubSlot.urutan_dalam_blok)
                .all()
            )
            session.expunge_all()
            return hasil
        except Exception as e:
            logger.error(f"Gagal mengambil sub-slot untuk hari {hari_id}: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def get_blok_by_id(blok_id: int) -> Optional[BlokWaktu]:
        """Ambil satu blok waktu berdasarkan ID."""
        session: Session = get_session()
        try:
            blok = session.get(BlokWaktu, blok_id)
            if blok:
                session.expunge(blok)
            return blok
        except Exception as e:
            logger.error(f"Gagal mengambil blok waktu ID {blok_id}: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def create_blok(hari_id: int, urutan: int, tipe: str,
                    durasi_total_menit: int, jumlah_sub_slot: int,
                    label: str = "", waktu_mulai: str = "07:00") -> BlokWaktu:
        """Buat blok waktu baru dan sub-slot-nya (jika tipe PERTEMUAN)."""
        session: Session = get_session()
        try:
            blok = BlokWaktu(
                hari_id=hari_id,
                urutan=urutan,
                tipe=tipe,
                durasi_total_menit=durasi_total_menit,
                jumlah_sub_slot=jumlah_sub_slot if tipe == "PERTEMUAN" else 0,
                label=label or None,
            )
            session.add(blok)
            session.flush()

            # Buat sub-slot jika tipe PERTEMUAN
            if tipe == "PERTEMUAN" and jumlah_sub_slot > 0:
                durasi_per_slot = durasi_total_menit // jumlah_sub_slot
                jam, menit = map(int, waktu_mulai.split(":"))
                for i in range(jumlah_sub_slot):
                    mulai = f"{jam:02d}:{menit:02d}"
                    menit += durasi_per_slot
                    if menit >= 60:
                        jam += menit // 60
                        menit = menit % 60
                    selesai = f"{jam:02d}:{menit:02d}"
                    sub = SubSlot(
                        blok_waktu=blok,
                        urutan_dalam_blok=i + 1,
                        waktu_mulai=mulai,
                        waktu_selesai=selesai,
                        durasi_menit=durasi_per_slot,
                    )
                    session.add(sub)

            session.commit()
            session.refresh(blok)
            session.expunge(blok)
            logger.info(f"Blok waktu baru berhasil dibuat: {blok}")
            return blok
        except Exception as e:
            session.rollback()
            logger.error(f"Gagal membuat blok waktu: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def update_blok(blok_id: int, tipe: str, durasi_total_menit: int,
                    jumlah_sub_slot: int, label: str = "",
                    waktu_mulai: str = "07:00") -> BlokWaktu:
        """Update blok waktu dan regenerasi sub-slot-nya."""
        session: Session = get_session()
        try:
            blok = session.get(BlokWaktu, blok_id)
            if not blok:
                raise ValueError(f"Blok waktu dengan ID {blok_id} tidak ditemukan.")

            # Hapus sub-slot lama
            session.query(SubSlot).filter(SubSlot.blok_waktu_id == blok_id).delete()

            blok.tipe = tipe
            blok.durasi_total_menit = durasi_total_menit
            blok.jumlah_sub_slot = jumlah_sub_slot if tipe == "PERTEMUAN" else 0
            blok.label = label or None

            # Buat ulang sub-slot jika PERTEMUAN
            if tipe == "PERTEMUAN" and jumlah_sub_slot > 0:
                durasi_per_slot = durasi_total_menit // jumlah_sub_slot
                jam, menit = map(int, waktu_mulai.split(":"))
                for i in range(jumlah_sub_slot):
                    mulai = f"{jam:02d}:{menit:02d}"
                    menit += durasi_per_slot
                    if menit >= 60:
                        jam += menit // 60
                        menit = menit % 60
                    selesai = f"{jam:02d}:{menit:02d}"
                    sub = SubSlot(
                        blok_waktu=blok,
                        urutan_dalam_blok=i + 1,
                        waktu_mulai=mulai,
                        waktu_selesai=selesai,
                        durasi_menit=durasi_per_slot,
                    )
                    session.add(sub)

            session.commit()
            session.refresh(blok)
            session.expunge(blok)
            logger.info(f"Blok waktu berhasil diperbarui: {blok}")
            return blok
        except ValueError:
            session.rollback()
            raise
        except Exception as e:
            session.rollback()
            logger.error(f"Gagal memperbarui blok waktu ID {blok_id}: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def delete_blok(blok_id: int) -> bool:
        """Hapus blok waktu beserta sub-slot-nya."""
        session: Session = get_session()
        try:
            blok = session.get(BlokWaktu, blok_id)
            if not blok:
                raise ValueError(f"Blok waktu dengan ID {blok_id} tidak ditemukan.")
            session.delete(blok)
            session.commit()
            logger.info(f"Blok waktu berhasil dihapus: ID {blok_id}")
            return True
        except ValueError:
            session.rollback()
            raise
        except Exception as e:
            session.rollback()
            logger.error(f"Gagal menghapus blok waktu ID {blok_id}: {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def count_sub_slots() -> int:
        """Hitung jumlah total sub-slot di semua hari."""
        session: Session = get_session()
        try:
            return session.query(func.count(SubSlot.id)).scalar()
        except Exception as e:
            logger.error(f"Gagal menghitung jumlah sub-slot: {e}")
            raise
        finally:
            session.close()
