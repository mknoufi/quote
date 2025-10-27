"""
Quick Fix for Canvas Compatibility Issue
Run this script to fix the streamlit-drawable-canvas compatibility problem
"""

import subprocess
import sys
import os

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60 + "\n")

def run_command(cmd, description):
    """Run a command and show output"""
    print(f"[*] {description}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"[OK] {description} - Success!")
            if result.stdout:
                print(result.stdout)
            return True
        else:
            print(f"[ERROR] {description} - Failed!")
            if result.stderr:
                print(result.stderr)
            return False
    except Exception as e:
        print(f"[ERROR] {description} - Exception: {e}")
        return False

def main():
    print_header("Canvas Compatibility Quick Fix")
    
    print("This script will fix the compatibility issue between")
    print("streamlit-drawable-canvas and Streamlit 1.40.0")
    print()
    
    # Check current Streamlit version
    print("[*] Checking current Streamlit version...")
    try:
        import streamlit
        st_version = streamlit.__version__
        print(f"[INFO] Current Streamlit version: {st_version}")
    except ImportError:
        print("[ERROR] Streamlit not installed!")
        sys.exit(1)
    
    # Check if version is too new
    major, minor = map(int, st_version.split('.')[:2])
    if major == 1 and minor >= 32:
        print("\n[WARNING] Streamlit version is too new for streamlit-drawable-canvas")
        print("[INFO] Need to downgrade to Streamlit < 1.32.0")
        
        # Ask for confirmation
        response = input("\nDowngrade Streamlit to compatible version? (y/n): ")
        if response.lower() != 'y':
            print("\n[INFO] Skipping downgrade. Using fallback method instead.")
            print("[INFO] You can still use the number input method in the app.")
            return
        
        # Uninstall current Streamlit
        print_header("Step 1: Uninstalling current Streamlit")
        run_command(
            f"{sys.executable} -m pip uninstall -y streamlit",
            "Uninstalling Streamlit"
        )
        
        # Install compatible version
        print_header("Step 2: Installing compatible Streamlit")
        run_command(
            f"{sys.executable} -m pip install 'streamlit>=1.28.0,<1.32.0'",
            "Installing Streamlit 1.28-1.31"
        )
        
        # Reinstall streamlit-drawable-canvas
        print_header("Step 3: Reinstalling streamlit-drawable-canvas")
        run_command(
            f"{sys.executable} -m pip install --force-reinstall streamlit-drawable-canvas>=0.9.3",
            "Reinstalling streamlit-drawable-canvas"
        )
        
        # Verify installation
        print_header("Step 4: Verifying installation")
        try:
            import streamlit
            import streamlit_drawable_canvas
            print(f"[OK] Streamlit version: {streamlit.__version__}")
            print(f"[OK] Canvas version: {streamlit_drawable_canvas.__version__}")
        except Exception as e:
            print(f"[ERROR] Verification failed: {e}")
            return
        
        print_header("Fix Complete!")
        print("[OK] Canvas compatibility issue resolved!")
        print("[INFO] Restart the Streamlit app to apply changes:")
        print("       streamlit run app.py")
        
    else:
        print("\n[OK] Streamlit version is compatible!")
        print("[INFO] No downgrade needed.")
        
        # Check if canvas is installed
        try:
            import streamlit_drawable_canvas
            print(f"[OK] streamlit-drawable-canvas is installed: {streamlit_drawable_canvas.__version__}")
        except ImportError:
            print("[WARNING] streamlit-drawable-canvas not installed!")
            response = input("\nInstall streamlit-drawable-canvas? (y/n): ")
            if response.lower() == 'y':
                run_command(
                    f"{sys.executable} -m pip install streamlit-drawable-canvas>=0.9.3",
                    "Installing streamlit-drawable-canvas"
                )

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[INFO] Fix cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n[ERROR] Fix failed: {e}")
        sys.exit(1)
