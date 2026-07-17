"""
Service layer untuk pengelolaan pengaturan sekolah (Konfigurasi).
"""
import logging

from sqlalchemy.orm import Session

from jadwal_mapel.database.engine import get_session
from jadwal_mapel.database.models import Konfigurasi

logger = logging.getLogger(__name__)


class PengaturanService:
    """Service untuk operasi pada tabel konfigurasi sekolah."""

    @staticmethod
    def get(kunci: str, default: str = "") -> str:
        """Ambil nilai konfigurasi berdasarkan kunci."""
        session: Session = get_session()
        try:
            row = session.query(Konfigurasi).filter_by(kunci=kunci).first()
            return row.nilai if row else default
        except Exception as e:
            logger.error(f"Gagal mengambil konfigurasi '{kunci}': {e}")
            return default
        finally:
            session.close()

    @staticmethod
    def set(kunci: str, nilai: str) -> None:
        """Simpan/perbarui nilai konfigurasi."""
        session: Session = get_session()
        try:
            row = session.query(Konfigurasi).filter_by(kunci=kunci).first()
            if row:
                row.nilai = nilai
            else:
                session.add(Konfigurasi(kunci=kunci, nilai=nilai))
            session.commit()
            logger.info(f"Konfigurasi '{kunci}' berhasil disimpan.")
        except Exception as e:
            session.rollback()
            logger.error(f"Gagal menyimpan konfigurasi '{kunci}': {e}")
            raise
        finally:
            session.close()

    @staticmethod
    def get_all() -> dict[str, str]:
        """Ambil semua konfigurasi sebagai dict."""
        session: Session = get_session()
        try:
            rows = session.query(Konfigurasi).all()
            return {r.kunci: r.nilai for r in rows}
        except Exception as e:
            logger.error(f"Gagal mengambil semua konfigurasi: {e}")
            return {}
        finally:
            session.close()

    @staticmethod
    def set_batch(data: dict[str, str]) -> None:
        """Simpan beberapa konfigurasi sekaligus."""
        session: Session = get_session()
        try:
            for kunci, nilai in data.items():
                row = session.query(Konfigurasi).filter_by(kunci=kunci).first()
                if row:
                    row.nilai = nilai
                else:
                    session.add(Konfigurasi(kunci=kunci, nilai=nilai))
            session.commit()
            logger.info(f"Batch konfigurasi ({len(data)} item) berhasil disimpan.")
        except Exception as e:
            session.rollback()
            logger.error(f"Gagal menyimpan batch konfigurasi: {e}")
            raise
        finally:
            session.close()
