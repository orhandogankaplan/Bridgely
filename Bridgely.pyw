"""Double-click to start Bridgely without a console window."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VENV = os.path.join(HERE, ".venv", "Scripts", "pythonw.exe")

# Started with the system Python (double-click)? Hand over to the project's own environment.
if os.path.exists(VENV) and os.path.normcase(os.path.abspath(sys.executable)) != os.path.normcase(VENV):
    subprocess.Popen([VENV, os.path.join(HERE, "Bridgely.pyw"), *sys.argv[1:]], cwd=HERE)
    sys.exit(0)

sys.path.insert(0, HERE)
try:
    from bridgely.app import main
except ImportError as exc:
    import ctypes
    ctypes.windll.user32.MessageBoxW(None, f"{exc}\n\ninstall.bat dosyasını çalıştırın / run install.bat", "Bridgely", 0x10)
    sys.exit(1)
sys.exit(main())
