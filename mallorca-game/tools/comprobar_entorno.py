"""Comprueba que estan las herramientas del proyecto."""
import importlib.metadata as md
import shutil
import subprocess
import sys

ok = sys.version_info >= (3, 10)
print(f"[{'OK' if ok else 'FALTA'}] Python {sys.version.split()[0]} (minimo 3.10)")
for lib in ("numpy", "shapely", "pyproj", "pillow", "requests"):
    try:
        print(f"[OK] {lib} {md.version(lib)}")
    except md.PackageNotFoundError:
        ok = False
        print(f"[FALTA] {lib}: pip install -r tools/requirements.txt")
godot = shutil.which("godot") or shutil.which("godot4")
version = subprocess.run([godot, "--version"], capture_output=True, text=True).stdout.strip() if godot else ""
if version.startswith("4."):
    print(f"[OK] Godot {version}")
else:
    ok = False
    print("[FALTA] Godot 4" + (f" (hay {version})" if version else ""))
sys.exit(0 if ok else 1)
