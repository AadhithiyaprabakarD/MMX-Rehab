@echo off
set "PATH=C:\Users\Aadhi\AppData\Local\Programs\MySQL\MySQL Workbench\resources\app\shell\bin;%PATH%"
set "PYTHONPATH=C:\Academics\XR Project\MMX;C:\Academics\XR Project\MMX\.venv\Lib\site-packages"
"C:\Users\Aadhi\AppData\Local\Programs\MySQL\MySQL Workbench\resources\app\shell\lib\Python3.13\python.exe" -m unittest backend.tests.test_api_hardening backend.tests.test_database -v
