@echo off
REM 资产盘点自动化系统Windows部署脚本
REM 用于快速部署和配置系统

setlocal enabledelayedexpansion

echo =============================================
echo 🚀 资产盘点自动化系统部署脚本 (Windows)
echo =============================================
echo.

REM 检查Python
echo [INFO] 检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] 未找到Python，请先安装Python 3.8或更高版本
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [SUCCESS] Python版本: %PYTHON_VERSION%

REM 检查pip
echo [INFO] 检查pip...
pip --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] 未找到pip，请检查Python安装
    pause
    exit /b 1
)
echo [SUCCESS] pip检查通过

REM 创建虚拟环境
echo [INFO] 创建Python虚拟环境...
if not exist "venv" (
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] 虚拟环境创建失败
        pause
        exit /b 1
    )
    echo [SUCCESS] 虚拟环境创建成功
) else (
    echo [WARNING] 虚拟环境已存在，跳过创建
)

REM 激活虚拟环境
echo [INFO] 激活虚拟环境...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERROR] 虚拟环境激活失败
    pause
    exit /b 1
)
echo [SUCCESS] 虚拟环境激活成功

REM 升级pip
echo [INFO] 升级pip...
python -m pip install --upgrade pip

REM 安装依赖
echo [INFO] 安装项目依赖...
if exist "requirements.txt" (
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] 依赖安装失败
        pause
        exit /b 1
    )
    echo [SUCCESS] 依赖安装完成
) else (
    echo [ERROR] 未找到requirements.txt文件
    pause
    exit /b 1
)

REM 检查配置文件
echo [INFO] 检查配置文件...
if exist ".env" (
    echo [SUCCESS] 找到配置文件.env

    REM 检查API密钥配置
    findstr /C:"your_dashscope_api_key_here" .env >nul
    if not errorlevel 1 (
        echo [WARNING] 请配置通义千问VL API密钥 (DASHSCOPE_API_KEY)
    )

    findstr /C:"your_zhipuai_api_key_here" .env >nul
    if not errorlevel 1 (
        echo [WARNING] 请配置智谱GLM-4V API密钥 (ZHIPUAI_API_KEY)
    )
) else (
    if exist ".env.example" (
        echo [INFO] 复制配置文件模板...
        copy .env.example .env >nul
        echo [SUCCESS] 配置文件模板已复制为.env
        echo [WARNING] 请编辑.env文件，配置API密钥和其他设置
    ) else (
        echo [ERROR] 未找到配置文件模板.env.example
        pause
        exit /b 1
    )
)

REM 创建必要目录
echo [INFO] 创建必要目录...
if not exist "logs" mkdir logs
if not exist "data" mkdir data
if not exist "temp" mkdir temp
if not exist "data\backups" mkdir data\backups
echo [SUCCESS] 目录创建完成

REM 检查Chrome浏览器
echo [INFO] 检查浏览器...
chrome --version >nul 2>&1
if not errorlevel 1 (
    for /f "tokens=*" %%i in ('chrome --version 2^>nul') do set CHROME_VERSION=%%i
    echo [SUCCESS] 找到Chrome浏览器: !CHROME_VERSION!
) else (
    echo [WARNING] 未找到Chrome浏览器，请手动安装Google Chrome
)

REM 运行测试
echo [INFO] 运行系统集成测试...
if exist "tests\test_integration.py" (
    python tests\test_integration.py
    if errorlevel 1 (
        echo [WARNING] 集成测试失败，但系统仍可尝试运行
    ) else (
        echo [SUCCESS] 集成测试通过
    )
) else (
    echo [WARNING] 未找到集成测试文件
)

REM 验证部署
echo [INFO] 验证部署状态...
python -c "
try:
    from src.config import config
    from src.utils.logger import setup_logger
    from src.utils.validator import Validator
    from src.utils.file_handler import FileHandler
    print('✅ 所有核心模块导入成功')
except ImportError as e:
    print(f'❌ 模块导入失败: {e}')
    exit(1)
" 2>nul

if errorlevel 1 (
    echo [ERROR] 部署验证失败
    pause
    exit /b 1
) else (
    echo [SUCCESS] 部署验证成功
)

REM 显示部署信息
echo.
echo =============================================
echo 🎉 资产盘点自动化系统部署完成！
echo =============================================
echo.
echo 📁 项目目录: %CD%
echo 🐍 Python版本: %PYTHON_VERSION%
echo 📦 虚拟环境: %CD%\venv
echo ⚙️  配置文件: %CD%\.env
echo.
echo 🚀 启动命令:
echo    1. 激活虚拟环境:
echo       venv\Scripts\activate.bat
echo.
echo    2. 运行系统:
echo       python run.py
echo.
echo 📚 更多信息:
echo    - 使用文档: README.md
echo    - 部署指南: DEPLOYMENT.md
echo    - 配置文件: .env
echo.
echo ⚠️  重要提醒:
echo    1. 请确保已配置正确的API密钥
echo    2. 请检查网站登录信息是否正确
echo    3. 建议首次运行时使用有头模式以便观察
echo.

echo [SUCCESS] 部署完成！
echo.
echo 按任意键启动系统，或按Ctrl+C退出...
pause >nul

REM 尝试启动系统
echo.
echo 🚀 正在启动资产盘点自动化系统...
python run.py

pause