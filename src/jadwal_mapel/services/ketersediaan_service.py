"""
Service layer untuk operasi CRUD Ketersediaan Guru.
Menyimpan data jika seorang guru tidak bisa mengajar pada jam tertentu.
"""
import logging
from typing import Dict, List

from sqlalchemy.orm import Session, joinedload

from jadwal_mapel.database.engine import get_session
from jadwal_mapel.database.models import KetersediaanGuru, SubSlot, Hari

logger = logging.getLogger(__name__)


class KetersediaanService:
    """Operasi bisnis terkait data ketersediaan guru."""

    @staticmethod
    def get_by_guru(guru_id: int) -> Dict[int, bool]:
        """
        Mengambil ketersediaan guru sebagai dictionary:
        { sub_slot_id: boolean_tersedia }
        Guru yang tidak memiliki entri di tabel KetersediaanGuru dianggap tersedia di semua slot.
        """
        session: Session = get_session()
        try:
            records = session.query(KetersediaanGuru).filter_by(guru_id=guru_id).all()
            
            # Jika ada record, kembalikan sesuai record (false berarti tidak tersedia, true berarti tersedia)
            # Default state di UI adalah dicentang (Tersedia), jadi kita hanya peduli yang Tidak Tersedia.
            return {r.sub_slot_id: r.tersedia for r in records}
        except Exception as e:
            logger.error(f"Gagal mengambil ketersediaan guru {guru_id}: {e}")
            return {}
        finally:
            session.close()

    @staticmethod
    def save_ketersediaan(guru_id: int, tidak_tersedia_sub_slot_ids: List[int]) -> None:
        """
        Menyimpan data ketidak-tersediaan guru.
        Kita hanya akan menyimpan entri dengan tersedia = False untuk menghemat space DB.
        Semua sub_slot_id yang TIDAK ada di list berarti tersedia = True (dihapus dari DB).
        """
        session: Session = get_session()
        try:
            # Hapus semua record lama untuk guru ini
            session.query(KetersediaanGuru).filter_by(guru_id=guru_id).delete()
            
            # Masukkan record baru HANYA untuk yang TIDAK TERSEDIA
            for sub_slot_id in tidak_tersedia_sub_slot_ids:
                record = KetersediaanGuru(
                    guru_id=guru_id,
                    sub_slot_id=sub_slot_id,
                    tersedia=False
                )
                session.add(record)
                
            session.commit()
            logger.info(f"Ketersediaan guru ID {guru_id} berhasil diperbarui.")
        except Exception as e:
            session.rollback()
            logger.error(f"Gagal menyimpan ketersediaan guru {guru_id}: {e}")
            raise ValueError(f"Gagal menyimpan ketersediaan: {e}")
        finally:
            session.close()

    @staticmethod
    def get_struktur_waktu() -> list[Hari]:
        """
        Mengambil semua hari beserta blok waktu dan sub_slot.
        Digunakan untuk membangun UI Grid Checkbox.
        """
        from jadwal_mapel.database.models import BlokWaktu
        session: Session = get_session()
        try:
            # Eager load hierarki waktu
            hari_list = session.query(Hari).options(
                joinedload(Hari.blok_waktu_list).joinedload(BlokWaktu.sub_slot_list)
            ).order_by(Hari.urutan).all()
            session.expunge_all()
            return hari_list
        except Exception as e:
            logger.error(f"Gagal mengambil struktur waktu: {e}")
            return []
        finally:
            session.close()
