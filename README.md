# 轻量数据采集与分析工具

一个完整的数据采集、处理、分析和展示的轻量级工具。

## 项目结构

```
data_tool/
├── main.py              # FastAPI 主入口
├── requirements.txt     # 依赖清单
├── spider/              # 爬虫模块
│   ├── __init__.py
│   └── crawl.py         # 爬取公开数据
├── process/             # 数据处理模块
│   ├── __init__.py
│   └── handler.py       # Pandas+NumPy清洗、分析
├── static/              # 轻量前端
│   └── index.html       # 操作页面
├── data/                # 爬取原始数据
└── output/              # 处理后导出文件
```

## 技术栈

- **后端**: FastAPI 0.104.1 + Uvicorn 0.24.0
- **爬虫**: Requests + BeautifulSoup4
- **数据处理**: Pandas 2.1.4 + NumPy 1.26.2
- **前端**: 原生 HTML5 + Tailwind CSS + Axios (CDN)
- **导出**: openpyxl

## 安装和运行

### 1. 安装依赖

```bash
cd data_tool
pip install -r requirements.txt
```

### 2. 运行服务

```bash
python main.py
```

或者使用 uvicorn 直接运行：

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 3. 访问应用

打开浏览器访问：http://localhost:8000

## 功能说明

### 数据采集

- 爬取 QuotesToScrape 名言
- 爬取 BooksToScrape 书籍

### 数据上传
- 支持上传本地 CSV 文件

### 数据处理
- 数据去重
- 空值填充
- 统计分析（均值、中位数、标准差、最小值、最大值）

### 数据展示
- 表格预览
- 统计信息卡片

### 数据导出
- 导出为 Excel 格式
- 下载 CSV 文件

## API 接口

- `POST /api/crawl/{source}` - 爬取数据（news/quotes/books）
- `POST /api/upload` - 上传文件
- `POST /api/process` - 处理数据
- `POST /api/export/excel` - 导出Excel
- `GET /api/download/{filename}` - 下载文件
- `GET /api/files/data` - 获取数据文件列表
- `GET /api/files/output` - 获取输出文件列表
