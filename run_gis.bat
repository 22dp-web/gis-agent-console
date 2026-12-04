@echo off
chcp 65001 >nul
rem 固定使用 gis 环境，避免用错解释器（DLL 报错多半就是这个原因）
set "CONDA_PREFIX=D:/Miniforge3/envs/gis"
set "GDAL_DATA=D:/Miniforge3/envs/gis/Library/share/gdal"
set "PROJ_LIB=D:/Miniforge3/envs/gis/Library/share/proj"
set "PATH=D:/Miniforge3/envs/gis;D:/Miniforge3/envs/gis/Library/bin;%PATH%"
"D:/Miniforge3/envs/gis/python.exe" %*
