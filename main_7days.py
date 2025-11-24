# main_7days.py - 主程序入口（只抓取最近7天）

from scraper_7days import RecruitmentScraper7Days
from data_handler import DataHandler
from datetime import datetime


def main():
    """主函数"""
    print("=" * 60)
    print("深圳律协招聘信息爬虫（最近7天）")
    print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    try:
        # 初始化爬虫
        scraper = RecruitmentScraper7Days()
        
        # 抓取最近7天的数据
        print("\n开始抓取数据...")
        records = scraper.scrape_recent_7days(max_pages=50)  # 最多抓取50页
        
        # 保存数据
        if records:
            handler = DataHandler()
            # 生成文件名，包含日期范围
            date_str = datetime.now().strftime("%Y-%m-%d")
            
            # 临时修改文件名前缀
            from pathlib import Path
            from config import DATA_DIR
            import pandas as pd
            
            data_dir = Path(DATA_DIR)
            data_dir.mkdir(exist_ok=True)
            
            # 扁平化数据
            flattened_data = handler.flatten_data(records)
            
            if not flattened_data:
                print("没有数据需要保存")
                return
            
            # 创建DataFrame
            df = pd.DataFrame(flattened_data)
            
            # 定义列的顺序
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
            
            # 确保所有列都存在
            for col in column_order:
                if col not in df.columns:
                    df[col] = ""
            
            # 按指定顺序重新排列列
            df = df[column_order]
            
            # 保存文件
            filename = f"招聘信息_最近7天_{date_str}.xlsx"
            filepath = data_dir / filename
            df.to_excel(filepath, index=False, engine="openpyxl")
            
            print(f"\n✓ 数据已保存到: {filepath}")
            print(f"✓ 共 {len(flattened_data)} 条记录（展开后的职位数）")
            print(f"✓ 共 {len(df.columns)} 个字段")
            
            print("\n" + "=" * 60)
            print("✓ 爬取完成！")
            print("=" * 60)
        else:
            print("\n" + "=" * 60)
            print("最近7天没有新的招聘信息")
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

