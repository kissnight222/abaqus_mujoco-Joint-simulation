@echo off
if not defined ABAQUS_COMMAND set "ABAQUS_COMMAND=abaqus"
if defined VS_VCVARSALL call "%VS_VCVARSALL%" x64
if errorlevel 1 exit /b 1
if defined ONEAPI_VARS call "%ONEAPI_VARS%"
if errorlevel 1 exit /b 1
where ifx
if errorlevel 1 exit /b 1
where cl
if errorlevel 1 exit /b 1
REM ABAQUS_VERIFY
call "%ABAQUS_COMMAND%" verify -user_exp
