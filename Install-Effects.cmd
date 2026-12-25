@echo off
setlocal
cd /d "%~dp0"
py -3.10 -m venv effects || python -m venv effects || goto fail
effects\Scripts\python.exe -c "import sys; assert sys.version_info[:2]==(3,10) and sys.maxsize>2**32" || goto fail
effects\Scripts\python.exe -m pip install numpy==1.26.4 opencv-python==4.11.0.86 glfw moderngl windows-capture==2.0.1 || goto fail
effects\Scripts\python.exe -c "import numpy,cv2,glfw,moderngl,windows_capture" || goto fail
echo Effects installed.
pause
exit /b 0
:fail
echo Installation failed. Check Python 3.10 x64 and your internet connection.
pause
exit /b 1
