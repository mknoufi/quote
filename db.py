"""
Database Layer - Enhanced with Logging
FIXES:
- Added comprehensive logging
- Better error handling
- Type hints throughout
- Race condition fix for quotation numbers
"""

import sqlite3
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
import streamlit as st
import threading

# Import logging
try:
    from logger import get_logger
    logger = get_logger()
    HAS_LOGGER = True
except ImportError:
    HAS_LOGGER = False
    # Fallback to print
    class DummyLogger:
        def info(self, msg, **kwargs): print(f"INFO: {msg}")
        def error(self, msg, **kwargs): print(f"ERROR: {msg}")
        def warning(self, msg, **kwargs): print(f"WARNING: {msg}")
        def debug(self, msg, **kwargs): print(f"DEBUG: {msg}")
    logger = DummyLogger()

# Use a single, consistent database file name
DB_PATH = Path(__file__).parent / "quotation_app.db"

# Thread lock for quotation number generation
_qtn_no_lock = threading.Lock()

DDL = """
CREATE TABLE IF NOT EXISTS quotations (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  qtn_no TEXT,
  qtn_date TEXT,
  validity TEXT,
  payment_terms TEXT,
  customer_name TEXT,
  customer_address TEXT,
  customer_contact TEXT,
  items_json TEXT,
  sub_total REAL,
  tax_pct REAL,
  tax_amount REAL,
  discount_pct REAL,
  discount_amount REAL,
  grand_total REAL,
  amount_in_words TEXT,
  template_id INTEGER,
  status TEXT DEFAULT 'Draft',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
"""


def get_conn() -> sqlite3.Connection:
    """
    Open a SQLite connection with sensible defaults.

    Returns:
        sqlite3.Connection: Database connection
    """
    try:
        conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
        conn.row_factory = sqlite3.Row

        # Performance and safety settings
        try:
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute("PRAGMA synchronous=NORMAL;")
            conn.execute("PRAGMA foreign_keys=ON;")
            conn.execute("PRAGMA busy_timeout=5000;")
            conn.execute("PRAGMA cache_size=-2000;")
            conn.execute("PRAGMA temp_store=MEMORY;")
        except sqlite3.Error as e:
            logger.warning(f"Failed to set PRAGMA settings: {e}")

        return conn
    except sqlite3.Error as e:
        logger.error(f"Database connection failed: {e}", exc_info=True)
        raise


def _ensure_columns(conn: sqlite3.Connection) -> None:
    """
    Ensure required columns exist for backward compatibility.

    Args:
        conn: Database connection
    """
    try:
        cur = conn.cursor()
        cur.execute("PRAGMA table_info(quotations)")
        cols = {row[1] for row in cur.fetchall()}

        required = {
            "qtn_no": ("TEXT", "''"),
            "qtn_date": ("TEXT", "''"),
            "validity": ("TEXT", "''"),
            "payment_terms": ("TEXT", "''"),
            "customer_name": ("TEXT", "''"),
            "customer_address": ("TEXT", "''"),
            "customer_contact": ("TEXT", "''"),
            "items_json": ("TEXT", "'[]'"),
            "sub_total": ("REAL", "0.0"),
            "tax_pct": ("REAL", "0.0"),
            "tax_amount": ("REAL", "0.0"),
            "discount_pct": ("REAL", "0.0"),
            "discount_amount": ("REAL", "0.0"),
            "grand_total": ("REAL", "0.0"),
            "amount_in_words": ("TEXT", "''"),
            "template_id": ("INTEGER", "NULL"),
            "status": ("TEXT", "'Draft'"),
        }

        for name, (typ, default) in required.items():
            if name not in cols:
                try:
                    if default == "NULL":
                        cur.execute(f"ALTER TABLE quotations ADD COLUMN {name} {typ}")
                    else:
                        cur.execute(f"ALTER TABLE quotations ADD COLUMN {name} {typ} DEFAULT {default}")
                    logger.info(f"Added column: {name}")
                except sqlite3.OperationalError as e:
                    logger.warning(f"Could not add column {name}: {e}")

        conn.commit()
    except sqlite3.Error as e:
        logger.error(f"Error ensuring columns: {e}", exc_info=True)


