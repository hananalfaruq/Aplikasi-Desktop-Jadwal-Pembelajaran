"""
Service layer untuk mendeteksi konflik penjadwalan (khusus untuk mode Editor Manual).
"""
from typing import List, Dict, Tuple
from sqlalchemy.orm import Session, joinedload

from jadwal_mapel.database.engine import get_session
from jadwal_mapel.database.models import JadwalItem, KetersediaanGuru, Penugasan

class ConflictResult:
    def __init__(self):
        self.guru_conflicts: List[str] = []
        self.kelas_conflicts: List[str] = []
        self.ketersediaan_conflicts: List[str] = []
        
    @property
    def has_conflict(self) -> bool:
        return len(self.guru_conflicts) > 0 or len(self.kelas_conflicts) > 0 or len(self.ketersediaan_conflicts) > 0


class ConflictService:
    
    @staticmethod
    def check_versi_jadwal(versi_id: int) -> ConflictResult:
        """
        Memeriksa semua item dalam suatu versi jadwal apakah ada yang bentrok.
        (Biasanya dipanggil setelah user melakukan drag-and-drop di Editor manual).
        """
        result = ConflictResult()
        session: Session = get_session()
        try:
            items = session.query(JadwalItem).options(
                joinedload(JadwalItem.penugasan).joinedload(Penugasan.guru),
                joinedload(JadwalItem.penugasan).joinedload(Penugasan.kelas),
                joinedload(JadwalItem.sub_slot)
            ).filter_by(versi_jadwal_id=versi_id).all()
            
            # Map untuk mendeteksi duplikat
            # Struktur: map[sub_slot_id][guru_id/kelas_id] = [JadwalItem, JadwalItem, ...]
            guru_map: Dict[int, Dict[int, List[JadwalItem]]] = {}
            kelas_map: Dict[int, Dict[int, List[JadwalItem]]] = {}
            
            # Fetch semua ketersediaan = False
            unavailable = session.query(KetersediaanGuru).filter_by(tersedia=False).all()
            unavail_set = {(r.guru_id, r.sub_slot_id) for r in unavailable}
            
            for item in items:
                sid = item.sub_slot_id
                gid = item.penugasan.guru_id
                kid = item.penugasan.kelas_id
                
                # Check ketersediaan
                if (gid, sid) in unavail_set:
                    guru_nama = item.penugasan.guru.nama
                    waktu = f"{item.sub_slot.waktu_mulai}-{item.sub_slot.waktu_selesai}"
                    result.ketersediaan_conflicts.append(
                        f"Guru {guru_nama} tidak bersedia mengajar di jam {waktu}."
                    )
                
                # Build maps
                if sid not in guru_map:
                    guru_map[sid] = {}
                if gid not in guru_map[sid]:
                    guru_map[sid][gid] = []
                guru_map[sid][gid].append(item)
                
                if sid not in kelas_map:
                    kelas_map[sid] = {}
                if kid not in kelas_map[sid]:
                    kelas_map[sid][kid] = []
                kelas_map[sid][kid].append(item)
                
            # Evaluasi maps
            for sid, sub_map in guru_map.items():
                for gid, item_list in sub_map.items():
                    if len(item_list) > 1:
                        g_nama = item_list[0].penugasan.guru.nama
                        waktu = f"{item_list[0].sub_slot.waktu_mulai}-{item_list[0].sub_slot.waktu_selesai}"
                        kelas_list = [it.penugasan.kelas.nama for it in item_list]
                        result.guru_conflicts.append(
                            f"Bentrok Guru: {g_nama} mengajar di {len(item_list)} kelas sekaligus ({', '.join(kelas_list)}) pada jam {waktu}."
                        )
                        
            for sid, sub_map in kelas_map.items():
                for kid, item_list in sub_map.items():
                    if len(item_list) > 1:
                        k_nama = item_list[0].penugasan.kelas.nama
                        waktu = f"{item_list[0].sub_slot.waktu_mulai}-{item_list[0].sub_slot.waktu_selesai}"
                        mapel_list = [it.penugasan.mapel.nama for it in item_list]
                        result.kelas_conflicts.append(
                            f"Bentrok Kelas: Kelas {k_nama} menerima {len(item_list)} mata pelajaran sekaligus ({', '.join(mapel_list)}) pada jam {waktu}."
                        )

            return result
        finally:
            session.close()
