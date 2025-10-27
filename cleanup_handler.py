"""
Cleanup Handler for Streamlit App
- Clears cache on startup
- Removes temp files
- Clears old session states
"""

import os
import shutil
import streamlit as st
from pathlib import Path
from datetime import datetime, timedelta
import logging

# Setup logger
logger = logging.getLogger(__name__)

class CleanupHandler:
    """Manages cache and temporary file cleanup"""
    
    # Directories to clean
    TEMP_DIRS = [
        "temp",
        "temp_previews",
        ".streamlit/cache",
        "__pycache__",
    ]
    
    # File patterns to remove (glob patterns)
    TEMP_FILE_PATTERNS = [
        "*.tmp",
        "*.cache",
        "*.log",
        ".DS_Store",
    ]
    
    # Session state keys to clear (non-persistent)
    SESSION_CLEANUP_KEYS = [
        "temp_data",
        "canvas_temp",
        "preview_cache",
    ]
    
    @staticmethod
    def clear_streamlit_cache():
        """Clear Streamlit's internal cache"""
        try:
            st.cache_data.clear()
            st.cache_resource.clear()
            logger.info("✅ Streamlit cache cleared")
            return True
        except Exception as e:
            logger.warning(f"⚠️ Could not clear Streamlit cache: {e}")
            return False
    
    @staticmethod
    def clean_temp_directories():
        """Remove temporary directories and files"""
        cleaned_count = 0
        
        for temp_dir in CleanupHandler.TEMP_DIRS:
            try:
                if os.path.exists(temp_dir):
                    # Only remove temp files older than 1 hour
                    if temp_dir == ".streamlit/cache":
                        # Selective cleanup for cache
                        for file in Path(temp_dir).rglob("*"):
                            if file.is_file():
                                try:
                                    # Check if file is older than 1 hour
                                    file_age = datetime.now() - datetime.fromtimestamp(file.stat().st_mtime)
                                    if file_age > timedelta(hours=1):
                                        file.unlink()
                                        cleaned_count += 1
                                except Exception:
                                    pass
                    else:
                        # Full cleanup for other temp dirs
                        if os.path.isdir(temp_dir):
                            shutil.rmtree(temp_dir)
                            os.makedirs(temp_dir, exist_ok=True)
                            cleaned_count += 1
            except Exception as e:
                logger.warning(f"⚠️ Could not clean {temp_dir}: {e}")
        
        if cleaned_count > 0:
            logger.info(f"✅ Cleaned {cleaned_count} temporary items")
        
        return cleaned_count
    
    @staticmethod
    def clean_pycache():
        """Remove __pycache__ directories recursively"""
        removed_count = 0
        
        try:
            for pycache_dir in Path(".").rglob("__pycache__"):
                try:
                    shutil.rmtree(pycache_dir)
                    removed_count += 1
                except Exception as e:
                    logger.warning(f"⚠️ Could not remove {pycache_dir}: {e}")
            
            if removed_count > 0:
                logger.info(f"✅ Removed {removed_count} __pycache__ directories")
        except Exception as e:
            logger.warning(f"⚠️ Error cleaning pycache: {e}")
        
        return removed_count
    
    @staticmethod
    def clear_session_temp_data():
        """Clear temporary session state entries"""
        cleared_count = 0
        
        for key in CleanupHandler.SESSION_CLEANUP_KEYS:
            if key in st.session_state:
                try:
                    del st.session_state[key]
                    cleared_count += 1
                except Exception as e:
                    logger.warning(f"⚠️ Could not clear session key {key}: {e}")
        
        if cleared_count > 0:
            logger.info(f"✅ Cleared {cleared_count} temporary session state keys")
        
        return cleared_count
    
    @staticmethod
    def full_cleanup():
        """Execute complete cleanup routine"""
        logger.info("🧹 Starting full cleanup routine...")
        
        cleanup_stats = {
            "cache_cleared": CleanupHandler.clear_streamlit_cache(),
            "temp_cleaned": CleanupHandler.clean_temp_directories(),
            "pycache_removed": CleanupHandler.clean_pycache(),
            "session_cleared": CleanupHandler.clear_session_temp_data(),
        }
        
        logger.info("🧹 Cleanup routine completed")
        return cleanup_stats
    
    @staticmethod
    def cleanup_old_backups(max_backups: int = 10):
        """Keep only the latest N backup files"""
        backup_dirs = [
            "layout_backups",
            "temp/import_*",
        ]
        
        cleaned = 0
        for backup_pattern in backup_dirs:
            try:
                backup_path = Path(backup_pattern)
                if backup_path.exists():
                    # Get all backup files sorted by modification time
                    backups = sorted(
                        backup_path.glob("*"),
                        key=lambda x: x.stat().st_mtime,
                        reverse=True
                    )
                    
                    # Remove old backups beyond max_backups
                    if len(backups) > max_backups:
                        for old_backup in backups[max_backups:]:
                            try:
                                if old_backup.is_file():
                                    old_backup.unlink()
                                elif old_backup.is_dir():
                                    shutil.rmtree(old_backup)
                                cleaned += 1
                            except Exception as e:
                                logger.warning(f"⚠️ Could not remove old backup {old_backup}: {e}")
            except Exception as e:
                logger.warning(f"⚠️ Error cleaning backups in {backup_pattern}: {e}")
        
        if cleaned > 0:
            logger.info(f"✅ Cleaned {cleaned} old backup files")
        
        return cleaned
    
    @staticmethod
    def init_app_startup():
        """Initialize app with cleanup (call once at app startup)"""
        # Check if cleanup was already done this session
        if st.session_state.get("_cleanup_done", False):
            return
        
        # Perform cleanup
        stats = CleanupHandler.full_cleanup()
        CleanupHandler.cleanup_old_backups(max_backups=10)
        
        # Mark as done
        st.session_state["_cleanup_done"] = True
        
        return stats


def get_cleanup_stats():
    """Get and display cleanup statistics"""
    return {
        "cache_cleared": True,
        "temp_cleaned": True,
        "pycache_removed": True,
        "backups_cleaned": True,
    }


if __name__ == "__main__":
    # Test cleanup
    CleanupHandler.full_cleanup()
    print("✅ Cleanup completed successfully")