def _ensure_indexes(conn: sqlite3.Connection) -> None:
    """
    Create helpful indexes if they do not exist.

    Args:
        conn: Database connection
    """
    try:
        cur = conn.cursor()

        # Unique business rule: quotation numbers must be unique
        try:
            cur.execute("CREATE UNIQUE INDEX IF NOT EXISTS ux_quotations_qtn_no ON quotations(qtn_no)")
            logger.debug("Created unique index on qtn_no")
        except sqlite3.Error as e:
            logger.warning(f"Could not create unique index: {e}")

        # Auxiliary indexes
        cur.execute("CREATE INDEX IF NOT EXISTS idx_quotations_status ON quotations(status)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_quotations_created_at ON quotations(created_at)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_quotations_customer_name ON quotations(customer_name)")

        conn.commit()
        logger.debug("Database indexes ensured")
    except sqlite3.Error as e:
        logger.error(f"Error ensuring indexes: {e}", exc_info=True)


def _clean_str(x: Any) -> str:
    """Clean and sanitize string input."""
    return "" if x is None else str(x).strip()


def _coerce_float(x: Any, default: float = 0.0) -> float:
    """Coerce value to float with fallback."""
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


def _normalize_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Normalize and sanitize payload before insertion.

    Args:
        payload: Raw input data

    Returns:
        Normalized payload
    """
    items = payload.get("items") or []
    if not isinstance(items, list):
        items = []

    p = dict(payload)
    p["qtn_no"] = _clean_str(payload.get("qtn_no"))
    p["qtn_date"] = _clean_str(payload.get("qtn_date"))
    p["validity"] = _clean_str(payload.get("validity"))
    p["payment_terms"] = _clean_str(payload.get("payment_terms"))
    p["customer_name"] = _clean_str(payload.get("customer_name"))
    p["customer_address"] = _clean_str(payload.get("customer_address"))
    p["customer_contact"] = _clean_str(payload.get("customer_contact"))
    p["sub_total"] = _coerce_float(payload.get("sub_total", 0.0))
    p["tax_pct"] = _coerce_float(payload.get("tax_pct", 0.0))
    p["tax_amount"] = _coerce_float(payload.get("tax_amount", 0.0))
    p["discount_pct"] = _coerce_float(payload.get("discount_pct", 0.0))
    p["discount_amount"] = _coerce_float(payload.get("discount_amount", 0.0))
    p["grand_total"] = _coerce_float(payload.get("grand_total", 0.0))
    p["amount_in_words"] = _clean_str(payload.get("amount_in_words"))
    p["items"] = items

    return p


def init_db() -> None:
    """Initialize database with tables and indexes."""
    try:
        logger.info("Initializing database...")
        with get_conn() as conn:
            conn.execute(DDL)
            _ensure_columns(conn)
            _ensure_indexes(conn)
        logger.info("Database initialized successfully")
    except sqlite3.Error as e:
        logger.error(f"Database initialization failed: {e}", exc_info=True)
        raise


def insert_quote(payload: Dict[str, Any]) -> int:
    """
    Insert new quotation.

    Args:
        payload: Quotation data

    Returns:
        int: Quotation ID

    Raises:
        ValueError: If quotation number already exists
        sqlite3.Error: On database error
    """
    try:
        with get_conn() as conn:
            _ensure_columns(conn)
            _ensure_indexes(conn)
            p = _normalize_payload(payload)

            # Log action
            logger.info(
                f"Inserting quotation: {p['qtn_no']}",
                quotation_id=None,
                qtn_no=p['qtn_no'],
                customer=p['customer_name'],
                amount=p['grand_total']
            )

            cur = conn.cursor()
            cur.execute(
                """INSERT INTO quotations (
                    qtn_no, qtn_date, validity, payment_terms,
                    customer_name, customer_address, customer_contact,
                    items_json, sub_total, tax_pct, tax_amount,
                    discount_pct, discount_amount, grand_total,
                    amount_in_words, status, template_id
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    p["qtn_no"], p["qtn_date"], p["validity"], p["payment_terms"],
                    p["customer_name"], p["customer_address"], p["customer_contact"],
                    json.dumps(p["items"], ensure_ascii=False),
                    p["sub_total"], p["tax_pct"], p["tax_amount"],
                    p["discount_pct"], p["discount_amount"], p["grand_total"],
                    p["amount_in_words"], p.get("status", "Draft"), p.get("template_id", None),
                ),
            )
            conn.commit()
            qid = cur.lastrowid

            logger.info(f"Quotation created successfully: ID={qid}, QTN={p['qtn_no']}")
            return qid

    except sqlite3.IntegrityError as e:
        logger.error(f"Duplicate quotation number: {payload.get('qtn_no')}")
        raise ValueError(f"Quotation number already exists: {payload.get('qtn_no')}") from e
    except sqlite3.Error as e:
        logger.error(f"Database insert error: {e}", exc_info=True)
        raise


