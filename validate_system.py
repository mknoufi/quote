"""
System Validation and Testing Script
Checks all components and reports issues
"""
import sys
import os
from pathlib import Path
import importlib.util

# Simple color-free output for Windows compatibility
def print_success(msg):
    print(f"[OK] {msg}")

def print_error(msg):
    print(f"[ERROR] {msg}")

def print_warning(msg):
    print(f"[WARNING] {msg}")

def print_info(msg):
    print(f"[INFO] {msg}")

def check_module(module_name, file_path=None):
    """Check if a module can be imported"""
    try:
        if file_path:
            spec = importlib.util.spec_from_file_location(module_name, file_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
        else:
            __import__(module_name)
        return True, None
    except Exception as e:
        return False, str(e)

def check_file_exists(file_path):
    """Check if file exists"""
    return Path(file_path).exists()

def validate_system():
    """Run complete system validation"""
    print("\n" + "="*60)
    print("SYSTEM VALIDATION REPORT")
    print("="*60 + "\n")
    
    errors = []
    warnings = []
    
    # Check core modules
    print("Checking Core Modules...")
    core_modules = {
        'app.py': 'Main application',
        'db.py': 'Database operations',
        'pdf.py': 'PDF generation',
        'settings.py': 'Settings management'
    }
    
    for module_file, description in core_modules.items():
        if check_file_exists(module_file):
            success, error = check_module(module_file.replace('.py', ''), module_file)
            if success:
                print_success(f"{description} ({module_file})")
            else:
                print_error(f"{description} ({module_file}) - {error}")
                errors.append(f"Core module error: {module_file}")
        else:
            print_error(f"{description} ({module_file}) - File not found")
            errors.append(f"Missing core module: {module_file}")
    
    # Check new utility modules
    print("\nChecking Utility Modules...")
    utility_modules = {
        'utils.py': 'Utility functions',
        'modern_ui.py': 'Modern UI components',
        'logo_manager.py': 'Logo management',
        'env_config.py': 'Environment configuration',
        'logger_config.py': 'Logging system'
    }
    
    for module_file, description in utility_modules.items():
        if check_file_exists(module_file):
            success, error = check_module(module_file.replace('.py', ''), module_file)
            if success:
                print_success(f"{description} ({module_file})")
            else:
                print_error(f"{description} ({module_file}) - {error}")
                errors.append(f"Utility module error: {module_file}")
        else:
            print_warning(f"{description} ({module_file}) - File not found")
            warnings.append(f"Missing utility module: {module_file}")
    
    # Check dependencies
    print("\nChecking Dependencies...")
    required_packages = [
        ('streamlit', 'Streamlit framework'),
        ('pandas', 'Data processing'),
        ('reportlab', 'PDF generation'),
        ('PIL', 'Image processing'),
        ('num2words', 'Number to words'),
        ('sqlite3', 'Database')
    ]
    
    for package, description in required_packages:
        success, error = check_module(package)
        if success:
            print_success(f"{description} ({package})")
        else:
            print_error(f"{description} ({package}) - {error}")
            errors.append(f"Missing dependency: {package}")
    
    # Check directories
    print("\nChecking Directory Structure...")
    required_dirs = [
        'generated',
        'logs',
        'assets',
        'config',
        'unwanted/docs-archive',
        'unwanted/testing'
    ]
    
    for dir_path in required_dirs:
        if Path(dir_path).exists():
            print_success(f"Directory: {dir_path}")
        else:
            print_warning(f"Directory missing: {dir_path} (will be created)")
            warnings.append(f"Missing directory: {dir_path}")
    
    # Check configuration files
    print("\nChecking Configuration Files...")
    config_files = {
        'settings.json': 'Application settings',
        '.env.example': 'Environment template',
        'requirements.txt': 'Dependencies list'
    }
    
    for file_path, description in config_files.items():
        if check_file_exists(file_path):
            print_success(f"{description} ({file_path})")
        else:
            if file_path == '.env':
                print_info(f"{description} ({file_path}) - Optional")
            else:
                print_warning(f"{description} ({file_path}) - Missing")
                warnings.append(f"Missing config: {file_path}")
    
    # Check database
    print("\nChecking Database...")
    db_files = ['quotation_app.db', 'quotes.db']
    db_found = False
    for db_file in db_files:
        if check_file_exists(db_file):
            print_success(f"Database file: {db_file}")
            db_found = True
    
    if not db_found:
        print_info("No database found - will be created on first run")
    
    # Check logs
    print("\nChecking Logs...")
    if Path('logs').exists():
        log_files = list(Path('logs').glob('*.log'))
        if log_files:
            print_success(f"Found {len(log_files)} log file(s)")
            # Check if any errors in logs
            for log_file in log_files:
                if 'error' in log_file.name:
                    try:
                        with open(log_file, 'r') as f:
                            content = f.read()
                            if content.strip():
                                print_warning(f"Errors found in: {log_file.name}")
                    except Exception:
                        pass
        else:
            print_info("No log files yet - will be created on first run")
    
    # Summary
    print("\n" + "="*60)
    print("VALIDATION SUMMARY")
    print("="*60)
    
    if errors:
        print(f"\nERRORS: {len(errors)}")
        for error in errors:
            print(f"   - {error}")
    else:
        print("\n[OK] No critical errors found!")
    
    if warnings:
        print(f"\nWARNINGS: {len(warnings)}")
        for warning in warnings:
            print(f"   - {warning}")
    else:
        print("\n[OK] No warnings!")
    
    # Recommendations
    print("\n" + "="*60)
    print("RECOMMENDATIONS")
    print("="*60)
    
    if errors:
        print("\nFix these issues first:")
        print("   1. Install missing dependencies: pip install -r requirements.txt")
        print("   2. Check module imports and fix syntax errors")
    elif warnings:
        print("\nSystem is functional, but consider:")
        print("   1. Create missing directories (will auto-create)")
        print("   2. Review configuration files")
    else:
        print("\nSystem is ready to use!")
        print("   - Run: streamlit run app.py")
        print("   - Check README.md for usage guide")
    
    print("\n" + "="*60 + "\n")
    
    return len(errors) == 0

if __name__ == "__main__":
    try:
        success = validate_system()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nValidation interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nValidation failed with error: {e}")
        sys.exit(1)
