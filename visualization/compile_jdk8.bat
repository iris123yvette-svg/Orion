@echo off
chcp 65001 >nul
echo ==========================================
echo 当当图书数据分析 - JDK 8 编译运行
echo ==========================================
echo.

REM JDK 8 自带 JavaFX，无需额外配置

echo [1/2] 编译Java文件...
javac -d bin BookAnalysisApp.java DataExporter.java

if errorlevel 1 (
    echo [错误] 编译失败
    pause
    exit /b 1
)

echo [2/2] 启动可视化界面...
java -cp bin BookAnalysisApp

echo.
echo 程序已启动，按任意键退出...
pause >nul
