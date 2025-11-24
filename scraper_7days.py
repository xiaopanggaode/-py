# scraper_7days.py - 爬虫核心逻辑（只抓取最近7天）

import requests
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from config import LIST_API, DETAIL_API, REQUEST_PARAMS, HEADERS
import time


class RecruitmentScraper7Days:
    """招聘信息爬虫类（只抓取最近7天）"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
        self.today = datetime.now()
        self.seven_days_ago = self.today - timedelta(days=7)
        print(f"抓取日期范围: {self.seven_days_ago.strftime('%Y-%m-%d')} 至 {self.today.strftime('%Y-%m-%d')}")
    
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
    
    def is_within_7days(self, date_str: str) -> bool:
        """
        判断日期是否在最近7天内
        """
        if not date_str:
            return False
        
        try:
            # 提取日期部分（去掉时间）
            date_only = date_str.split('T')[0] if 'T' in date_str else date_str[:10]
            record_date = datetime.strptime(date_only, '%Y-%m-%d')
            return self.seven_days_ago <= record_date <= self.today
        except:
            return False
    
    def filter_recent_records(self, informations: List[Dict]) -> List[Dict]:
        """
        筛选出最近7天的记录
        """
        recent_records = []
        for info in informations:
            date_published = info.get("datePublished", "")
            if self.is_within_7days(date_published):
                recent_records.append(info)
        return recent_records
    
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
            print(f"  获取详情失败 (ID: {info_id}): {e}")
            return None
    
    def scrape_recent_7days(self, max_pages: int = 50) -> List[Dict]:
        """
        抓取最近7天的数据（优化版）
        思路：
        1. 只抓取前几页（通常最近的数据在前面）
        2. 一旦遇到超过7天的数据就提前停止
        3. 只筛选最近7天的记录
        """
        all_recent_records = []
        consecutive_old_pages = 0  # 连续遇到旧数据的页数
        
        print(f"\n开始抓取（最多 {max_pages} 页）...\n")
        
        # 只遍历前几页，通常最近的数据在前面
        for page_no in range(1, max_pages + 1):
            print(f"正在抓取第 {page_no} 页...", end=" ")
            
            # 获取当前页数据
            page_data = self.get_list_page(page_no)
            if not page_data:
                print("获取失败，跳过")
                continue
            
            informations = page_data.get("informations", [])
            if not informations:
                print("没有数据，停止")
                break
            
            print(f"本页共 {len(informations)} 条记录", end=" -> ")
            
            # 检查第一条记录的日期，如果超过7天就提前停止
            first_record_date = informations[0].get("datePublished", "")
            if not self.is_within_7days(first_record_date):
                # 如果第一条就超过7天，说明这页及以后都是旧数据
                if page_no == 1:
                    # 第一页就超过7天，说明没有最近7天的数据
                    print("第一条记录已超过7天，停止抓取")
                    break
                else:
                    consecutive_old_pages += 1
                    # 连续3页都是旧数据，提前停止
                    if consecutive_old_pages >= 3:
                        print("连续多页都是旧数据，停止抓取")
                        break
                    print("本页都是旧数据，跳过详情")
                    time.sleep(0.2)
                    continue
            
            # 重置连续旧页计数
            consecutive_old_pages = 0
            
            # 筛选最近7天的记录
            recent_records = self.filter_recent_records(informations)
            print(f"最近7天的有 {len(recent_records)} 条")
            
            if not recent_records:
                # 这页没有最近7天的数据
                consecutive_old_pages += 1
                time.sleep(0.2)
                continue
            
            # 获取每条记录的详情
            for idx, record in enumerate(recent_records, 1):
                info_id = record.get("id")
                if info_id:
                    print(f"  [{idx}/{len(recent_records)}] 获取详情 (ID: {info_id[:8]}...)...", end=" ")
                    detail = self.get_detail(info_id)
                    if detail:
                        record["detail"] = detail
                        print("✓")
                    else:
                        print("✗")
                    time.sleep(0.2)  # 减少延迟，加快速度
            
            all_recent_records.extend(recent_records)
            
            # 页面间延迟
            time.sleep(0.3)
        
        print(f"\n总共抓取到 {len(all_recent_records)} 条最近7天的数据")
        return all_recent_records

