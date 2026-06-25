@echo off
setlocal enabledelayedexpansion
set "ROOT=%~dp0"
:MENU
cls
echo ==========================================
echo       MCP-Toolkit Manager
echo ==========================================
echo  1. Start All Services
echo  2. Stop All Services
echo  3. Start Enscan (Port 8081)
echo  4. Start Dirsearch (Port 8093)
echo  5. Start FOFA (Port 8094)
echo  6. Start TscanPlus SSE (Port 8088)
echo  7. Check Status
echo  8. Exit
echo ==========================================
choice /c 12345678 /n /m "Select [1-8]: "

if errorlevel 8 goto EXIT
if errorlevel 7 goto STATUS
if errorlevel 6 goto START_TSCAN
if errorlevel 5 goto START_FOFA
if errorlevel 4 goto START_DIR
if errorlevel 3 goto START_ENS
if errorlevel 2 goto STOP_ALL
if errorlevel 1 goto START_ALL

:START_ALL
call "%ROOT%start-all.bat"
goto MENU

:STOP_ALL
call "%ROOT%stop-all.bat"
goto MENU

:START_ENS
echo Starting Enscan...
start /b wscript "%ROOT%02-Enscan\start-enscan.vbs"
timeout /t 3 /nobreak >nul
echo Done.
pause
goto MENU

:START_DIR
echo Starting Dirsearch...
start /b wscript "%ROOT%03-Dirsearch\start-dirsearch.vbs"
timeout /t 3 /nobreak >nul
echo Done.
pause
goto MENU

:START_FOFA
echo Starting FOFA...
start /b wscript "%ROOT%05-FOFA\start-fofa.vbs"
timeout /t 3 /nobreak >nul
echo Done.
pause
goto MENU

:START_TSCAN
echo Starting TscanPlus SSE...
start /b "" "%ROOT%04-Tscan\TscanPlus_Win_Amd64.exe" mcp serve -listen 127.0.0.1:8088
timeout /t 3 /nobreak >nul
echo Done.
pause
goto MENU

:STATUS
echo ========================================
echo   Service Status
echo ========================================
for %%p in (8081 8093 8094 8088 16181 11432 10086 10087 10088) do (
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":%%p " ^| findstr "LISTENING" 2^>nul') do (
        set FOUND=1
    )
    if defined FOUND (
        echo   [ON]  Port %%p - LISTENING
        set FOUND=
    ) else (
        echo   [OFF] Port %%p
    )
)
echo ========================================
pause
goto MENU

:EXIT
echo Bye!
exit /b 0
