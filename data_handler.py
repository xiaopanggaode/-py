# data_handler.py - 数据处理和Excel存储

import pandas as pd
from datetime import datetime
from pathlib import Path
from typing import List, Dict
from config import DATA_DIR, EXCEL_FILENAME_PREFIX
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl import load_workbook


class DataHandler:
    """数据处理和Excel存储类"""
    
    def __init__(self):
        # 确保数据目录存在
        self.data_dir = Path(DATA_DIR)
        self.data_dir.mkdir(exist_ok=True)
    
    def flatten_data(self, records: List[Dict]) -> List[Dict]:
        """
        将嵌套的数据结构扁平化，方便存储到Excel
        思路：
        1. 提取列表页的基础信息（日期筛选后的）
        2. 提取详情页的info信息和jobList信息
        3. 如果一条招聘有多个职位，展开为多行
        """
        flattened = []
        
        for record in records:
            detail = record.get("detail")
            if not detail:
                # 如果没有详情，跳过（理论上不应该出现）
                continue
            
            # 获取info对象（基础信息）
            info = detail.get("info", {})
            info_attributes = info.get("attributes", {})
            
            # 基础信息（从info中提取）
            base_info = {
                "律所名称": info_attributes.get("lawfirm", ""),
                "联系人": info_attributes.get("contact", ""),
                "联系电话": info_attributes.get("phone", ""),
                "Email地址": info_attributes.get("email", ""),
                "联系地址": info_attributes.get("address", ""),
                "发布日期": self._format_date(info.get("datePublished", "")),
                "截止日期": self._format_date(info_attributes.get("dateExpired", "")),
            }
            
            # 获取职位列表
            job_list = detail.get("jobList", [])
            
            if not job_list:
                # 如果没有职位列表，只保存基础信息
                flattened.append({
                    **base_info,
                    "具体职位": info.get("title", ""),
                    "招聘人数": "",
                    "工作地点": "",
                    "薪资福利": "",
                    "岗位要求": "",
                })
            else:
                # 如果有职位列表，展开为多行（每个职位一行）
                for job in job_list:
                    job_attributes = job.get("attributes", {})
                    
                    job_info = {
                        **base_info,
                        "具体职位": job_attributes.get("title", ""),
                        "招聘人数": job_attributes.get("count", ""),
                        "工作地点": job_attributes.get("workZone", ""),
                        "薪资福利": job_attributes.get("salary", ""),
                        "岗位要求": job.get("content", ""),
                    }
                    flattened.append(job_info)
        
        return flattened
    
    def _format_date(self, date_str: str) -> str:
        """
        格式化日期字符串
        将 "2025-11-24T12:26:33.508+0000" 格式转换为 "2025-11-24"
        """
        if not date_str:
            return ""
        
        # 如果包含T，取T之前的部分
        if "T" in date_str:
            return date_str.split("T")[0]
        
        # 如果已经是日期格式，直接返回
        if len(date_str) >= 10:
            return date_str[:10]
        
        return date_str
    
    def _format_excel(self, filepath: Path, df: pd.DataFrame):
        """
        格式化Excel文件，使其更美观和易读
        """
        try:
            # 加载工作簿
            wb = load_workbook(filepath)
            ws = wb.active
            
            # 定义样式
            # 表头样式：蓝色背景，白色加粗字体，居中对齐
            header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            header_font = Font(name="微软雅黑", size=11, bold=True, color="FFFFFF")
            header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            
            # 内容样式：左对齐，自动换行
            content_alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
            content_font = Font(name="微软雅黑", size=10)
            
            # 边框样式
            thin_border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )
            
            # 设置列宽（根据列名和内容自适应）
            column_widths = {
                "律所名称": 25,
                "联系人": 10,
                "联系电话": 15,
                "Email地址": 25,
                "联系地址": 30,
                "具体职位": 15,
                "招聘人数": 8,
                "工作地点": 12,
                "薪资福利": 12,
                "发布日期": 12,
                "截止日期": 12,
                "岗位要求": 60,
            }
            
            # 格式化表头（第1行）
            for col_idx, col_name in enumerate(df.columns, 1):
                cell = ws.cell(row=1, column=col_idx)
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = header_alignment
                cell.border = thin_border
                
                # 设置列宽
                col_letter = get_column_letter(col_idx)
                if col_name in column_widths:
                    ws.column_dimensions[col_letter].width = column_widths[col_name]
                else:
                    ws.column_dimensions[col_letter].width = 15
            
            # 格式化数据行
            for row_idx in range(2, len(df) + 2):
                for col_idx in range(1, len(df.columns) + 1):
                    cell = ws.cell(row=row_idx, column=col_idx)
                    cell.alignment = content_alignment
                    cell.font = content_font
                    cell.border = thin_border
            
            # 设置行高（表头行高稍大）
            ws.row_dimensions[1].height = 25
            for row_idx in range(2, len(df) + 2):
                ws.row_dimensions[row_idx].height = None  # 自动高度（根据内容换行）
            
            # 冻结首行（滚动时表头固定）
            ws.freeze_panes = "A2"
            
            # 保存格式化后的Excel
            wb.save(filepath)
            
        except Exception as e:
            # 静默处理格式化错误（不影响数据保存）
            pass
    
    def save_to_excel(self, records: List[Dict], date_str: str = None) -> str:
        """
        保存数据到Excel文件
        思路：
        1. 扁平化数据
        2. 创建DataFrame
        3. 保存到Excel，文件名包含日期
        """
        if not records:
            return None
        
        # 扁平化数据
        flattened_data = self.flatten_data(records)
        
        if not flattened_data:
            return None
        
        # 创建DataFrame
        df = pd.DataFrame(flattened_data)
        
        # 定义列的顺序（按我们确认的字段顺序）
        column_order = [
            "律所名称",
            "联系人",
            "联系电话",
            "Email地址",
            "联系地址",
            "具体职位",
            "招聘人数",
            "工作地点",
            "薪资福利",
            "发布日期",
            "截止日期",
            "岗位要求",
        ]
        
        # 确保所有列都存在，不存在的列用空值填充
        for col in column_order:
            if col not in df.columns:
                df[col] = ""
        
        # 按指定顺序重新排列列
        df = df[column_order]
        
        # 生成文件名
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")
        filename = f"{EXCEL_FILENAME_PREFIX}_{date_str}.xlsx"
        filepath = self.data_dir / filename
        
        # 保存到Excel
        try:
            df.to_excel(filepath, index=False, engine="openpyxl")
            
            # 格式化Excel（静默处理，不打印）
            self._format_excel(filepath, df)
            
            return str(filepath)
        except Exception as e:
            print(f"\n✗ 保存Excel失败: {e}")
            return None

