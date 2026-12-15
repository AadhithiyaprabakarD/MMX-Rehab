@echo off
set "PATH=C:\Users\Aadhi\AppData\Local\Programs\MySQL\MySQL Workbench\resources\app\shell\bin;%PATH%"
set "PYTHONPATH=C:\Academics\XR Project\MMX;C:\Academics\XR Project\MMX\.venv\Lib\site-packages"
"C:\Users\Aadhi\AppData\Local\Programs\MySQL\MySQL Workbench\resources\app\shell\lib\Python3.13\python.exe" -m backend.tests.goniometer_benchmark %*
