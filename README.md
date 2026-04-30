# 🏋️ 健身助手 - 肌肉锻炼指南

一个基于Python的开源健身辅助项目，帮助健身人士学习肌肉锻炼技巧动作。

## ✨ 主要功能

### 1. 🗺️ 互动式人体肌肉地图
- 网页端显示人体肌肉全图（前面视图 + 后面视图）
- 每一块肌肉都可以点击互动
- 按肌肉群分类展示，方便查找

### 2. 💪 肌肉详情与锻炼方法
- 点击肌肉后显示详细信息
- 相关的锻炼动作列表
- 每个动作包含：
  - 动作名称（中英文）
  - 难度等级
  - 所需锻炼器材
  - 详细的动作步骤
  - 技巧提示
  - 参考教程链接
  - **🎬 嵌入式教学视频**（支持 YouTube 和 Bilibili）
  - **⭐ 个性化难度评估与推荐评分**（五颗星评分系统，支持部分星星）

### 6. ⭐ 个性化动作难度评估与推荐
- **五颗星评分系统**：根据用户身体情况和动作难度，用1-5颗星进行评分
- **支持部分星星**：评分可精确到小数点后一位，以部分星星的形式视觉呈现
- **双重评估**：
  - **难度评分**（红色星星）：评估该动作对当前用户的难度程度
  - **推荐评分**（绿色星星）：评估该动作对当前用户的适合程度
- **AI智能评估**：配置OpenAI API密钥后，可使用大模型进行更精准的个性化评估
- **智能解释**：每个评分都附带详细的解释说明，帮助用户理解评分依据

### 3. 📊 个性化锻炼计划
- 用户身体情况登记栏
- 支持填写的信息：
  - 基本信息（姓名、年龄、性别）
  - 身体数据（身高、体重）
  - 健身水平
  - 健身目标
  - 期望锻炼频率
  - 可用器材
  - 健康状况/限制
- 基于大模型API自动生成个性化锻炼计划
- 包含健康分析、目标设定、每周计划、饮食建议等

### 4. 📝 锻炼打卡记录
- 一键打卡按钮，快速记录每日锻炼
- 支持填写的打卡信息：
  - 日期
  - 今日锻炼计划
  - 完成的动作
  - 锻炼时长（分钟）
  - 消耗卡路里
  - 备注/感受
- 打卡历史记录展示
- 支持删除和管理记录

### 5. 🔍 数据爬虫功能
- 内置肌肉和锻炼数据库
- 可扩展的爬虫框架，支持从健身网站获取最新数据
- **预设21个常用锻炼动作的教学视频**

## 🛠️ 技术栈

### 后端
- **Python 3.8+**
- **Flask** - Web框架
- **Flask-SQLAlchemy** - ORM
- **SQLite** - 数据库（可切换至MySQL/PostgreSQL）
- **OpenAI API** - 大模型集成（可选）
- **BeautifulSoup4** - 网页解析
- **Requests** - HTTP请求

### 前端
- **HTML5**
- **CSS3**
- **JavaScript (ES6+)**
- **Bootstrap 5** - UI框架
- **Marked.js** - Markdown渲染
- **SVG** - 人体肌肉图

## 📦 安装指南

### 1. 克隆项目
```bash
git clone https://github.com/yourusername/gym_program.git
cd gym_program
```

### 2. 创建虚拟环境
```bash
python -m venv venv
```

### 3. 激活虚拟环境

**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

### 4. 安装依赖
```bash
pip install -r requirements.txt
```

### 5. 配置环境变量

复制环境变量示例文件：
```bash
copy .env.example .env
```

编辑 `.env` 文件：
```env
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
OPENAI_API_KEY=your-openai-api-key-here  # 可选，用于AI生成计划
OPENAI_MODEL=gpt-3.5-turbo
```

### 6. 初始化数据库
```bash
python init_db.py
```

这将创建数据库表并初始化肌肉和锻炼数据。

### 7. 运行应用
```bash
python app.py
```

