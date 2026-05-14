# 导入FastAPI核心组件：应用程序类、文件上传处理、文件对象、HTTP异常
from fastapi import FastAPI, UploadFile, File, HTTPException
# 导入静态文件服务组件，用于提供HTML等静态资源
from fastapi.staticfiles import StaticFiles
# 导入文件响应组件，用于返回文件下载
from fastapi.responses import FileResponse
# 导入CORS中间件，用于解决跨域请求问题
from fastapi.middleware.cors import CORSMiddleware
# 导入操作系统模块，用于文件路径操作
import os
# 导入文件操作模块，用于文件复制
import shutil
# 导入日期时间模块，用于生成时间戳
from datetime import datetime

# 从爬虫模块导入三个爬取函数：新闻、名言、书籍
from spider.crawl import crawl_news, crawl_quotes, crawl_books
# 从数据处理模块导入处理函数：数据处理、Excel导出、文件列表
from process.handler import process_data, export_to_excel, list_data_files, list_output_files

# 创建FastAPI应用实例，设置应用标题
app = FastAPI(title="轻量数据采集与分析工具")

# 添加CORS中间件，允许跨域请求
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],        # 允许所有来源的请求
    allow_credentials=True,     # 允许携带凭证
    allow_methods=["*"],        # 允许所有HTTP方法
    allow_headers=["*"],        # 允许所有请求头
)

# 定义数据存储目录路径
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
# 定义输出文件目录路径
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), 'output')
# 定义静态文件目录路径
STATIC_DIR = os.path.join(os.path.dirname(__file__), 'static')

# 创建数据目录，如果已存在则不报错
os.makedirs(DATA_DIR, exist_ok=True)
# 创建输出目录，如果已存在则不报错
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 挂载静态文件服务，访问/static路径时返回静态文件
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


# 定义根路径GET请求，返回首页HTML
@app.get("/")
async def root():
    # 返回index.html文件作为响应
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


# 定义数据爬取API接口，接收source参数
@app.post("/api/crawl/{source}")
async def crawl_data(source: str):
    try:
        # 根据source参数选择对应的爬取函数
        if source == "news":
            # 调用新闻爬取函数
            data, filename = crawl_news()
        elif source == "quotes":
            # 调用名言爬取函数
            data, filename = crawl_quotes()
        elif source == "books":
            # 调用书籍爬取函数
            data, filename = crawl_books()
        else:
            # source参数无效时抛出400错误
            raise HTTPException(status_code=400, detail="Invalid source")
        
        # 返回成功响应，包含数据和文件名
        return {
            "success": True,
            "message": f"成功爬取 {len(data)} 条数据",
            "data": data,
            "filename": os.path.basename(filename)
        }
    except Exception as e:
        # 捕获异常并抛出500错误
        raise HTTPException(status_code=500, detail=str(e))


# 定义文件上传API接口
@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        # 生成当前时间戳，格式为年月日_时分秒
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        # 构造新的文件名，防止重名
        filename = f"upload_{timestamp}_{file.filename}"
        # 构造完整的文件保存路径
        file_path = os.path.join(DATA_DIR, filename)
        
        # 以二进制写入模式打开文件
        with open(file_path, "wb") as buffer:
            # 将上传的文件内容复制到本地文件
            shutil.copyfileobj(file.file, buffer)
        
        # 返回上传成功响应
        return {
            "success": True,
            "message": "文件上传成功",
            "filename": filename,
            "path": file_path
        }
    except Exception as e:
        # 捕获异常并抛出500错误
        raise HTTPException(status_code=500, detail=str(e))


# 定义数据处理API接口
@app.post("/api/process")
async def process_file(filename: str):
    try:
        # 构造数据文件的完整路径
        file_path = os.path.join(DATA_DIR, filename)
        # 检查文件是否存在
        if not os.path.exists(file_path):
            # 文件不存在时抛出404错误
            raise HTTPException(status_code=404, detail="文件不存在")
        
        # 调用数据处理函数处理文件
        result = process_data(file_path)
        # 返回处理成功响应
        return {
            "success": True,
            "message": "数据处理完成",
            "result": result
        }
    except Exception as e:
        # 捕获异常并抛出500错误
        raise HTTPException(status_code=500, detail=str(e))


# 定义Excel导出API接口
@app.post("/api/export/excel")
async def export_excel(filename: str):
    try:
        # 先在数据目录查找文件
        file_path = os.path.join(DATA_DIR, filename)
        # 如果数据目录没有，在输出目录查找
        if not os.path.exists(file_path):
            file_path = os.path.join(OUTPUT_DIR, filename)
            # 两个目录都没有则抛出404错误
            if not os.path.exists(file_path):
                raise HTTPException(status_code=404, detail="文件不存在")
        
        # 调用Excel导出函数
        excel_path = export_to_excel(file_path)
        # 返回Excel文件作为响应
        return FileResponse(
            path=excel_path,
            filename=os.path.basename(excel_path),
            media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
    except Exception as e:
        # 捕获异常并抛出500错误
        raise HTTPException(status_code=500, detail=str(e))


# 定义文件下载API接口
@app.get("/api/download/{filename}")
async def download_file(filename: str):
    try:
        # 先在输出目录查找文件
        file_path = os.path.join(OUTPUT_DIR, filename)
        # 如果输出目录没有，在数据目录查找
        if not os.path.exists(file_path):
            file_path = os.path.join(DATA_DIR, filename)
            # 两个目录都没有则抛出404错误
            if not os.path.exists(file_path):
                raise HTTPException(status_code=404, detail="文件不存在")
        
        # 根据文件扩展名设置正确的媒体类型
        media_type = 'text/csv' if filename.endswith('.csv') else 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        # 返回文件作为响应
        return FileResponse(
            path=file_path,
            filename=filename,
            media_type=media_type
        )
    except Exception as e:
        # 捕获异常并抛出500错误
        raise HTTPException(status_code=500, detail=str(e))


# 定义获取数据文件列表API接口
@app.get("/api/files/data")
async def get_data_files():
    # 返回数据目录下的所有文件列表
    return {"success": True, "files": list_data_files()}


# 定义获取输出文件列表API接口
@app.get("/api/files/output")
async def get_output_files():
    # 返回输出目录下的所有文件列表
    return {"success": True, "files": list_output_files()}


# 如果直接运行此脚本
if __name__ == "__main__":
    # 导入uvicorn服务器
    import uvicorn
    # 启动FastAPI应用，监听所有网络接口的8000端口
    uvicorn.run(app, host="0.0.0.0", port=8000)
