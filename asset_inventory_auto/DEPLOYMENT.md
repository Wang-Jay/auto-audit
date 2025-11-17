# 部署指南

## 📋 部署要求

### 系统要求
- **操作系统**: Windows 10+, macOS 10.14+, Ubuntu 18.04+
- **Python版本**: Python 3.8 或更高版本
- **内存**: 至少 4GB RAM
- **存储空间**: 至少 2GB 可用空间
- **网络**: 稳定的互联网连接

### 浏览器要求
- **Google Chrome**: 版本 90 或更高（推荐）
- **Firefox**: 版本 88 或更高（备选）

### API服务要求
- **通义千问VL**: 需要有效的阿里云DashScope API密钥
- **智谱GLM-4V**: 需要有效的智谱AI API密钥

## 🚀 快速部署

### 1. 环境准备

```bash
# 检查Python版本
python --version

# 如果版本低于3.8，请升级Python
```

### 2. 下载项目

```bash
# 方式1: 如果有Git
git clone <项目仓库地址>
cd asset_inventory_auto

# 方式2: 直接下载ZIP包并解压
```

### 3. 创建虚拟环境（推荐）

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### 4. 安装依赖

```bash
# 安装项目依赖
pip install -r requirements.txt

# 如果安装依赖时遇到问题，可以尝试升级pip
pip install --upgrade pip
pip install -r requirements.txt
```

### 5. 配置API密钥

```bash
# 复制配置文件模板
cp .env.example .env

# 编辑配置文件
nano .env  # Linux/macOS
# 或者使用记事本编辑 .env 文件
```

**重要配置项：**
```bash
# 通义千问VL API密钥（必需）
DASHSCOPE_API_KEY=your_dashscope_api_key_here

# 智谱GLM-4V API密钥（必需）
ZHIPUAI_API_KEY=your_zhipuai_api_key_here

# 网站登录信息（根据实际情况修改）
EPANDIAN_USERNAME=your_username
EPANDIAN_PASSWORD=your_password

# 浏览器配置
BROWSER_TYPE=chrome
HEADLESS_MODE=false

# 日志配置
LOG_LEVEL=INFO
```

### 6. 获取API密钥

#### 通义千问VL
1. 访问：https://dashscope.console.aliyun.com/
2. 注册/登录阿里云账号
3. 开通DashScope服务
4. 在控制台获取API Key
5. 将API Key填入 `.env` 文件的 `DASHSCOPE_API_KEY`

#### 智谱GLM-4V
1. 访问：https://open.bigmodel.cn/
2. 注册/登录智谱AI账号
3. 申请API使用权限
4. 在控制台获取API Key
5. 将API Key填入 `.env` 文件的 `ZHIPUAI_API_KEY`

### 7. 运行系统

```bash
# 方式1: 使用启动脚本（推荐）
python run.py

# 方式2: 直接运行主程序
python src/main.py
```

## 🔧 高级配置

### 调整处理参数

编辑 `.env` 文件中的以下参数：

```bash
# 批处理大小（每页显示数量）
BATCH_SIZE=100

# 最大重试次数
MAX_RETRY_TIMES=3

# 操作延迟（秒）
MIN_DELAY_SECONDS=2
MAX_DELAY_SECONDS=5

# 页面加载超时（秒）
PAGE_LOAD_TIMEOUT=30

# 元素等待超时（秒）
ELEMENT_WAIT_TIMEOUT=10
```

### 日志配置

```bash
# 日志级别（DEBUG/INFO/WARNING/ERROR）
LOG_LEVEL=INFO

# 日志文件路径
LOG_FILE=logs/inventory.log

# 日志文件最大大小（MB）
MAX_LOG_SIZE_MB=50

# 日志备份数量
BACKUP_COUNT=5
```

### 浏览器配置

```bash
# 浏览器类型（chrome/firefox）
BROWSER_TYPE=chrome

# 无头模式（true/false，后台运行时建议设为true）
HEADLESS_MODE=false
```

## 🧪 测试部署

### 1. 环境检查

```bash
# 运行环境检查
python run.py
# 系统会自动检查Python版本、依赖包、配置文件等
```

