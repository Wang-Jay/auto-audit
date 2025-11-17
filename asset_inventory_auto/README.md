# 资产盘点自动化系统

基于双模型大图像识别的智能盘点工具，自动完成易盘点网站的资产盘点工作。

## 🚀 主要功能

- **自动登录**：自动登录易盘点网站
- **智能筛选**：设置筛选条件为"已盘"+"未审核"
- **批量处理**：每页显示100条记录进行批量处理
- **双模型识别**：使用通义千问VL和智谱GLM-4V互备识别资产编码
- **智能比对**：自动比对图片编码与系统记录
- **自动操作**：编码一致则审批通过，不一致则跳过下一条
- **断点续传**：支持中断后继续处理
- **详细日志**：完整的操作记录和错误追踪

## 📋 系统要求

- Python 3.8+
- Chrome浏览器（或Firefox）
- 稳定的网络连接

## 🛠️ 安装步骤

### 1. 克隆项目
```bash
git clone <项目地址>
cd asset_inventory_auto
```

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

### 3. 配置API密钥
```bash
# 复制配置文件模板
cp .env.example .env

# 编辑.env文件，填入API密钥
nano .env  # 或使用其他编辑器
```

#### 获取API密钥：

**通义千问VL（阿里云）：**
1. 访问：https://dashscope.console.aliyun.com/
2. 注册/登录阿里云账号
3. 开通DashScope服务
4. 获取API Key并填入`DASHSCOPE_API_KEY`

**智谱GLM-4V（智谱AI）：**
1. 访问：https://open.bigmodel.cn/
2. 注册/登录智谱AI账号
3. 申请API使用权限
4. 获取API Key并填入`ZHIPUAI_API_KEY`

### 4. 运行程序
```bash
python run.py
```

## 📁 项目结构

```
asset_inventory_auto/
├── src/                      # 源代码目录
│   ├── config.py            # 配置管理
│   ├── browser/             # 浏览器自动化模块
│   ├── vision/              # 图像识别模块
│   ├── core/                # 核心业务逻辑
│   ├── utils/               # 工具函数
│   └── main.py              # 程序入口
├── tests/                   # 测试文件
├── logs/                    # 运行日志
├── data/                    # 状态保存数据
├── temp/                    # 临时文件
├── requirements.txt         # 依赖包列表
├── .env.example            # 配置文件模板
├── run.py                  # 启动脚本
└── README.md               # 使用说明
```

## ⚙️ 配置说明

编辑`.env`文件可调整以下配置：

```bash
# 大模型API配置
DASHSCOPE_API_KEY=your_dashscope_api_key
ZHIPUAI_API_KEY=your_zhipuai_api_key

# 网站登录信息
EPANDIAN_USERNAME=your_username
EPANDIAN_PASSWORD=your_password

# 浏览器配置
BROWSER_TYPE=chrome
HEADLESS_MODE=false
PAGE_LOAD_TIMEOUT=30

# 处理配置
BATCH_SIZE=100
MAX_RETRY_TIMES=3
MIN_DELAY_SECONDS=2
MAX_DELAY_SECONDS=5
```

## 🔧 使用方法

### 基本使用
1. 确保配置文件正确设置
2. 运行`python run.py`
3. 程序将自动完成以下步骤：
   - 登录易盘点网站
   - 导航到盘点详情页面
   - 设置筛选条件
   - 开始批量处理资产

### 断点续传
- 程序会自动保存处理进度
- 如果程序中断，重新运行即可从上次位置继续
- 进度信息保存在`data/`目录中

### 查看日志
- 实时日志：控制台输出
- 详细日志：`logs/inventory.log`
- 系统日志：`logs/system.log`

## 🐛 常见问题

### 1. API密钥错误
```
错误：API密钥无效或已过期
解决：检查.env文件中的API密钥是否正确
```

### 2. 浏览器启动失败
```
错误：WebDriver启动失败
解决：确保Chrome浏览器已安装且版本不过旧
```

### 3. 网络连接问题
```
错误：页面加载超时
解决：检查网络连接，适当增加超时时间
```

### 4. 图片识别失败
```
错误：无法识别资产编码
解决：程序会自动尝试备用模型，仍失败则跳过
```

## 📊 性能优化建议

1. **并发处理**：适当调整延迟时间，提高处理效率
2. **图片质量**：确保网站图片清晰度良好
3. **网络稳定**：使用稳定的网络环境
4. **资源监控**：监控系统资源使用情况

## 🛡️ 安全注意事项

1. **API密钥安全**：不要将.env文件提交到代码仓库
2. **密码保护**：定期更换登录密码
3. **网络安全**：在安全的网络环境中运行
4. **数据备份**：定期备份处理数据

## 📞 技术支持

如遇到问题，请提供以下信息：
1. 错误日志（logs/system.log）
2. 配置信息（隐藏敏感信息）
3. 操作步骤和环境信息

## 📄 许可证

本项目仅供学习和合法用途使用。

---

作者：浮浮酱
版本：1.0.0
更新时间：2024年