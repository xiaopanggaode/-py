# config.py - 配置文件

# API配置
LIST_API = "https://www.szlawyers.com/plugins/app/getInformationList.jsp"
DETAIL_API = "https://www.szlawyers.com/plugins/app/jobDetails.jsp"

# 固定参数
CATALOG_ID = "1f7f2d78997b40a288289f71c150e28c"
PAGE_SIZE = 20

# 请求参数
REQUEST_PARAMS = {
    "catalogId": CATALOG_ID,
    "pageSize": PAGE_SIZE,
    "expired": "false",
    "lawfirm": "",
    "partWord": "",
    "haveLogin": "false"
}

# 请求头（模拟浏览器）
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Referer": "https://www.szlawyers.com/talents"
}

# 数据存储配置
DATA_DIR = "data"
EXCEL_FILENAME_PREFIX = "招聘信息"

