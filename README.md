# 小区停车场收费管理系统

一个基于 Python Flask + MySQL 的简易小区停车场收费管理系统，主打简单易用、操作便捷。

## 功能特点

- 🚗 **车辆进出登记** - 简单快捷的车牌输入，自动分配车位
- 📊 **实时车位展示** - 首页实时显示剩余车位、已用车位和总车位
- 💰 **自动计时计费** - 精确计算停车时长和费用
- 📋 **缴费记录查询** - 支持分页查看历史缴费记录
- 🚦 **车位管理** - 查看所有车位的实时状态
- 🎨 **美观界面** - 响应式设计，支持移动端

## 技术栈

- **后端**: Python 3.8+
- **Web框架**: Flask 3.0
- **数据库**: MySQL 5.7+
- **前端**: HTML5 + CSS3 (纯原生，无框架)

## 项目结构

```
parking-system/
├── app.py                 # Flask应用主入口
├── config.py              # 配置文件
├── init_db.py             # 数据库初始化脚本
├── requirements.txt       # Python依赖包
├── .env.example           # 环境变量示例
├── README.md              # 项目说明文档
├── static/
│   └── css/
│       └── style.css      # 样式文件
└── templates/
    ├── base.html          # 基础模板
    ├── index.html         # 首页
    ├── entry.html         # 车辆入场页面
    ├── exit.html          # 车辆出场页面
    ├── payment.html       # 缴费确认页面
    ├── records.html       # 缴费记录页面
    └── spots.html         # 车位管理页面
```

## 数据库设计

系统包含三张核心数据表：

### 1. parking_spots (车位表)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键，自增 |
| spot_number | VARCHAR(10) | 车位号（如A001） |
| spot_type | VARCHAR(20) | 车位类型（普通/VIP/无障碍） |
| is_available | BOOLEAN | 是否可用 |
| description | VARCHAR(100) | 描述 |
| created_at | TIMESTAMP | 创建时间 |

### 2. vehicle_entries (车辆进出记录表)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键，自增 |
| plate_number | VARCHAR(20) | 车牌号 |
| entry_time | DATETIME | 入场时间 |
| exit_time | DATETIME | 出场时间 |
| parking_spot_id | INT | 关联车位ID |
| is_paid | BOOLEAN | 是否已缴费 |
| total_amount | DECIMAL(10,2) | 总费用 |

### 3. payment_records (缴费记录表)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键，自增 |
| vehicle_entry_id | INT | 关联车辆记录ID |
| plate_number | VARCHAR(20) | 车牌号 |
| entry_time | DATETIME | 入场时间 |
| exit_time | DATETIME | 出场时间 |
| parking_duration_minutes | INT | 停车时长（分钟） |
| hourly_rate | DECIMAL(10,2) | 每小时费率 |
| total_amount | DECIMAL(10,2) | 总金额 |
| payment_method | VARCHAR(20) | 支付方式 |
| payment_time | TIMESTAMP | 缴费时间 |

## 环境配置步骤

### 1. 安装 MySQL

确保你的电脑已安装 MySQL 5.7 或更高版本。

**Windows系统安装步骤：**
1. 下载 MySQL Community Server: https://dev.mysql.com/downloads/mysql/
2. 运行安装程序，选择 "Developer Default" 或 "Server only"
3. 记住你设置的 root 密码
4. 确保 MySQL 服务正在运行

### 2. 安装 Python

确保安装 Python 3.8 或更高版本已安装。

验证安装：
```bash
python --version
pip --version
```

### 3. 创建项目目录并安装依赖

```bash
# 进入项目目录
cd d:\ai_code\012

# 创建虚拟环境（推荐）
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate

# 安装依赖包
pip install -r requirements.txt
```

### 4. 配置数据库连接

1. 复制 `.env.example` 文件并命名为 `.env`：
```bash
copy .env.example .env
```

2. 编辑 `.env` 文件，根据你的 MySQL 配置修改以下内容：
```
SECRET_KEY=your_secret_key_here
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=你的MySQL密码
MYSQL_DB=parking_system
```

**参数说明：**
- `MYSQL_HOST`: MySQL 服务器地址，本地为 localhost
- `MYSQL_USER`: MySQL 用户名，默认是 root
- `MYSQL_PASSWORD`: 你的 MySQL 密码
- `MYSQL_DB`: 数据库名称，默认 parking_system

### 5. 初始化数据库

运行初始化脚本创建数据库和表：

```bash
python init_db.py
```

成功后会显示：
```
数据库初始化完成！
已创建 100 个车位
```

**说明：**
- 默认创建 100 个车位（可在 `config.py` 中修改 `TOTAL_PARKING_SPOTS`）
- 车位类型分布：
  - 普通车位：每10个中的前8个
  - VIP车位：每10个中的第10个（如A010, A020...）
  - 无障碍车位：每10个中的第5个（如A005, A015...）

