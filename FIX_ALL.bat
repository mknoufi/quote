@echo off
echo ========================================
echo EMERGENCY CANVAS FIX - ONE CLICK
echo ========================================
echo.
echo This will fix the canvas error by:
echo 1. Downgrading Streamlit to 1.32.0
echo 2. Installing compatible canvas 0.9.3
echo 3. Fixing deprecation warnings
echo.
pause

echo.
echo [STEP 1] Fixing canvas versions...
python fix_canvas_emergency.py

echo.
echo [STEP 2] Fixing deprecation warnings...
python fix_width_deprecation.py

echo.
echo ========================================
echo FIX COMPLETE!
echo ========================================
echo.
echo Next: Run 'streamlit run app.py'
echo.
pause
