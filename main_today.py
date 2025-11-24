# main_today.py - 主程序入口（只抓取今天）

from scraper_today import RecruitmentScraperToday
from data_handler import DataHandler
from datetime import datetime


def main():
    """主函数"""
    print("正在抓取今天的招聘信息...", end="", flush=True)
    
    try:
        # 初始化爬虫
        scraper = RecruitmentScraperToday()
        
        # 抓取今天的数据（静默模式）
        records = scraper.scrape_today(max_pages=20)  # 最多抓取20页
        print(" 完成！")
        
        # 保存数据
        if records:
            handler = DataHandler()
            date_str = datetime.now().strftime("%Y-%m-%d")
            
            # 使用handler的save_to_excel方法（已包含格式化）
            filepath = handler.save_to_excel(records, date_str)
            
            if filepath:
                # 获取展开后的数据数量用于显示
                flattened_data = handler.flatten_data(records)
                print(f"\n✓ 成功！共抓取 {len(flattened_data)} 条职位信息")
                print(f"✓ 文件已保存: {filepath}")
        else:
            print("\n今天没有新的招聘信息")
    
    except KeyboardInterrupt:
        print("\n\n用户中断程序")
    except Exception as e:
        print(f"\n\n程序执行出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

