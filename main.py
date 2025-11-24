# main.py - 主程序入口

from scraper import RecruitmentScraper
from data_handler import DataHandler
from datetime import datetime


def main():
    """主函数"""
    print("=" * 60)
    print("深圳律协招聘信息爬虫")
    print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    try:
        # 初始化爬虫
        scraper = RecruitmentScraper()
        
        # 抓取数据
        print("\n开始抓取数据...")
        records = scraper.scrape_all_pages()
        
        # 保存数据
        if records:
            handler = DataHandler()
            filepath = handler.save_to_excel(records)
            if filepath:
                print("\n" + "=" * 60)
                print("✓ 爬取完成！")
                print("=" * 60)
            else:
                print("\n" + "=" * 60)
                print("✗ 保存失败")
                print("=" * 60)
        else:
            print("\n" + "=" * 60)
            print("今天没有新的招聘信息")
            print("=" * 60)
    
    except KeyboardInterrupt:
        print("\n\n用户中断程序")
    except Exception as e:
        print(f"\n\n程序执行出错: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        print(f"\n结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")


if __name__ == "__main__":
    main()