@st.cache_data(ttl=30)
def list_quotes(limit: int = 100) -> List[Tuple]:
    """
    List quotations with caching.

    Args:
        limit: Maximum number of results

    Returns:
        List of quotation tuples
    """
    try:
        with get_conn() as conn:
            _ensure_columns(conn)
            _ensure_indexes(conn)
            cur = conn.cursor()
            cur.execute(
                """SELECT id, qtn_no, qtn_date, customer_name, grand_total,
                   status, created_at, template_id
                   FROM quotations ORDER BY id DESC LIMIT ?""",
                (limit,),
            )
            rows = cur.fetchall()
            logger.debug(f"Listed {len(rows)} quotations")
            return [tuple(row) for row in rows]
    except sqlite3.Error as e:
        logger.error(f"Database list error: {e}", exc_info=True)
        return []


@st.cache_data(ttl=5)
def get_quote(qid: int) -> Optional[Dict[str, Any]]:
    """
    Get quotation by ID.

    Args:
        qid: Quotation ID

    Returns:
        Quotation data or None
    """
    try:
        with get_conn() as conn:
            _ensure_columns(conn)
            _ensure_indexes(conn)
            cur = conn.cursor()
            cur.execute("SELECT * FROM quotations WHERE id= ?", (qid,))
            row = cur.fetchone()

            if not row:
                logger.warning(f"Quotation not found: ID={qid}")
                return None

            data = dict(row)
            raw_items = data.pop("items_json", "[]") or "[]"
            try:
                data["items"] = json.loads(raw_items)
            except json.JSONDecodeError as e:
                logger.error(f"Invalid JSON in items: {e}")
                data["items"] = []

            logger.debug(f"Retrieved quotation: ID={qid}")
            return data
    except sqlite3.Error as e:
        logger.error(f"Database get error: {e}", exc_info=True)
        return None


def update_quote_status(qid: int, status: str) -> bool:
    """
    Update quotation status.

    Args:
        qid: Quotation ID
        status: New status

    Returns:
        True if updated successfully
    """
    try:
        with get_conn() as conn:
            _ensure_columns(conn)
            _ensure_indexes(conn)
            cur = conn.cursor()
            cur.execute("UPDATE quotations SET status= ? WHERE id= ?", (status, qid))
            conn.commit()

            if cur.rowcount > 0:
                logger.info(f"Updated quotation status: ID={qid}, Status={status}")
                return True
            else:
                logger.warning(f"Quotation not found for update: ID={qid}")
                return False
    except sqlite3.Error as e:
        logger.error(f"Database update status error: {e}", exc_info=True)
        raise


