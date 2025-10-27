"""
Database Consolidation Script
Merges data from quotes.db into quotation_app.db if it exists
Then safely removes quotes.db
"""
import sqlite3
import shutil
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).parent
PRIMARY_DB = BASE_DIR / "quotation_app.db"
LEGACY_DB = BASE_DIR / "quotes.db"
BACKUP_DIR = BASE_DIR / "unwanted" / "database_backups"

def backup_database(db_path, backup_dir):
    """Create backup of database"""
    if not db_path.exists():
        return None
    
    backup_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = backup_dir / f"{db_path.stem}_backup_{timestamp}.db"
    
    try:
        shutil.copy2(db_path, backup_path)
        print(f"  [OK] Backup created: {backup_path.name}")
        return backup_path
    except Exception as e:
        print(f"  [ERROR] Backup failed: {e}")
        return None

def get_table_exists(conn, table_name):
    """Check if table exists"""
    cursor = conn.cursor()
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
        (table_name,)
    )
    return cursor.fetchone() is not None

def merge_databases():
    """Merge legacy database into primary database"""
    print("\n" + "="*60)
    print("DATABASE CONSOLIDATION")
    print("="*60)
    
    # Check if legacy database exists
    if not LEGACY_DB.exists():
        print("\n[INFO] No legacy database (quotes.db) found")
        print("[INFO] Nothing to merge")
        return True
    
    # Check if primary database exists
    if not PRIMARY_DB.exists():
        print("\n[ERROR] Primary database (quotation_app.db) not found!")
        print("[INFO] Please run the application first to create the database")
        return False
    
    print(f"\n[INFO] Found legacy database: {LEGACY_DB.name}")
    print(f"[INFO] Primary database: {PRIMARY_DB.name}")
    
    # Create backups
    print("\n[STEP 1] Creating backups...")
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    
    primary_backup = backup_database(PRIMARY_DB, BACKUP_DIR)
    legacy_backup = backup_database(LEGACY_DB, BACKUP_DIR)
    
    if not primary_backup or not legacy_backup:
        print("\n[ERROR] Backup failed - aborting merge")
        return False
    
    # Connect to both databases
    print("\n[STEP 2] Connecting to databases...")
    try:
        primary_conn = sqlite3.connect(str(PRIMARY_DB))
        legacy_conn = sqlite3.connect(str(LEGACY_DB))
        
        print("  [OK] Connected to databases")
        
        # Check if quotations table exists in legacy db
        if not get_table_exists(legacy_conn, 'quotations'):
            print("\n[INFO] Legacy database has no quotations table")
            print("[INFO] Nothing to merge")
            primary_conn.close()
            legacy_conn.close()
            return True
        
        # Get record counts
        legacy_cursor = legacy_conn.cursor()
        legacy_cursor.execute("SELECT COUNT(*) FROM quotations")
        legacy_count = legacy_cursor.fetchone()[0]
        
        primary_cursor = primary_conn.cursor()
        primary_cursor.execute("SELECT COUNT(*) FROM quotations")
        primary_count = primary_cursor.fetchone()[0]
        
        print(f"\n[INFO] Records in primary database: {primary_count}")
        print(f"[INFO] Records in legacy database: {legacy_count}")
        
        if legacy_count == 0:
            print("\n[INFO] Legacy database is empty")
            print("[INFO] Nothing to merge")
            primary_conn.close()
            legacy_conn.close()
            return True
        
        # Attach legacy database
        print("\n[STEP 3] Merging data...")
        primary_cursor.execute(f"ATTACH DATABASE '{LEGACY_DB}' AS legacy")
        
        # Copy non-duplicate records
        # Use qtn_no as unique identifier
        merge_query = """
        INSERT OR IGNORE INTO quotations (
            qtn_no, qtn_date, validity, payment_terms,
            customer_name, customer_address, customer_contact,
            items_json, sub_total, tax_pct, tax_amount,
            discount_pct, discount_amount, grand_total,
            amount_in_words, status, template_id, created_at
        )
        SELECT 
            qtn_no, qtn_date, validity, payment_terms,
            customer_name, customer_address, customer_contact,
            items_json, sub_total, tax_pct, tax_amount,
            discount_pct, discount_amount, grand_total,
            amount_in_words, status, template_id, created_at
        FROM legacy.quotations
        WHERE qtn_no NOT IN (SELECT qtn_no FROM quotations)
        """
        
        try:
            primary_cursor.execute(merge_query)
            merged_count = primary_cursor.rowcount
            primary_conn.commit()
            
            print(f"  [OK] Merged {merged_count} new records")
            
            # Detach legacy database
            primary_cursor.execute("DETACH DATABASE legacy")
            
        except sqlite3.Error as e:
            print(f"  [ERROR] Merge failed: {e}")
            primary_conn.rollback()
            primary_conn.close()
            legacy_conn.close()
            return False
        
        # Verify final count
        primary_cursor.execute("SELECT COUNT(*) FROM quotations")
        final_count = primary_cursor.fetchone()[0]
        
        print(f"\n[INFO] Final record count: {final_count}")
        print(f"[INFO] Added {final_count - primary_count} records from legacy database")
        
        # Close connections
        primary_conn.close()
        legacy_conn.close()
        
        print("\n[STEP 4] Moving legacy database to backup...")
        # Move legacy db to backup
        legacy_archived = BACKUP_DIR / f"quotes_archived_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        shutil.move(str(LEGACY_DB), str(legacy_archived))
        print(f"  [OK] Legacy database archived: {legacy_archived.name}")
        
        print("\n" + "="*60)
        print("DATABASE CONSOLIDATION COMPLETE")
        print("="*60)
        print(f"\n[SUCCESS] All data consolidated into: {PRIMARY_DB.name}")
        print(f"[INFO] Backups stored in: unwanted/database_backups/")
        print(f"[INFO] Legacy database archived")
        print("\n")
        
        return True
        
    except sqlite3.Error as e:
        print(f"\n[ERROR] Database error: {e}")
        return False
    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}")
        return False

if __name__ == "__main__":
    try:
        success = merge_databases()
        if success:
            print("[RESULT] Database consolidation completed successfully!")
        else:
            print("[RESULT] Database consolidation failed - check errors above")
    except KeyboardInterrupt:
        print("\n\n[CANCELLED] Operation cancelled by user")
    except Exception as e:
        print(f"\n\n[ERROR] Fatal error: {e}")
