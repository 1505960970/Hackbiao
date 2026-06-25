@echo off
setlocal enabledelayedexpansion
set "ROOT=%~dp0"

echo ========================================
echo   MCP-Toolkit - Start All Services
echo ========================================
echo.

:: 1. Enscan
echo [1/6] Starting Enscan (Port 8081)...
start /b wscript "%ROOT%02-Enscan\start-enscan.vbs"
timeout /t 2 /nobreak >nul

:: 2. Dirsearch
echo [2/6] Starting Dirsearch (Port 8093)...
start /b wscript "%ROOT%03-Dirsearch\start-dirsearch.vbs"
timeout /t 2 /nobreak >nul

:: 3. FOFA
echo [3/6] Starting FOFA (Port 8094)...
start /b wscript "%ROOT%05-FOFA\start-fofa.vbs"
timeout /t 2 /nobreak >nul

:: 4. Fine-ICP (Python, non-blocking)
echo [4/6] Starting Fine-ICP (Port 16181)...
start /b python "%ROOT%01-ICP\fine_mcp_server.py"
timeout /t 3 /nobreak >nul

:: 5. TscanPlus (SSE mode)
echo [5/6] Starting TscanPlus (Port 8088)...
start /b "" "%ROOT%04-Tscan\TscanPlus_Win_Amd64.exe" mcp serve -listen 127.0.0.1:8088
timeout /t 3 /nobreak >nul

echo.
echo [6/6] Yakit - Please start manually in Yakit desktop app (Port 11432)
echo.
echo ========================================
echo   Verifying Services...
echo ========================================

:: Check ports
echo Checking Enscan (8081)...
netstat -ano | findstr ":8081" | findstr "LISTENING" >nul && echo   [OK] Enscan running || echo   [!!] Enscan not found

echo Checking Dirsearch (8093)...
netstat -ano | findstr ":8093" | findstr "LISTENING" >nul && echo   [OK] Dirsearch running || echo   [!!] Dirsearch not found

echo Checking FOFA (8094)...
netstat -ano | findstr ":8094" | findstr "LISTENING" >nul && echo   [OK] FOFA running || echo   [!!] FOFA not found

echo Checking TscanPlus (8088)...
netstat -ano | findstr ":8088" | findstr "LISTENING" >nul && echo   [OK] TscanPlus running || echo   [!!] TscanPlus not found

echo Checking Fine-ICP (16181)...
netstat -ano | findstr ":16181" | findstr "LISTENING" >nul && echo   [OK] Fine-ICP running || echo   [!!] Fine-ICP not found

echo.
echo ========================================
echo   All services started!
echo ========================================
pause