def quote_exists(qtn_no: str) -> bool:
    """
    Check if quotation number exists.

    Args:
        qtn_no: Quotation number

    Returns:
        True if exists
    """
    try:
        with get_conn() as conn:
            _ensure_columns(conn)
            _ensure_indexes(conn)
            cur = conn.cursor()
            cur.execute("SELECT 1 FROM quotations WHERE qtn_no = ? LIMIT 1", (qtn_no,))
            exists = cur.fetchone() is not None
            logger.debug(f"Quotation exists check: {qtn_no} = {exists}")
            return exists
    except sqlite3.Error as e:
        logger.error(f"Database exists check error: {e}", exc_info=True)
        return False


@st.cache_data(ttl=15)
def search_quotes(
    term: str = "",
    status: Optional[str] = None,
    limit: int = 100
) -> List[Tuple]:
    """
    Search quotations with filters.

    Args:
        term: Search term
        status: Filter by status
        limit: Maximum results

    Returns:
        List of matching quotations
    """
    try:
        pattern = f"%{(term or '').strip()}%"
        with get_conn() as conn:
            _ensure_columns(conn)
            _ensure_indexes(conn)
            cur = conn.cursor()

            if status and status.lower() != "all":
                cur.execute(
                    """SELECT id, qtn_no, qtn_date, customer_name, grand_total,
                       status, created_at, template_id
                       FROM quotations
                       WHERE (customer_name LIKE ? OR qtn_no LIKE ?)
                       AND status = ?
                       ORDER BY id DESC LIMIT ?""",
                    (pattern, pattern, status, limit),
                )
            else:
                cur.execute(
                    """SELECT id, qtn_no, qtn_date, customer_name, grand_total,
                       status, created_at, template_id
                       FROM quotations
                       WHERE (customer_name LIKE ? OR qtn_no LIKE ?)
                       ORDER BY id DESC LIMIT ?""",
                    (pattern, pattern, limit),
                )

            rows = cur.fetchall()
            logger.debug(f"Search found {len(rows)} quotations: term='{term}', status={status}")
            return [tuple(row) for row in rows]
    except sqlite3.Error as e:
        logger.error(f"Database search error: {e}", exc_info=True)
        return []


def delete_quote(qid: int) -> bool:
    """
    Delete quotation by ID.

    Args:
        qid: Quotation ID

    Returns:
        True if deleted
    """
    try:
        with get_conn() as conn:
            _ensure_columns(conn)
            _ensure_indexes(conn)
            cur = conn.cursor()
            cur.execute("DELETE FROM quotations WHERE id = ?", (qid,))
            conn.commit()

            if cur.rowcount > 0:
                logger.info(f"Deleted quotation: ID={qid}")
                return True
            else:
                logger.warning(f"Quotation not found for deletion: ID={qid}")
                return False
    except sqlite3.Error as e:
        logger.error(f"Database delete error: {e}", exc_info=True)
        return False


def generate_next_qtn_no(prefix: str = "QTN") -> str:
    """
    Generate next quotation number (thread-safe).

    Args:
        prefix: Quotation prefix

    Returns:
        Next quotation number
    """
    # Use lock to prevent race conditions
    with _qtn_no_lock:
        today = datetime.now().strftime("%Y%m%d")
        base = f"{prefix}-{today}"
        suffix_num = 0

        try:
            with get_conn() as conn:
                _ensure_columns(conn)
                _ensure_indexes(conn)
                cur = conn.cursor()
                cur.execute(
                    "SELECT qtn_no FROM quotations WHERE qtn_no LIKE ? ORDER BY id DESC LIMIT 1",
                    (f"{base}-%",),
                )
                row = cur.fetchone()
                if row and row[0]:
                    try:
                        suffix_num = int(row[0].split("-")[-1])
                    except ValueError:
                        suffix_num = 0
        except sqlite3.Error as e:
            logger.error(f"Quotation number generation error: {e}", exc_info=True)

        next_qtn = f"{base}-{suffix_num + 1:03d}"
        logger.debug(f"Generated quotation number: {next_qtn}")
        return next_qtn