然后在浏览器中访问：http://localhost:5000

## 📖 使用指南

### 查看肌肉锻炼信息

1. 打开主页，在"人体肌肉地图"区域
2. 点击肌肉图上的任意肌肉区域，或从肌肉列表中选择
3. 弹出的模态框将显示：
   - 肌肉的基本信息
   - 相关的锻炼动作列表
   - 每个动作的详细步骤和技巧
   - **🎬 嵌入式教学视频**（点击即可观看）

### 观看动作教学视频

1. 按照上述步骤打开肌肉详情
2. 在每个锻炼动作卡片中，如果有视频，会显示"教学视频"区域
3. 点击视频即可直接在页面内播放
4. 支持的视频平台：
   - YouTube（自动识别并嵌入）
   - Bilibili（自动识别并嵌入）
   - 其他视频链接（点击跳转观看）

### 生成个性化锻炼计划

1. 滚动到"个人身体档案"区域
2. 填写您的身体信息（带*为必填项）：
   - 姓名
   - 年龄
   - 性别
   - 身高(cm)
   - 体重(kg)
   - 健身水平
   - 健身目标
   - 期望锻炼频率
   - 可用器材
   - 健康状况/限制
3. 点击"保存档案"按钮
4. 滚动到"个性化锻炼计划"区域
5. 点击"🤖 生成计划"按钮
6. 等待几秒钟，AI将为您生成专属的锻炼计划

### 健身打卡

1. 滚动到"个性化锻炼计划"区域
2. 点击"📝 今日打卡"按钮
3. 在弹出的打卡表单中填写：
   - 日期（默认为今天）
   - 今日锻炼计划（必填）
   - 完成的动作
   - 锻炼时长（分钟）
   - 消耗卡路里
   - 备注/感受
4. 点击"💪 提交打卡"按钮
5. 打卡成功后，记录将显示在"锻炼打卡记录"区域

### 查看打卡历史

1. 滚动到"锻炼打卡记录"区域
2. 查看所有历史打卡记录，按日期倒序排列
3. 每条记录显示：
   - 日期和星期
   - 锻炼计划
   - 完成的动作
   - 锻炼时长和消耗卡路里
   - 备注
4. 可点击"删除"按钮移除不需要的记录
5. 点击"🔄 刷新"按钮更新记录列表

## 📁 项目结构

```
gym_program/
├── app.py                 # 主应用入口
├── config.py              # 配置文件
├── init_db.py             # 数据库初始化脚本
├── requirements.txt       # Python依赖
├── .env.example          # 环境变量示例
├── README.md             # 项目文档
│
├── models/               # 数据模型
│   ├── __init__.py
│   ├── muscle.py         # 肌肉模型
│   ├── exercise.py       # 锻炼动作模型（含视频URL字段）
│   ├── user_profile.py   # 用户档案模型
│   └── workout_log.py    # 锻炼打卡记录模型
│
├── routes/               # 路由模块
│   ├── __init__.py
│   ├── main.py           # 主页路由
│   ├── muscles.py        # 肌肉API
│   ├── user.py           # 用户API
│   └── workout.py        # 打卡记录API
│
├── services/             # 服务模块
│   ├── __init__.py
│   ├── ai_service.py     # AI服务（大模型集成）
│   └── scraper.py        # 爬虫服务（含预设视频数据）
│
├── templates/            # HTML模板
│   └── index.html        # 主页面（含打卡模态框）
│
└── static/               # 静态文件
    ├── css/
    │   └── style.css     # 样式文件
    ├── js/
    │   └── app.js        # 前端逻辑（含视频嵌入和打卡功能）
    └── images/
        ├── human-body-front.svg  # 前面视图
        └── human-body-back.svg   # 后面视图
```

## 🔧 API接口

### 肌肉相关

**获取所有肌肉**
```
GET /api/muscles/
```

**获取单个肌肉详情（包含锻炼动作）**
```
GET /api/muscles/<muscle_id>
```

**按肌肉群获取肌肉**
```
GET /api/muscles/group/<group_name>
```

