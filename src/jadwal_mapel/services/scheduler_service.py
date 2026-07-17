"""
Service layer untuk algoritma penjadwalan menggunakan Google OR-Tools.
"""
import logging
import time
from typing import Dict, List, Tuple, Optional
from datetime import datetime

from ortools.sat.python import cp_model
from sqlalchemy.orm import Session, joinedload

from jadwal_mapel.database.engine import get_session
from jadwal_mapel.database.models import (
    Penugasan, SubSlot, KetersediaanGuru, Guru, Kelas, 
    VersiJadwal, JadwalItem
)

logger = logging.getLogger(__name__)


class SchedulerResult:
    def __init__(self, status: int, message: str, elapsed_time: float, versi_id: Optional[int] = None):
        self.status = status  # cp_model status code (OPTIMAL, FEASIBLE, INFEASIBLE, dll)
        self.message = message
        self.elapsed_time = elapsed_time
        self.versi_id = versi_id
        
    @property
    def is_success(self):
        return self.status in [cp_model.OPTIMAL, cp_model.FEASIBLE]


class SchedulerService:
    """Inti mesin penjadwalan (CP-SAT Solver)."""

    @staticmethod
    def generate_jadwal(nama_versi: str = "Jadwal Otomatis", time_limit_seconds: float = 60.0) -> SchedulerResult:
        """
        Menjalankan algoritma CP-SAT untuk membuat jadwal.
        Jika berhasil, akan membuat versi jadwal baru dan menyimpannya ke database.
        """
        start_time = time.time()
        session: Session = get_session()
        try:
            # 1. Fetch All Required Data
            # Ambil semua penugasan
            penugasan_list = session.query(Penugasan).all()
            if not penugasan_list:
                return SchedulerResult(cp_model.UNKNOWN, "Tidak ada data penugasan untuk dijadwalkan.", 0)

            # Ambil semua sub-slot
            sub_slot_list = session.query(SubSlot).all()
            if not sub_slot_list:
                return SchedulerResult(cp_model.UNKNOWN, "Struktur waktu (sub-slot) belum dikonfigurasi.", 0)
                
            # Kumpulkan ID yang unik
            guru_ids = {p.guru_id for p in penugasan_list}
            kelas_ids = {p.kelas_id for p in penugasan_list}
            
            # Ambil ketersediaan guru HANYA yang = False (tidak tersedia)
            unavailable_slots_by_guru = {}
            for g_id in guru_ids:
                records = session.query(KetersediaanGuru).filter_by(guru_id=g_id, tersedia=False).all()
                unavailable_slots_by_guru[g_id] = {r.sub_slot_id for r in records}

            # 2. Inisialisasi Model
            model = cp_model.CpModel()
            
            # Variabel Keputusan:
            # x[p_id, s_id] = 1 jika penugasan p ditempatkan di sub_slot s
            x = {}
            for p in penugasan_list:
                unavailable_for_this_guru = unavailable_slots_by_guru.get(p.guru_id, set())
                for s in sub_slot_list:
                    # Buat variabel. 
                    # Jika guru tidak tersedia di slot ini, kita bisa force ke 0 untuk memperkecil domain,
                    # ATAU buat variabel dan letakkan di hard constraints. Di sini kita force domain.
                    if s.id in unavailable_for_this_guru:
                        x[(p.id, s.id)] = model.NewIntVar(0, 0, f'x_{p.id}_{s.id}_UNAVAILABLE')
                    else:
                        x[(p.id, s.id)] = model.NewBoolVar(f'x_{p.id}_{s.id}')
            
            # 3. Hard Constraints
            
            # Constraint A: Jam Mengajar per Minggu harus terpenuhi
            for p in penugasan_list:
                model.Add(sum(x[(p.id, s.id)] for s in sub_slot_list) == p.jam_per_minggu)
                
            # Constraint B: Tidak Bentrok Guru (maks 1 penugasan per guru per sub-slot)
            for g_id in guru_ids:
                penugasan_guru = [p for p in penugasan_list if p.guru_id == g_id]
                for s in sub_slot_list:
                    model.Add(sum(x[(p.id, s.id)] for p in penugasan_guru) <= 1)
                    
            # Constraint C: Tidak Bentrok Kelas (maks 1 penugasan per kelas per sub-slot)
            for k_id in kelas_ids:
                penugasan_kelas = [p for p in penugasan_list if p.kelas_id == k_id]
                for s in sub_slot_list:
                    model.Add(sum(x[(p.id, s.id)] for p in penugasan_kelas) <= 1)
                    
            # (Optional Soft Constraints: Distribusi merata dsb bisa ditambahkan di sini nantinya)
            
            # 4. Selesaikan Model
            solver = cp_model.CpSolver()
            solver.parameters.max_time_in_seconds = time_limit_seconds
            
            logger.info("Mulai menjalankan OR-Tools CP-SAT Solver...")
            status = solver.Solve(model)
            
            elapsed_time = time.time() - start_time
            
            if status in [cp_model.OPTIMAL, cp_model.FEASIBLE]:
                # Sukses!
                msg = f"Berhasil membuat jadwal dalam {elapsed_time:.2f} detik."
                
                # Simpan Hasil
                from jadwal_mapel.services.pengaturan_service import PengaturanService
                # Buat Versi Jadwal
                versi = VersiJadwal(
                    nama=nama_versi,
                    semester=PengaturanService.get("semester"),
                    tahun_ajaran=PengaturanService.get("tahun_ajaran"),
                    is_final=False
                )
                session.add(versi)
                session.flush() # Untuk dapatkan versi.id
                
                # Insert Jadwal Item
                items_to_insert = []
                for p in penugasan_list:
                    for s in sub_slot_list:
                        if solver.Value(x[(p.id, s.id)]) == 1:
                            items_to_insert.append(JadwalItem(
                                versi_jadwal_id=versi.id,
                                penugasan_id=p.id,
                                sub_slot_id=s.id
                            ))
                            
                session.add_all(items_to_insert)
                session.commit()
                
                return SchedulerResult(status, msg, elapsed_time, versi.id)
                
            elif status == cp_model.INFEASIBLE:
                # Gagal karena tidak ada kombinasi yang memungkinkan
                msg = "Tidak ditemukan solusi penjadwalan. Konfigurasi tidak memungkinkan (INFEASIBLE). " \
                      "Cek kembali ketersediaan guru atau jam mengajar yang mungkin berlebih."
                return SchedulerResult(status, msg, elapsed_time)
            else:
                msg = f"Solver berhenti dengan status: {solver.StatusName(status)}. Kemungkinan kehabisan waktu (TIMEOUT)."
                return SchedulerResult(status, msg, elapsed_time)

        except Exception as e:
            logger.error(f"Error saat generate jadwal: {e}")
            return SchedulerResult(cp_model.UNKNOWN, f"Error internal: {str(e)}", time.time() - start_time)
        finally:
            session.close()
