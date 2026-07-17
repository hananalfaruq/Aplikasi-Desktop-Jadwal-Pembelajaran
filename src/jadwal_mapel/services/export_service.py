"""
Service layer untuk mengekspor jadwal ke format PDF dan Excel.
"""
import logging
import os
from typing import Dict, List, Any

from sqlalchemy.orm import Session, joinedload
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from jadwal_mapel.database.engine import get_session
from jadwal_mapel.database.models import VersiJadwal, JadwalItem, Penugasan, Kelas, Hari
from jadwal_mapel.services.ketersediaan_service import KetersediaanService
from jadwal_mapel.services.pengaturan_service import PengaturanService

logger = logging.getLogger(__name__)


class ExportService:
    """Service untuk mengekspor jadwal ke format eksternal."""

    @staticmethod
    def _get_jadwal_data(versi_id: int) -> tuple:
        """Helper untuk mengambil struktur data jadwal."""
        session: Session = get_session()
        try:
            # Ambil struktur waktu
            struktur_hari = KetersediaanService.get_struktur_waktu()
            
            # Ambil semua kelas
            list_kelas = session.query(Kelas).order_by(Kelas.tingkat, Kelas.nama).all()
            
            # Ambil jadwal
            items = session.query(JadwalItem).options(
                joinedload(JadwalItem.penugasan).joinedload(Penugasan.guru),
                joinedload(JadwalItem.penugasan).joinedload(Penugasan.mapel),
                joinedload(JadwalItem.penugasan).joinedload(Penugasan.kelas),
                joinedload(JadwalItem.sub_slot)
            ).filter_by(versi_jadwal_id=versi_id).all()
            
            # Map: { kelas_id: { sub_slot_id: JadwalItem } }
            jadwal_map = {}
            for k in list_kelas:
                jadwal_map[k.id] = {}
                
            for item in items:
                kid = item.penugasan.kelas_id
                sid = item.sub_slot_id
                if kid in jadwal_map:
                    # Kalau bentrok (2 item 1 slot 1 kelas), kita ambil yang terakhir saja untuk visual simpel
                    # atau gabung teksnya. Kita asumsikan jadwal sudah bebas bentrok.
                    jadwal_map[kid][sid] = item
                    
            session.expunge_all()
            return struktur_hari, list_kelas, jadwal_map
        finally:
            session.close()

    @staticmethod
    def export_to_excel(versi_id: int, filepath: str) -> bool:
        """Mengekspor jadwal ke format Excel (.xlsx). Tiap sheet adalah 1 kelas."""
        try:
            struktur_hari, list_kelas, jadwal_map = ExportService._get_jadwal_data(versi_id)
            
            wb = openpyxl.Workbook()
            # Hapus default sheet
            wb.remove(wb.active)
            
            thin_border = Border(left=Side(style='thin'), right=Side(style='thin'),
                                 top=Side(style='thin'), bottom=Side(style='thin'))
                                 
            header_fill = PatternFill(start_color="45475A", end_color="45475A", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF")
            
            for kelas in list_kelas:
                ws = wb.create_sheet(title=f"Kelas {kelas.nama}")
                
                # Title
                ws.merge_cells('A1:G1')
                ws['A1'] = f"Jadwal Pelajaran Kelas {kelas.nama}"
                ws['A1'].font = Font(bold=True, size=14)
                ws['A1'].alignment = Alignment(horizontal="center")
                
                # Headers
                headers = ["Waktu"] + [h.nama for h in struktur_hari]
                for col, header in enumerate(headers, start=1):
                    cell = ws.cell(row=3, column=col)
                    cell.value = header
                    cell.fill = header_fill
                    cell.font = header_font
                    cell.alignment = Alignment(horizontal="center", vertical="center")
                    cell.border = thin_border
                    
                # Kolom Waktu width
                ws.column_dimensions['A'].width = 15
                
                # Tentukan max rows
                max_rows = 0
                for h in struktur_hari:
                    count = sum(1 for b in h.blok_waktu_list for s in b.sub_slot_list)
                    max_rows = max(max_rows, count)
                    
                # Build rows (per sub slot index)
                # Waktu (misal 07:30-08:10) diambil dari hari pertama yang punya sub-slot di row tsb
                # Jika beda tiap hari, format jadi rumit. Kita asumsikan Senin sebagai acuan waktu.
                acuan_hari = struktur_hari[0] if struktur_hari else None
                acuan_slots = []
                if acuan_hari:
                    for b in acuan_hari.blok_waktu_list:
                        for s in b.sub_slot_list:
                            acuan_slots.append(s)
                            
                for row_idx in range(max_rows):
                    excel_row = row_idx + 4
                    
                    # Isi kolom waktu
                    if row_idx < len(acuan_slots):
                        s = acuan_slots[row_idx]
                        ws.cell(row=excel_row, column=1, value=f"{s.waktu_mulai} - {s.waktu_selesai}").alignment = Alignment(horizontal="center")
                    
                    # Border waktu
                    ws.cell(row=excel_row, column=1).border = thin_border
                    
                    for col_idx, hari in enumerate(struktur_hari, start=2):
                        # Ambil slot hari ini di row_idx
                        hari_slots = []
                        for b in hari.blok_waktu_list:
                            for s in b.sub_slot_list:
                                hari_slots.append(s)
                                
                        cell = ws.cell(row=excel_row, column=col_idx)
                        cell.border = thin_border
                        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                        ws.column_dimensions[openpyxl.utils.get_column_letter(col_idx)].width = 20
                        
                        if row_idx < len(hari_slots):
                            s_id = hari_slots[row_idx].id
                            item = jadwal_map[kelas.id].get(s_id)
                            if item:
                                cell.value = f"{item.penugasan.mapel.nama}\n({item.penugasan.guru.kode})"
                            else:
                                cell.value = "-"
                        else:
                            cell.value = ""
                            cell.fill = PatternFill(start_color="D3D3D3", end_color="D3D3D3", fill_type="solid")

            wb.save(filepath)
            return True
            
        except Exception as e:
            logger.error(f"Gagal ekspor ke Excel: {e}")
            raise ValueError(f"Gagal ekspor Excel: {str(e)}")

    @staticmethod
    def export_to_pdf(versi_id: int, filepath: str) -> bool:
        """Mengekspor jadwal ke format PDF. Satu halaman per beberapa kelas."""
        try:
            struktur_hari, list_kelas, jadwal_map = ExportService._get_jadwal_data(versi_id)
            nama_sekolah = PengaturanService.get("nama_sekolah") or "Nama Sekolah"
            thn_ajaran = PengaturanService.get("tahun_ajaran") or "-"
            
            doc = SimpleDocTemplate(filepath, pagesize=landscape(A4), rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
            elements = []
            
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'TitleStyle',
                parent=styles['Heading1'],
                alignment=1, # Center
                spaceAfter=20
            )
            
            acuan_hari = struktur_hari[0] if struktur_hari else None
            acuan_slots = []
            if acuan_hari:
                for b in acuan_hari.blok_waktu_list:
                    for s in b.sub_slot_list:
                        acuan_slots.append(s)
            
            max_rows = 0
            for h in struktur_hari:
                count = sum(1 for b in h.blok_waktu_list for s in b.sub_slot_list)
                max_rows = max(max_rows, count)
            
            headers = ["Waktu"] + [h.nama for h in struktur_hari]
            
            for kelas in list_kelas:
                elements.append(Paragraph(f"Jadwal Pelajaran Kelas {kelas.nama}", title_style))
                elements.append(Paragraph(f"{nama_sekolah} - Tahun Ajaran {thn_ajaran}", styles['Normal']))
                elements.append(Spacer(1, 15))
                
                data = [headers]
                for row_idx in range(max_rows):
                    row_data = []
                    
                    # Waktu
                    if row_idx < len(acuan_slots):
                        s = acuan_slots[row_idx]
                        row_data.append(f"{s.waktu_mulai}\n-\n{s.waktu_selesai}")
                    else:
                        row_data.append("")
                        
                    # Hari
                    for hari in struktur_hari:
                        hari_slots = []
                        for b in hari.blok_waktu_list:
                            for s in b.sub_slot_list:
                                hari_slots.append(s)
                                
                        if row_idx < len(hari_slots):
                            s_id = hari_slots[row_idx].id
                            item = jadwal_map[kelas.id].get(s_id)
                            if item:
                                mapel = item.penugasan.mapel.nama
                                # Potong teks mapel kalau kepanjangan
                                if len(mapel) > 20:
                                    mapel = mapel[:17] + "..."
                                row_data.append(f"{mapel}\n({item.penugasan.guru.kode})")
                            else:
                                row_data.append("-")
                        else:
                            row_data.append("")
                            
                    data.append(row_data)
                    
                table = Table(data, colWidths=[60] + [110]*len(struktur_hari))
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#45475a')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ]))
                
                elements.append(table)
                elements.append(PageBreak())
                
            doc.build(elements)
            return True
            
        except Exception as e:
            logger.error(f"Gagal ekspor ke PDF: {e}")
            raise ValueError(f"Gagal ekspor PDF: {str(e)}")
