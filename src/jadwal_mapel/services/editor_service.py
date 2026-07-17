"""
Service layer untuk membantu Editor Jadwal Visual.
"""
import logging
from typing import Dict, List, Any, Optional

from sqlalchemy.orm import Session, joinedload

from jadwal_mapel.database.engine import get_session
from jadwal_mapel.database.models import VersiJadwal, JadwalItem, Penugasan, Kelas, Guru

logger = logging.getLogger(__name__)


class EditorService:
    """Service untuk mengambil dan memanipulasi data untuk Editor Visual."""

    @staticmethod
    def get_all_versi() -> List[VersiJadwal]:
        """Ambil semua versi jadwal yang ada."""
        session: Session = get_session()
        try:
            versi = session.query(VersiJadwal).order_by(VersiJadwal.created_at.desc()).all()
            session.expunge_all()
            return versi
        finally:
            session.close()

    @staticmethod
    def get_jadwal_grid(versi_id: int, target_tipe: str, target_id: int) -> Dict[int, List[JadwalItem]]:
        """
        Ambil jadwal dan kelompokkan berdasarkan sub_slot_id.
        - target_tipe: 'KELAS' atau 'GURU'
        - target_id: ID dari kelas atau guru yang difilter.
        
        Returns:
            Dict: { sub_slot_id: [JadwalItem, ...] }
        """
        session: Session = get_session()
        try:
            query = session.query(JadwalItem).options(
                joinedload(JadwalItem.penugasan).joinedload(Penugasan.guru),
                joinedload(JadwalItem.penugasan).joinedload(Penugasan.kelas),
                joinedload(JadwalItem.penugasan).joinedload(Penugasan.mapel),
                joinedload(JadwalItem.sub_slot)
            ).filter(JadwalItem.versi_jadwal_id == versi_id)
            
            if target_tipe == "KELAS":
                query = query.join(Penugasan).filter(Penugasan.kelas_id == target_id)
            elif target_tipe == "GURU":
                query = query.join(Penugasan).filter(Penugasan.guru_id == target_id)
                
            items = query.all()
            
            grid_data = {}
            for item in items:
                sid = item.sub_slot_id
                if sid not in grid_data:
                    grid_data[sid] = []
                grid_data[sid].append(item)
                
            session.expunge_all()
            return grid_data
        finally:
            session.close()

    @staticmethod
    def move_jadwal(item_id: int, new_sub_slot_id: int) -> bool:
        """Pindahkan jadwal ke sub_slot baru."""
        session: Session = get_session()
        try:
            item = session.get(JadwalItem, item_id)
            if not item:
                raise ValueError("JadwalItem tidak ditemukan.")
                
            item.sub_slot_id = new_sub_slot_id
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            logger.error(f"Gagal memindah jadwal {item_id}: {e}")
            raise ValueError(f"Gagal memindah jadwal: {str(e)}")
        finally:
            session.close()

    @staticmethod
    def delete_jadwal_item(item_id: int) -> bool:
        """Hapus satu kotak jadwal tertentu (opsional)."""
        session: Session = get_session()
        try:
            item = session.get(JadwalItem, item_id)
            if not item:
                return False
            session.delete(item)
            session.commit()
            return True
        finally:
            session.close()
