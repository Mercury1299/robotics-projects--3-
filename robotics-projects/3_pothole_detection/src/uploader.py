# uploader.py — Batch upload pothole records to Flask dashboard server
import requests, logging, threading, time
from database import get_conn, get_unuploaded, mark_uploaded
from config   import DB_PATH, UPLOAD_URL, UPLOAD_INTERVAL_SECONDS
logger = logging.getLogger("pothole.uploader")


def upload_batch(conn):
    records = get_unuploaded(conn)
    if not records:
        return
    try:
        resp = requests.post(UPLOAD_URL, json={"potholes": records}, timeout=8)
        resp.raise_for_status()
        ids = [r["id"] for r in records]
        mark_uploaded(conn, ids)
        logger.info(f"✅ Uploaded {len(ids)} pothole records to dashboard")
    except requests.RequestException as e:
        logger.warning(f"Upload failed (will retry): {e}")


def start_uploader(conn):
    """Run background thread that uploads batches every N seconds."""
    def loop():
        while True:
            upload_batch(conn)
            time.sleep(UPLOAD_INTERVAL_SECONDS)
    t = threading.Thread(target=loop, daemon=True)
    t.start()
    logger.info(f"Upload thread started — interval={UPLOAD_INTERVAL_SECONDS}s")