### 6. 启动应用

```bash
python app.py
```

成功启动后，你会看到类似以下输出：
```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on all addresses (0.0.0.0)
 * Running on http://127.0.0.1:5000
 * Running on http://192.168.x.x:5000
```

### 7. 访问系统

打开浏览器访问：
- 本地访问：http://127.0.0.1:5000 或 http://localhost:5000
- 局域网访问：http://你的IP地址:5000

## 使用指南

### 首页功能

进入系统后，你会看到：

1. **停车场实时状态**
   - 剩余车位数量
   - 已用车位数量
   - 总车位数量
   - 车位使用率进度条

2. **快捷操作**
   - 车辆入场：登记车辆进入
   - 车辆出场：查询并计算费用
   - 缴费记录：查看历史记录
   - 车位管理：查看所有车位状态

3. **场内车辆列表**
   - 显示当前在场的所有车辆
   - 可直接点击"出场"按钮

### 车辆入场流程

1. 点击首页"车辆入场"或导航栏"车辆入场"
2. 输入车牌号（如：京A12345）
3. 点击"确认入场"
4. 系统自动分配空闲车位
5. 页面提示入场成功

### 车辆出场流程

1. 点击首页"车辆出场"或导航栏"车辆出场"
2. 输入车牌号
3. 点击"查询车辆"
4. 系统显示停车信息和费用明细
5. 选择支付方式（现金/微信/支付宝）
6. 点击"确认缴费并放行"
7. 系统更新车位状态

### 收费规则

- **免费时长**：前30分钟免费
- **收费标准**：超时后 5元/小时
- **计费方式**：
  - 超过免费时长后开始计费
  - 不足1小时按1小时计算
- **示例**：
  - 停车25分钟：免费
  - 停车35分钟：5元（35-30=5分钟，按1小时计费）
  - 停车90分钟：5元×1.5小时 = 7.5元

### 可自定义配置

在 `config.py` 文件中可修改以下配置：

```python
# 每小时收费标准（元）
HOURLY_RATE = 5.00

# 免费停车时长（分钟）
FREE_MINUTES = 30

# 总车位数量
TOTAL_PARKING_SPOTS = 100
```

## 常见问题

### Q1: 连接数据库失败怎么办？

**检查以下几点：**
1. MySQL 服务是否正在运行
   - Windows: 服务 → MySQL → 确保状态为"正在运行"
2. 用户名和密码是否正确
3. 确认 `.env` 文件中的配置与你的 MySQL 配置一致
4. 检查防火墙是否阻止了 MySQL 端口（默认3306）

### Q2: 如何修改车位数量？

1. 打开 `config.py`
2. 修改 `TOTAL_PARKING_SPOTS` 的值
3. 重新运行 `python init_db.py`

**注意：** 重新初始化会清空所有数据！

### Q3: 忘记 MySQL 密码怎么办？

Windows系统重置 MySQL root 密码：
1. 停止 MySQL 服务
2. 以跳过授权表模式启动 MySQL
3. 登录并修改密码
4. 重启 MySQL 服务

详细步骤请参考 MySQL 官方文档。

### Q4: 如何在局域网内访问？

1. 确保你的电脑和其他设备在同一局域网
2. 查看你的电脑 IP 地址：
   ```bash
   ipconfig
   ```
3. 找到 IPv4 地址（如 192.168.1.100）
4. 在其他设备浏览器输入：http://192.168.1.100:5000
5. 确保防火墙允许 5000 端口

### Q5: 如何停止应用？

在运行 `python app.py` 的终端中按 `Ctrl + C` 即可停止。

## 开发说明

### 添加新功能

项目结构清晰，易于扩展：

- **后端逻辑**：在 `app.py` 中添加新路由
- **前端页面**：在 `templates/` 目录添加新的 HTML 文件
- **样式修改**：在 `static/css/style.css` 中修改样式
- **数据库修改**：在 `init_db.py` 中修改表结构

### 调试模式

开发时默认开启了调试模式（`debug=True`），修改代码后会自动重启。

**注意：** 生产环境请关闭调试模式！

## 扩展建议

如果需要进一步完善系统，可以考虑：

1. **用户登录**：添加管理员登录功能
2. **车牌识别**：集成摄像头自动识别车牌
3. **月卡管理**：支持月卡、年卡用户
4. **数据统计**：添加收入统计、车位使用率分析
5. **多车场管理**：支持多个停车场
6. **移动端适配**：优化手机端界面
7. **支付集成**：接入真实的微信/支付宝支付

## 技术支持

如有问题，请检查：
1. Python 版本是否为 3.8+
2. MySQL 服务是否正常运行
3. 依赖包是否正确安装
4. 配置文件是否正确填写

---

**简易入门，操作便捷，适合初学者快速上手！🚀