### 2. 模块测试

```bash
# 测试配置加载
python -c "from src.config import config; print('配置加载成功')"

# 测试日志模块
python -c "from src.utils.logger import setup_logger; logger = setup_logger('test'); logger.info('日志测试成功')"

# 测试验证器
python -c "from src.utils.validator import Validator; v = Validator(); print('验证器测试成功')"

# 测试文件处理器
python -c "from src.utils.file_handler import FileHandler; f = FileHandler(); print('文件处理器测试成功')"
```

### 3. 集成测试

```bash
# 运行完整的集成测试
python tests/test_integration.py

# 或使用pytest（如果已安装）
pip install pytest
pytest tests/test_integration.py -v
```

## 🚨 故障排除

### 常见问题

#### 1. 浏览器启动失败
```
错误：WebDriver启动失败
解决：
1. 确保Chrome浏览器已安装
2. 更新Chrome到最新版本
3. 重新安装selenium和webdriver-manager
   pip uninstall selenium webdriver-manager
   pip install selenium webdriver-manager
```

#### 2. API密钥错误
```
错误：API密钥无效或已过期
解决：
1. 检查.env文件中的API密钥是否正确
2. 确认API密钥是否激活且有足够额度
3. 检查网络连接是否正常
```

#### 3. 网页元素定位失败
```
错误：未找到页面元素
解决：
1. 检查网页是否有更新
2. 确认网站URL是否正确
3. 适当增加页面加载超时时间
4. 检查是否需要处理验证码或其他安全措施
```

#### 4. 图片识别失败
```
错误：无法识别资产编码
解决：
1. 检查图片质量和清晰度
2. 确认图片中确实包含资产编码
3. 尝试调整提示词或模型参数
4. 检查API调用额度是否充足
```

#### 5. 内存或性能问题
```
错误：程序运行缓慢或崩溃
解决：
1. 减少BATCH_SIZE参数
2. 增加操作延迟时间
3. 关闭其他占用内存的程序
4. 定期清理临时文件和日志
```

### 日志分析

#### 查看实时日志
```bash
# 实时查看主日志
tail -f logs/inventory.log

# 实时查看系统日志
tail -f logs/system.log
```

#### 常见日志关键词
- `ERROR`: 错误信息，需要关注
- `WARNING`: 警告信息，可能影响功能
- `API调用`: API调用情况
- `图片识别`: 图片识别结果
- `浏览器操作`: 页面操作状态

### 性能优化

#### 1. 网络优化
- 使用稳定的网络连接
- 考虑使用代理服务器
- 适当调整超时时间

#### 2. 处理优化
- 根据系统性能调整批处理大小
- 优化图片质量和尺寸
- 使用无头模式提高性能

#### 3. 资源管理
- 定期清理临时文件
- 管理日志文件大小
- 监控磁盘空间使用

## 📊 监控和维护

### 状态监控

定期检查以下指标：
- API调用成功率
- 图片识别准确率
- 处理速度和效率
- 系统资源使用情况

### 数据备份

重要数据定期备份：
- 配置文件（.env）
- 处理状态数据（data目录）
- 日志文件（logs目录）

```bash
# 创建备份脚本
#!/bin/bash
BACKUP_DIR="backup_$(date +%Y%m%d_%H%M%S)"
mkdir $BACKUP_DIR
cp .env $BACKUP_DIR/
cp -r data $BACKUP_DIR/
cp -r logs $BACKUP_DIR/
echo "备份完成: $BACKUP_DIR"
```

### 更新升级

1. 备份当前版本数据
2. 下载新版本代码
3. 更新依赖包
4. 迁移配置文件
5. 运行测试验证
6. 部署新版本

## 📞 技术支持

如果遇到部署问题：

1. **检查日志**: 查看 `logs/system.log` 获取详细错误信息
2. **运行测试**: 执行 `python tests/test_integration.py` 诊断问题
3. **查看文档**: 参考 README.md 和其他文档
4. **环境验证**: 确保所有要求都已满足

---

部署完成后，系统就可以自动进行资产盘点工作了！