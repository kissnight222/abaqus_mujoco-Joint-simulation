@echo off
REM Copy to configure.local.cmd, edit paths, then run in cmd.exe.
set "ABAQUS_COMMAND=C:\SIMULIA\Commands\abaqus.bat"
set "VS_VCVARSALL=C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvarsall.bat"
set "ONEAPI_VARS=C:\Program Files (x86)\Intel\oneAPI\setvars.bat"
call mj_abq_demo\compiler\check.cmd
