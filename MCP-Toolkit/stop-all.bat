@echo off
echo ========================================
echo   MCP-Toolkit - Stop All Services
echo ========================================
echo.

echo Stopping Enscan...
taskkill /f /im enscan.exe >nul 2>&1 && echo   [OK] Enscan stopped || echo   [--] Enscan was not running

echo Stopping Dirsearch (Port 8093)...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8093 ^| findstr LISTENING 2^>nul') do taskkill /PID %%a /F >nul 2>&1
echo   [OK] Dirsearch stopped

echo Stopping FOFA (Port 8094)...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8094 ^| findstr LISTENING 2^>nul') do taskkill /PID %%a /F >nul 2>&1
echo   [OK] FOFA stopped

echo Stopping TscanPlus (Port 8088)...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8088 ^| findstr LISTENING 2^>nul') do taskkill /PID %%a /F >nul 2>&1
echo   [OK] TscanPlus stopped

echo Stopping Fine-ICP + icpApi...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :16181 ^| findstr LISTENING 2^>nul') do taskkill /PID %%a /F >nul 2>&1
taskkill /f /im icpApi.exe >nul 2>&1
taskkill /f /im python.exe /fi "WINDOWTITLE eq fine_mcp*" >nul 2>&1
echo   [OK] Fine-ICP stopped

echo Stopping Yakit...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :11432 ^| findstr LISTENING 2^>nul') do taskkill /PID %%a /F >nul 2>&1
echo   [OK] Yakit stopped (if running)

echo.
echo ========================================
echo   All services stopped!
echo ========================================
pause
