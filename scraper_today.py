# scraper_today.py - 爬虫核心逻辑（只抓取今天）

import requests
from datetime import datetime
from typing import List, Dict, Optional
from config import LIST_API, DETAIL_API, REQUEST_PARAMS, HEADERS
import time


class RecruitmentScraperToday:
    """招聘信息爬虫类（只抓取今天）"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
        self.today = datetime.now().strftime("%Y-%m-%d")
    
    def get_list_page(self, page_no: int) -> Optional[Dict]:
        """
        获取指定页的列表数据
        """
        params = {**REQUEST_PARAMS, "currentPageNo": page_no}
        try:
            response = self.session.get(LIST_API, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            # 静默处理错误，不打印
            return None
    
    def filter_today_records(self, informations: List[Dict]) -> List[Dict]:
        """
        筛选出今天发布的记录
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
        """
        params = {"id": info_id}
        try:
            response = self.session.get(DETAIL_API, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            # 静默处理错误，不打印
            return None
    
    def scrape_today(self, max_pages: int = 20) -> List[Dict]:
        """
        抓取今天的数据（快速版）
        思路：
        1. 只抓取前20页（今天的数据肯定在最前面）
        2. 如果连续几页都没有今天的数据，提前停止
        """
        all_today_records = []
        consecutive_empty_pages = 0  # 连续没有今天数据的页数
        
        for page_no in range(1, max_pages + 1):
            # 获取当前页数据
            page_data = self.get_list_page(page_no)
            if not page_data:
                continue
            
            informations = page_data.get("informations", [])
            if not informations:
                break
            
            # 检查第一条记录的日期，如果不是今天就检查是否应该停止
            first_record_date = informations[0].get("datePublished", "")
            if first_record_date and not first_record_date.startswith(self.today):
                # 第一条记录不是今天的，说明这页可能都是旧数据
                consecutive_empty_pages += 1
                # 连续3页第一条都不是今天，提前停止
                if consecutive_empty_pages >= 3:
                    break
                time.sleep(0.1)
                continue
            
            # 重置连续空页计数
            consecutive_empty_pages = 0
            
            # 筛选今天的记录
            today_records = self.filter_today_records(informations)
            
            if not today_records:
                consecutive_empty_pages += 1
                # 如果连续2页都没有今天的数据，停止
                if consecutive_empty_pages >= 2:
                    break
                time.sleep(0.1)
                continue
            
            # 获取每条记录的详情（静默处理，不打印）
            for record in today_records:
                info_id = record.get("id")
                if info_id:
                    detail = self.get_detail(info_id)
                    if detail:
                        record["detail"] = detail
                    time.sleep(0.1)  # 减少延迟，加快速度
            
            all_today_records.extend(today_records)
            
            # 页面间延迟
            time.sleep(0.15)
        
        return all_today_records

