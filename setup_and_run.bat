@echo off
REM ============================================================
REM  YOLO Drone HUD  -  setup + run  (Windows CMD)
REM  Put this file inside the project folder, then run it.
REM ============================================================
where python >nul 2>nul || (echo [X] Python not installed & pause & exit /b 1)

python -m venv venv
call venv\Scripts\activate.bat

pip install --upgrade pip
pip install -r requirements.txt

REM  --source 0 = webcam  |  video file:  python main.py --source video.mp4
python main.py --source 0
pause
