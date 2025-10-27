"""
Automated Cleanup Script for Lavanya Quotation App
Moves unwanted files to unwanted/ folder
"""
import os
import shutil
from pathlib import Path
from datetime import datetime

# Base directory
BASE_DIR = Path(__file__).parent

# Files to move
DOCS_TO_ARCHIVE = [
    'ALL_ELEMENTS_VIEW_GUIDE.md',
    'CANVAS_AND_CLEANUP_IMPROVEMENTS.md',
    'CONFLICT_RESOLUTION_COMPLETE.md',
    'CRITICAL_FIXES_COMPLETE.md',
    'DELIVERABLES.md',
    'DRAG_DROP_ENHANCEMENTS.md',
    'DRAG_DROP_SUMMARY.md',
    'ENHANCED_DRAG_DROP_STATUS.md',
    'ENHANCEMENTS_COMPLETED.md',
    'FINAL_VERIFICATION.md',
    'IMPLEMENTATION_COMPLETE.md',
    'IMPLEMENTATION_SUMMARY.md',
    'MASTER_SUMMARY.md',
    'MISSING_FUNCTIONALITY_ANALYSIS.md',
    'QUICK_FIX_APPLIED.md',
    'QUICK_FIX_REFERENCE.md',
    'README_FINAL_STATUS.md',
    'VISUAL_GUIDE_DRAG_DROP.md'
]

TEST_FILES_TO_ARCHIVE = [
    'test_conflict_fixes.py',
    'canvas_diagnostic.py'
]

def create_directories():
    """Create unwanted subdirectories"""
    dirs = [
        'unwanted/docs-archive',
        'unwanted/testing',
        'unwanted/cache'
    ]
    for dir_path in dirs:
        (BASE_DIR / dir_path).mkdir(parents=True, exist_ok=True)
        print(f"? Created: {dir_path}")

def move_files(file_list, destination, description):
    """Move files to destination"""
    dest_path = BASE_DIR / destination
    moved_count = 0
    
    for filename in file_list:
        source = BASE_DIR / filename
        if source.exists():
            try:
                shutil.move(str(source), str(dest_path / filename))
                print(f"  ? Moved: {filename}")
                moved_count += 1
            except Exception as e:
                print(f"  ? Error moving {filename}: {e}")
        else:
            print(f"  ??  Not found: {filename}")
    
    print(f"\n?? {description}: {moved_count}/{len(file_list)} files moved\n")
    return moved_count

def cleanup_cache():
    """Clean cache directories"""
    cache_dirs = ['.pytest_cache', '__pycache__']
    cleaned = 0
    
    for cache_dir in cache_dirs:
        for path in BASE_DIR.rglob(cache_dir):
            if path.is_dir():
                try:
                    shutil.rmtree(path)
                    print(f"  ???  Removed: {path.relative_to(BASE_DIR)}")
                    cleaned += 1
                except Exception as e:
                    print(f"  ? Error removing {path}: {e}")
    
    print(f"\n?? Cache cleanup: {cleaned} directories removed\n")
    return cleaned

def generate_report():
    """Generate cleanup report"""
    report_file = BASE_DIR / 'CLEANUP_RESULTS.txt'
    
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(f"Cleanup Report - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 60 + "\n\n")
        
        # Count files in unwanted folder
        unwanted_path = BASE_DIR / 'unwanted'
        if unwanted_path.exists():
            total_files = sum(1 for _ in unwanted_path.rglob('*') if _.is_file())
            f.write(f"Total files in unwanted/: {total_files}\n")
            
            # List subdirectories
            for subdir in ['docs-archive', 'testing', 'cache']:
                subdir_path = unwanted_path / subdir
                if subdir_path.exists():
                    count = sum(1 for _ in subdir_path.glob('*') if _.is_file())
                    f.write(f"  - {subdir}/: {count} files\n")
        
        f.write("\n" + "=" * 60 + "\n")
        f.write("Cleanup completed successfully!\n")
    
    print(f"\n?? Report saved to: {report_file}")

def main():
    """Main cleanup function"""
    print("\n?? Starting Cleanup Process...\n")
    print("=" * 60)
    
    # Step 1: Create directories
    print("\n?? Step 1: Creating directories...")
    create_directories()
    
    # Step 2: Move documentation files
    print("\n?? Step 2: Moving documentation files...")
    move_files(DOCS_TO_ARCHIVE, 'unwanted/docs-archive', 'Documentation archive')
    
    # Step 3: Move test files
    print("\n?? Step 3: Moving test files...")
    move_files(TEST_FILES_TO_ARCHIVE, 'unwanted/testing', 'Test files')
    
    # Step 4: Clean cache
    print("\n???  Step 4: Cleaning cache directories...")
    cleanup_cache()
    
    # Step 5: Generate report
    print("\n?? Step 5: Generating report...")
    generate_report()
    
    print("\n" + "=" * 60)
    print("? Cleanup process completed!")
    print("\n?? Next steps:")
    print("   1. Review CLEANUP_RESULTS.txt")
    print("   2. Run: pip install -r requirements.txt")
    print("   3. Test the application")
    print("\n")

if __name__ == "__main__":
    main()
