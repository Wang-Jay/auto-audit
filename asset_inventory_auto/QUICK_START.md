# 🚀 快速开始指南

## 一键部署（推荐）

### Linux/macOS 用户
```bash
# 1. 进入项目目录
cd asset_inventory_auto

# 2. 运行部署脚本
./deploy.sh

# 3. 配置API密钥（编辑.env文件）
nano .env

# 4. 启动系统
source venv/bin/activate
python run.py
```

### Windows 用户
```cmd
# 1. 进入项目目录
cd asset_inventory_auto

# 2. 运行部署脚本
deploy.bat

# 3. 配置API密钥（编辑.env文件）
notepad .env

# 4. 启动系统
venv\Scripts\activate.bat
python run.py
```

## 🔑 获取API密钥

### 通义千问VL（阿里云）
1. 访问：https://dashscope.console.aliyun.com/
2. 注册/登录阿里云账号
3. 开通DashScope服务（有免费额度）
4. 在控制台获取API Key
5. 复制API Key到.env文件的`DASHSCOPE_API_KEY`

### 智谱GLM-4V（智谱AI）
1. 访问：https://open.bigmodel.cn/
2. 注册/登录智谱AI账号
3. 申请API使用权限（有免费额度）
4. 在控制台获取API Key
5. 复制API Key到.env文件的`ZHIPUAI_API_KEY`

## ⚙️ 配置文件设置

编辑`.env`文件，设置以下关键配置：

```bash
# API密钥（必需）
DASHSCOPE_API_KEY=你的通义千问API密钥
ZHIPUAI_API_KEY=你的智谱AI API密钥

# 网站登录信息
EPANDIAN_USERNAME=your_username
EPANDIAN_PASSWORD=your_password

# 浏览器设置
BROWSER_TYPE=chrome
HEADLESS_MODE=false  # 首次使用建议设为false

# 处理参数
BATCH_SIZE=100
MIN_DELAY_SECONDS=2
MAX_DELAY_SECONDS=5
```

## 🎯 运行系统

### 方式1：交互式运行（推荐新手）
```bash
python run.py
```
系统会显示详细的启动界面和配置信息，并引导您完成操作。

### 方式2：直接运行
```bash
python src/main.py
```
直接启动主程序，适合熟悉系统的用户。

## 📊 系统工作流程

1. **自动登录**：系统自动登录易盘点网站
2. **页面导航**：跳转到资产盘点详情页面
3. **设置筛选**：自动设置"已盘"+"未审核"筛选条件
4. **批量处理**：
   - 点击查看图片
   - 使用双模型识别图片中的资产编码
   - 与网页中的编码进行比对
   - 编码一致→点击"审批通过"
   - 编码不一致→点击"下一条资产"
5. **自动跳转**：等待网页自动跳转到下一个资产
6. **循环处理**：重复步骤4-5直到本批100个处理完成

## 📋 监控和管理

### 查看实时日志
```bash
# Linux/macOS
tail -f logs/inventory.log

# Windows
type logs\inventory.log
```

### 查看处理状态
处理状态保存在`data/`目录中，包括：
- 当前处理进度
- 成功/失败统计
- 错误信息记录

### 断点续传
如果程序中断，重新运行时会自动询问是否从上次位置继续。

## ⚠️ 常见问题

### Q: 浏览器启动失败？
A:
1. 确保已安装Chrome浏览器
2. 更新Chrome到最新版本
3. 重新运行部署脚本

### Q: API密钥错误？
A:
1. 检查.env文件中的API密钥是否正确复制
2. 确认API密钥已激活且有可用额度
3. 检查网络连接是否正常

### Q: 图片识别不准确？
A:
1. 检查网站图片是否清晰
2. 系统会自动尝试两个模型
3. 如果都识别失败，会自动跳过该资产

### Q: 程序运行缓慢？
A:
1. 适当增加延迟时间（修改.env中的MIN_DELAY_SECONDS）
2. 检查网络连接质量
3. 关闭其他占用系统资源的程序

### Q: 如何停止程序？
A:
1. 按Ctrl+C即可优雅停止
2. 系统会自动保存当前进度
3. 下次运行时可选择继续处理

## 🎉 成功运行标志

当您看到以下输出时，说明系统正在正常工作：

```
╔══════════════════════════════════════════════════════════════╗
║                资产盘点自动化系统 v1.0.0                        ║
╚══════════════════════════════════════════════════════════════╝

[INFO] 浏览器启动成功
[INFO] 登录成功
[INFO] 成功到达资产盘点详情页面
[INFO] 开始批量处理资产...
[INFO] 开始处理资产: ASSET001
[INFO] 图片识别成功: ASSET001 - 图片1 - 通义千问VL - ABC123456 - 高
[INFO] 编码比对: ASSET001 - 网页编码:ABC123456 - 识别编码:['ABC123456(通义千问VL)'] - ✅ 匹配
[INFO] 资产处理完成: ASSET001 - ✅ 成功 - 审批通过 - 耗时15.23s
```

## 📞 需要帮助？

如果遇到问题：

1. **查看日志**：检查`logs/system.log`获取详细错误信息
2. **运行测试**：执行`python tests/test_integration.py`诊断问题
3. **查看文档**：阅读`README.md`和`DEPLOYMENT.md`
4. **检查配置**：确认`.env`文件中的所有配置项都正确设置

---

🎉 **恭喜！现在您可以开始使用资产盘点自动化系统了！**