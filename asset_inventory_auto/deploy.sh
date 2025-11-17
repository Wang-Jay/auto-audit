#!/bin/bash

# 资产盘点自动化系统部署脚本
# 用于快速部署和配置系统

set -e  # 遇到错误立即退出

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查命令是否存在
check_command() {
    if command -v "$1" >/dev/null 2>&1; then
        return 0
    else
        return 1
    fi
}

# 检查Python版本
check_python_version() {
    log_info "检查Python版本..."

    if check_command python3; then
        PYTHON_CMD="python3"
    elif check_command python; then
        PYTHON_CMD="python"
    else
        log_error "未找到Python，请先安装Python 3.8或更高版本"
        exit 1
    fi

    PYTHON_VERSION=$($PYTHON_CMD -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
    REQUIRED_VERSION="3.8"

    if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" = "$REQUIRED_VERSION" ]; then
        log_success "Python版本检查通过: $PYTHON_VERSION"
    else
        log_error "Python版本过低: $PYTHON_VERSION，需要3.8或更高版本"
        exit 1
    fi
}

# 检查系统环境
check_system() {
    log_info "检查系统环境..."

    # 检查操作系统
    OS=$(uname -s)
    log_info "操作系统: $OS"

    # 检查pip
    if check_command pip3; then
        PIP_CMD="pip3"
    elif check_command pip; then
        PIP_CMD="pip"
    else
        log_error "未找到pip，请先安装pip"
        exit 1
    fi

    log_success "pip检查通过"

    # 检查git（可选）
    if check_command git; then
        log_success "Git检查通过"
    else
        log_warning "未安装Git，建议安装以便于版本管理"
    fi
}

# 创建虚拟环境
create_venv() {
    log_info "创建Python虚拟环境..."

    if [ -d "venv" ]; then
        log_warning "虚拟环境已存在，跳过创建"
    else
        $PYTHON_CMD -m venv venv
        log_success "虚拟环境创建成功"
    fi
}

# 激活虚拟环境
activate_venv() {
    log_info "激活虚拟环境..."

    if [ -f "venv/bin/activate" ]; then
        source venv/bin/activate
        log_success "虚拟环境激活成功"
    else
        log_error "虚拟环境激活失败，请检查虚拟环境是否正确创建"
        exit 1
    fi
}

# 安装依赖
install_dependencies() {
    log_info "安装项目依赖..."

    # 升级pip
    pip install --upgrade pip

    # 安装项目依赖
    if [ -f "requirements.txt" ]; then
        pip install -r requirements.txt
        log_success "依赖安装完成"
    else
        log_error "未找到requirements.txt文件"
        exit 1
    fi
}

# 检查配置文件
check_config() {
    log_info "检查配置文件..."

    if [ -f ".env" ]; then
        log_success "找到配置文件.env"

        # 检查API密钥配置
        if grep -q "your_dashscope_api_key_here" .env; then
            log_warning "请配置通义千问VL API密钥 (DASHSCOPE_API_KEY)"
        fi

        if grep -q "your_zhipuai_api_key_here" .env; then
            log_warning "请配置智谱GLM-4V API密钥 (ZHIPUAI_API_KEY)"
        fi

    else
        log_info "复制配置文件模板..."
        if [ -f ".env.example" ]; then
            cp .env.example .env
            log_success "配置文件模板已复制为.env"
            log_warning "请编辑.env文件，配置API密钥和其他设置"
        else
            log_error "未找到配置文件模板.env.example"
            exit 1
        fi
    fi
}

# 创建必要目录
create_directories() {
    log_info "创建必要目录..."

    directories=("logs" "data" "temp" "data/backups")

    for dir in "${directories[@]}"; do
        if [ ! -d "$dir" ]; then
            mkdir -p "$dir"
            log_success "创建目录: $dir"
        fi
    done
}

# 检查浏览器
check_browser() {
    log_info "检查浏览器..."

    # 检查Chrome
    if check_command google-chrome; then
        CHROME_VERSION=$(google-chrome --version)
        log_success "找到Chrome浏览器: $CHROME_VERSION"
    elif check_command chromium-browser; then
        CHROME_VERSION=$(chromium-browser --version)
        log_success "找到Chromium浏览器: $CHROME_VERSION"
    else
        log_warning "未找到Chrome/Chromium浏览器，请手动安装"
    fi
}

# 运行测试
run_tests() {
    log_info "运行系统集成测试..."

    if [ -f "tests/test_integration.py" ]; then
        $PYTHON_CMD tests/test_integration.py
        if [ $? -eq 0 ]; then
            log_success "集成测试通过"
        else
            log_warning "集成测试失败，但系统仍可尝试运行"
        fi
    else
        log_warning "未找到集成测试文件"
    fi
}

# 验证部署
verify_deployment() {
    log_info "验证部署状态..."

    # 检查Python模块导入
    $PYTHON_CMD -c "
try:
    from src.config import config
    from src.utils.logger import setup_logger
    from src.utils.validator import Validator
    from src.utils.file_handler import FileHandler
    print('✅ 所有核心模块导入成功')
except ImportError as e:
    print(f'❌ 模块导入失败: {e}')
    exit(1)
"

    if [ $? -eq 0 ]; then
        log_success "部署验证成功"
    else
        log_error "部署验证失败"
        exit 1
    fi
}

# 显示部署信息
show_deployment_info() {
    echo ""
    echo "============================================="
    echo "🎉 资产盘点自动化系统部署完成！"
    echo "============================================="
    echo ""
    echo "📁 项目目录: $(pwd)"
    echo "🐍 Python版本: $PYTHON_VERSION"
    echo "📦 虚拟环境: $(pwd)/venv"
    echo "⚙️  配置文件: $(pwd)/.env"
    echo ""
    echo "🚀 启动命令:"
    echo "   # 激活虚拟环境"
    echo "   source venv/bin/activate"
    echo ""
    echo "   # 运行系统"
    echo "   python run.py"
    echo ""
    echo "📚 更多信息:"
    echo "   - 使用文档: README.md"
    echo "   - 部署指南: DEPLOYMENT.md"
    echo "   - 配置文件: .env"
    echo ""
    echo "⚠️  重要提醒:"
    echo "   1. 请确保已配置正确的API密钥"
    echo "   2. 请检查网站登录信息是否正确"
    echo "   3. 建议首次运行时使用有头模式以便观察"
    echo ""
}

# 主函数
main() {
    echo "============================================="
    echo "🚀 资产盘点自动化系统部署脚本"
    echo "============================================="
    echo ""

    # 检查是否在正确的目录
    if [ ! -f "requirements.txt" ] || [ ! -f "src/main.py" ]; then
        log_error "请在项目根目录运行此脚本"
        exit 1
    fi

    # 执行部署步骤
    check_python_version
    check_system
    create_venv
    activate_venv
    install_dependencies
    check_config
    create_directories
    check_browser
    run_tests
    verify_deployment
    show_deployment_info

    log_success "部署完成！"
}

# 处理中断信号
trap 'log_warning "部署被用户中断"; exit 1' INT TERM

# 运行主函数
main "$@"