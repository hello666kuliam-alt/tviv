@echo off
setlocal
set "BUILD_SCRIPT=%~dp0build\windows\build.bat"
if not exist "%BUILD_SCRIPT%" (
    echo [ОШИБКА] Не найден файл сборки: "%BUILD_SCRIPT%"
    pause
    exit /b 1
)
call "%BUILD_SCRIPT%" %*
exit /b %errorlevel%
