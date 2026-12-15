"""
MMX Rehabilitation Backend Server Runner
"""
import os
import sys

# Ensure MySQL Python bin directory containing OpenSSL and Python DLLs is added
dll_dir = r"C:\Users\Aadhi\AppData\Local\Programs\MySQL\MySQL Workbench\resources\app\shell\bin"
if os.path.exists(dll_dir):
    try:
        os.add_dll_directory(dll_dir)
    except Exception:
        pass
    os.environ["PATH"] = dll_dir + ";" + os.environ.get("PATH", "")

# Ensure MMX packages and .venv packages are in sys.path
root_dir = r"C:\Academics\XR Project\MMX"
site_packages = os.path.join(root_dir, ".venv", "Lib", "site-packages")
if os.path.exists(site_packages) and site_packages not in sys.path:
    sys.path.insert(0, site_packages)
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

if __name__ == "__main__":
    import uvicorn
    print("Starting MMX Rehabilitation FastAPI on http://0.0.0.0:8000...")
    uvicorn.run("backend.api.main:app", host="0.0.0.0", port=8000, reload=False)
