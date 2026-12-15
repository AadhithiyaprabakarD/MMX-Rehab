@echo off
set "OPENBLAS_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "PATH=C:\Users\Aadhi\AppData\Local\Programs\MySQL\MySQL Workbench\resources\app\shell\bin;%PATH%"
"C:\Users\Aadhi\AppData\Local\Programs\MySQL\MySQL Workbench\resources\app\shell\lib\Python3.13\python.exe" "C:\Academics\XR Project\MMX\backend\run_server.py"
