"""
Remove Redundant Virtual Environments
Keeps .venv and removes venv/ and env/ folders
IMPORTANT: Run this only after backing up your project!
"""
import shutil
import os
from pathlib import Path

BASE_DIR = Path(__file__).parent

def get_directory_size(path):
    """Calculate directory size in MB"""
    total = 0
    try:
        for entry in os.scandir(path):
            if entry.is_file():
                total += entry.stat().st_size
            elif entry.is_dir():
                total += get_directory_size(entry.path)
    except Exception:
        pass
    return total / (1024 * 1024)  # Convert to MB

def remove_venv(venv_name):
    """Remove a virtual environment folder"""
    venv_path = BASE_DIR / venv_name
    
    if not venv_path.exists():
        print(f"  [SKIP] {venv_name}/ - Not found")
        return 0
    
    try:
        size_mb = get_directory_size(venv_path)
        print(f"  [INFO] Removing {venv_name}/ ({size_mb:.1f} MB)...")
        
        shutil.rmtree(venv_path)
        print(f"  [OK] Removed {venv_name}/ - Freed {size_mb:.1f} MB")
        return size_mb
    except Exception as e:
        print(f"  [ERROR] Failed to remove {venv_name}/: {e}")
        return 0

def main():
    print("\n" + "="*60)
    print("REMOVE REDUNDANT VIRTUAL ENVIRONMENTS")
    print("="*60)
    
    # Safety check
    print("\nWARNING: This will permanently delete venv/ and env/ folders!")
    print("Press Ctrl+C to cancel, or")
    input("Press Enter to continue...")
    
    print("\nChecking virtual environments...")
    
    # Keep .venv, remove others
    venvs_to_remove = ['venv', 'env']
    total_freed = 0
    
    for venv_name in venvs_to_remove:
        freed = remove_venv(venv_name)
        total_freed += freed
    
    print("\n" + "="*60)
    print(f"CLEANUP COMPLETE - Total freed: {total_freed:.1f} MB")
    print("="*60)
    
    if total_freed > 0:
        print("\n[SUCCESS] Redundant virtual environments removed!")
        print(f"[INFO] Disk space saved: {total_freed:.1f} MB")
        print(f"[INFO] Primary venv: .venv/ (kept)")
    else:
        print("\n[INFO] No virtual environments to remove")
    
    print("\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[CANCELLED] Operation cancelled by user")
    except Exception as e:
        print(f"\n\n[ERROR] Operation failed: {e}")
