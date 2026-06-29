@echo off
chcp 65001 >nul
echo ==========================================
echo 当当图书数据分析可视化 - 编译运行脚本
echo ==========================================
echo.

REM 检查Java环境
java -version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Java环境，请安装JDK 11或更高版本
    pause
    exit /b 1
)

echo [1/4] 检查JavaFX库...

REM JavaFX路径设置（根据你的安装位置修改）
set JAVAFX_PATH=C:\javafx-sdk-17.0.2\lib

if not exist "%JAVAFX_PATH%" (
    echo [警告] 未找到JavaFX库: %JAVAFX_PATH%
    echo 请下载JavaFX SDK并修改脚本中的JAVAFX_PATH变量
    echo 下载地址: https://gluonhq.com/products/javafx/
    pause
    exit /b 1
)

echo [2/4] 编译Java文件...

REM 创建输出目录
if not exist bin mkdir bin

REM 编译Java文件
javac --module-path "%JAVAFX_PATH%" --add-modules javafx.controls,javafx.web -d bin BookAnalysisApp.java DataExporter.java

if errorlevel 1 (
    echo [错误] 编译失败
    pause
    exit /b 1
)

echo [3/4] 导出HDFS数据...
cd bin
java DataExporter
cd ..

echo [4/4] 启动可视化界面...
java --module-path "%JAVAFX_PATH%" --add-modules javafx.controls,javafx.web -cp bin BookAnalysisApp

echo.
echo 程序已启动，按任意键退出...
pause >nul
