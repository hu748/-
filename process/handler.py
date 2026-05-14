# 导入pandas库，用于数据处理和分析
import pandas as pd
# 导入numpy库，用于数值计算
import numpy as np
# 导入os模块，用于文件路径操作
import os
# 导入datetime模块，用于生成时间戳
from datetime import datetime

# 定义输出文件目录，获取上一级目录下的output文件夹
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'output')
# 定义数据文件目录，获取上一级目录下的data文件夹
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
# 创建输出目录，如果已存在则不报错
os.makedirs(OUTPUT_DIR, exist_ok=True)


# 定义数据处理函数
def process_data(file_path):
    # 读取CSV文件，使用utf-8-sig编码（支持BOM）
    df = pd.read_csv(file_path, encoding='utf-8-sig')
    
    # 去除重复行
    df_clean = df.drop_duplicates()
    # 将空值填充为空字符串
    df_clean = df_clean.fillna('')
    
    # 构造统计信息字典
    stats = {
        'total_rows': int(len(df)),                              # 原始数据总行数
        'clean_rows': int(len(df_clean)),                        # 清洗后数据行数
        'duplicates_removed': int(len(df) - len(df_clean)),      # 移除的重复行数
        'columns': list(df.columns),                             # 所有列名列表
        'data_types': {col: str(dtype) for col, dtype in df.dtypes.items()},  # 各列数据类型
        'numeric_stats': {}                                      # 数值列统计信息
    }
    
    # 选择所有数值类型的列
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    # 遍历每个数值列，计算统计信息
    for col in numeric_cols:
        stats['numeric_stats'][col] = {
            'mean': float(df[col].mean()) if not pd.isna(df[col].mean()) else None,      # 平均值
            'median': float(df[col].median()) if not pd.isna(df[col].median()) else None,  # 中位数
            'std': float(df[col].std()) if not pd.isna(df[col].std()) else None,          # 标准差
            'min': float(df[col].min()) if not pd.isna(df[col].min()) else None,          # 最小值
            'max': float(df[col].max()) if not pd.isna(df[col].max()) else None           # 最大值
        }
    
    # 构造输出文件名，包含时间戳
    output_filename = os.path.join(OUTPUT_DIR, f'processed_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv')
    # 将清洗后的数据保存为CSV文件
    df_clean.to_csv(output_filename, index=False, encoding='utf-8-sig')
    
    # 返回统计信息、前50条数据和清洗后的文件路径
    return {
        'stats': stats,
        'data': df_clean.head(50).to_dict('records'),
        'cleaned_file': output_filename
    }


# 定义Excel导出函数
def export_to_excel(file_path):
    # 读取CSV文件
    df = pd.read_csv(file_path, encoding='utf-8-sig')
    # 构造Excel文件名，包含时间戳
    excel_filename = os.path.join(OUTPUT_DIR, f'export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx')
    # 将DataFrame保存为Excel文件，使用openpyxl引擎
    df.to_excel(excel_filename, index=False, engine='openpyxl')
    # 返回Excel文件路径
    return excel_filename


# 定义获取数据文件列表函数
def list_data_files():
    # 初始化空列表存储文件信息
    files = []
    # 检查数据目录是否存在
    if os.path.exists(DATA_DIR):
        # 遍历数据目录下的所有文件
        for f in os.listdir(DATA_DIR):
            # 只处理CSV文件
            if f.endswith('.csv'):
                # 构造完整文件路径
                filepath = os.path.join(DATA_DIR, f)
                # 将文件信息添加到列表
                files.append({
                    'name': f,                                                          # 文件名
                    'path': filepath,                                                   # 文件路径
                    'size': os.path.getsize(filepath),                                  # 文件大小
                    'modified': datetime.fromtimestamp(os.path.getmtime(filepath)).strftime('%Y-%m-%d %H:%M:%S')  # 修改时间
                })
    # 返回文件列表
    return files


# 定义获取输出文件列表函数
def list_output_files():
    # 初始化空列表存储文件信息
    files = []
    # 检查输出目录是否存在
    if os.path.exists(OUTPUT_DIR):
        # 遍历输出目录下的所有文件
        for f in os.listdir(OUTPUT_DIR):
            # 只处理CSV和Excel文件
            if f.endswith('.csv') or f.endswith('.xlsx'):
                # 构造完整文件路径
                filepath = os.path.join(OUTPUT_DIR, f)
                # 将文件信息添加到列表
                files.append({
                    'name': f,                                                          # 文件名
                    'path': filepath,                                                   # 文件路径
                    'size': os.path.getsize(filepath),                                  # 文件大小
                    'modified': datetime.fromtimestamp(os.path.getmtime(filepath)).strftime('%Y-%m-%d %H:%M:%S')  # 修改时间
                })
    # 返回文件列表
    return files
