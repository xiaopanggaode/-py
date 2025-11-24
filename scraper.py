# scraper.py - 爬虫核心逻辑

import requests
from datetime import datetime
from typing import List, Dict, Optional
from config import LIST_API, DETAIL_API, REQUEST_PARAMS, HEADERS
import time


class RecruitmentScraper:
    """招聘信息爬虫类"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
        self.today = datetime.now().strftime("%Y-%m-%d")
        print(f"目标日期: {self.today}")
    
    def get_total_pages(self) -> int:
        """
        获取总页数
        思路：先请求第1页，从返回的totalPage字段获取总页数
        """
        params = {**REQUEST_PARAMS, "currentPageNo": 1}
        try:
            response = self.session.get(LIST_API, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            total_page = data.get("totalPage", 1)
            total_count = data.get("totalCount", 0)
            print(f"总记录数: {total_count}, 总页数: {total_page}")
            return total_page
        except Exception as e:
            print(f"获取总页数失败: {e}")
            return 1
    
    def get_list_page(self, page_no: int) -> Optional[Dict]:
        """
        获取指定页的列表数据
        思路：发送GET请求，返回JSON数据
        """
        params = {**REQUEST_PARAMS, "currentPageNo": page_no}
        try:
            response = self.session.get(LIST_API, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"获取第 {page_no} 页数据失败: {e}")
            return None
    
    def filter_today_records(self, informations: List[Dict]) -> List[Dict]:
        """
        筛选出今天发布的记录
        思路：遍历列表，只保留datePublished等于今天的记录
        """
        today_records = []
        for info in informations:
            date_published = info.get("datePublished", "")
            # 只比较日期部分（去掉时间）
            if date_published and date_published.startswith(self.today):
                today_records.append(info)
        return today_records
    
    def get_detail(self, info_id: str) -> Optional[Dict]:
        """
        获取详情页数据
        思路：使用列表中的id作为参数，请求详情API
        """
        params = {"id": info_id}
        try:
            response = self.session.get(DETAIL_API, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"  获取详情失败 (ID: {info_id}): {e}")
            return None
    
    def scrape_all_pages(self) -> List[Dict]:
        """
        抓取所有页面的今天数据
        思路：
        1. 获取总页数
        2. 循环遍历每一页
        3. 筛选出今天的记录
        4. 获取每条记录的详情
        5. 合并数据
        """
        all_today_records = []
        
        # 获取总页数
        total_pages = self.get_total_pages()
        if total_pages == 0:
            print("没有数据")
            return []
        
        print(f"\n开始遍历 {total_pages} 页...\n")
        
        # 遍历每一页
        for page_no in range(1, total_pages + 1):
            print(f"正在抓取第 {page_no}/{total_pages} 页...", end=" ")
            
            # 获取当前页数据
            page_data = self.get_list_page(page_no)
            if not page_data:
                print("获取失败，跳过")
                continue
            
            informations = page_data.get("informations", [])
            print(f"本页共 {len(informations)} 条记录", end=" -> ")
            
            # 筛选今天的记录
            today_records = self.filter_today_records(informations)
            print(f"今天的有 {len(today_records)} 条")
            
            if not today_records:
                # 如果这页没有今天的数据，且已经过了今天的日期范围，可以提前结束
                # 但为了保险，还是继续遍历所有页
                time.sleep(0.3)  # 短暂延迟
                continue
            
            # 获取每条记录的详情
            for idx, record in enumerate(today_records, 1):
                info_id = record.get("id")
                if info_id:
                    print(f"  [{idx}/{len(today_records)}] 获取详情 (ID: {info_id[:8]}...)...", end=" ")
                    detail = self.get_detail(info_id)
                    if detail:
                        # 合并列表数据和详情数据
                        record["detail"] = detail
                        print("✓")
                    else:
                        print("✗")
                    time.sleep(0.3)  # 避免请求过快
            
            all_today_records.extend(today_records)
            
            # 页面间延迟
            time.sleep(0.5)
        
        print(f"\n总共抓取到 {len(all_today_records)} 条今天的数据")
        return all_today_records

