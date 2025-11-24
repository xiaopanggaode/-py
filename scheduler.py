# scheduler.py - 定时任务

import schedule
import time
from main import main


def run_daily_task():
    """每天执行的任务"""
    print("\n" + "=" * 60)
    print("定时任务触发")
    print("=" * 60)
    main()


if __name__ == "__main__":
    # 每天凌晨2点执行
    schedule.every().day.at("02:00").do(run_daily_task)
    
    print("=" * 60)
    print("定时任务已启动")
    print("执行时间: 每天凌晨 02:00")
    print("按 Ctrl+C 退出")
    print("=" * 60)
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # 每分钟检查一次
    except KeyboardInterrupt:
        print("\n定时任务已停止")

