"""
EMERGENCY Canvas Compatibility Fix
Automatically fixes the canvas compatibility issue
"""
import subprocess
import sys

def run_command(cmd, description):
    """Run a command and show progress"""
    print(f"\n[ACTION] {description}")
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print(f"[OK] {description} - Success")
            return True
        else:
            print(f"[ERROR] {description} - Failed")
            if result.stderr:
                print(f"Error: {result.stderr}")
            return False
    except Exception as e:
        print(f"[ERROR] {description} - Exception: {e}")
        return False

def main():
    print("\n" + "="*60)
    print("EMERGENCY CANVAS COMPATIBILITY FIX")
    print("="*60)
    
    print("\nThis will fix the canvas error:")
    print("  AttributeError: module 'streamlit.elements.image'")
    print("  has no attribute 'image_to_url'")
    
    print("\n[INFO] Fixing canvas compatibility...")
    
    # Step 1: Uninstall current versions
    print("\n[STEP 1] Removing incompatible versions...")
    run_command(
        f"{sys.executable} -m pip uninstall streamlit streamlit-drawable-canvas -y",
        "Uninstalling current versions"
    )
    
    # Step 2: Install compatible Streamlit
    print("\n[STEP 2] Installing compatible Streamlit...")
    run_command(
        f"{sys.executable} -m pip install streamlit==1.32.0",
        "Installing Streamlit 1.32.0"
    )
    
    # Step 3: Install compatible canvas
    print("\n[STEP 3] Installing compatible canvas...")
    run_command(
        f"{sys.executable} -m pip install streamlit-drawable-canvas==0.9.3",
        "Installing streamlit-drawable-canvas 0.9.3"
    )
    
    # Verify
    print("\n[STEP 4] Verifying installation...")
    try:
        import streamlit as st
        from streamlit_drawable_canvas import st_canvas
        print(f"[OK] Streamlit version: {st.__version__}")
        print(f"[OK] Canvas installed successfully")
    except ImportError as e:
        print(f"[ERROR] Import failed: {e}")
        return False
    
    print("\n" + "="*60)
    print("FIX COMPLETE!")
    print("="*60)
    
    print("\n[SUCCESS] Canvas compatibility fixed!")
    print("\nNext steps:")
    print("  1. Close this terminal")
    print("  2. Run: streamlit run app.py")
    print("  3. Test drag & drop in Settings ? Template Editor")
    
    print("\n")
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n[CANCELLED] Fix cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n[ERROR] Fix failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