### 用户相关

**获取用户档案**
```
GET /api/user/profile
```

**保存用户档案**
```
POST /api/user/profile
Content-Type: application/json

{
    "name": "张三",
    "age": 25,
    "gender": "male",
    "height": 175.5,
    "weight": 70.0,
    "fitness_level": "intermediate",
    "goals": "muscle_gain",
    "workout_frequency": "3-4",
    "available_equipment": "哑铃、杠铃",
    "health_conditions": "无"
}
```

**生成锻炼计划**
```
POST /api/user/generate-plan
```

### 打卡记录相关

**获取所有打卡记录**
```
GET /api/workout/logs
```

**获取单个打卡记录**
```
GET /api/workout/logs/<log_id>
```

**按日期获取打卡记录**
```
GET /api/workout/logs/date/<YYYY-MM-DD>
```

**创建打卡记录**
```
POST /api/workout/logs
Content-Type: application/json

{
    "date": "2024-01-15",
    "workout_plan": "胸部训练 - 杠铃卧推4组、上斜哑铃飞鸟3组",
    "exercises_completed": "杠铃卧推 4组x12次, 上斜哑铃飞鸟 3组x15次",
    "duration_minutes": 60,
    "calories_burned": 300,
    "notes": "今天感觉状态很好，重量有所提升"
}
```

**更新打卡记录**
```
PUT /api/workout/logs/<log_id>
Content-Type: application/json

{
    "workout_plan": "更新后的锻炼计划",
    "notes": "更新后的备注"
}
```

**删除打卡记录**
```
DELETE /api/workout/logs/<log_id>
```

## 🤖 AI功能配置

本项目支持使用OpenAI API生成个性化锻炼计划。

### 配置步骤

1. 获取OpenAI API密钥：https://platform.openai.com/api-keys
2. 在 `.env` 文件中设置：
```env
OPENAI_API_KEY=sk-你的API密钥
OPENAI_MODEL=gpt-3.5-turbo  # 或 gpt-4
```

### 无API模式

如果没有配置OpenAI API密钥，系统将使用内置的基础锻炼计划模板。

## 🔄 扩展爬虫功能

项目内置了一个可扩展的爬虫框架。你可以在 `services/scraper.py` 中扩展功能：

```python
from services.scraper import MuscleScraper

scraper = MuscleScraper()

# 从外部网站获取数据
# scraper.scrape_from_external_site("https://example.com")
```

当前版本包含预设的肌肉和锻炼数据，你可以根据需要更新或扩展。

## 🚀 部署建议

### 开发环境
```bash
python app.py
```

### 生产环境

使用Gunicorn：
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

或使用uWSGI：
```bash
pip install uwsgi
uwsgi --http :5000 --module app:app
```

### 数据库切换

默认使用SQLite，如需切换到MySQL：

1. 安装MySQL驱动：
```bash
pip install pymysql
```

2. 修改 `config.py`：
```python
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://user:password@localhost/gym_db'
```

## 📝 未来计划

- [ ] 添加更多肌肉和锻炼动作数据
- [x] 支持视频教程嵌入 ✅
- [x] 添加锻炼进度追踪功能（打卡记录）✅
- [x] 添加个性化动作难度评估与推荐评分 ✅
- [x] 实现五颗星评分系统（支持部分星星）✅
- [ ] 支持社区分享功能
- [ ] 添加移动端APP
- [ ] 集成更多AI模型（Claude、文心一言等）
- [ ] 添加锻炼计时器和计数器
- [ ] 支持动作难度排序和筛选

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

1. Fork 项目
2. 创建你的功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交你的更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开一个 Pull Request

## 📄 开源协议

本项目采用 [MIT License](LICENSE) 开源协议。

## 🙏 致谢

- 肌肉数据参考：Bodybuilding.com
- 人体图使用SVG绘制
- 感谢所有开源项目的贡献者

---

**开始你的健身之旅吧！💪✨**

如有问题或建议，欢迎提交Issue。
