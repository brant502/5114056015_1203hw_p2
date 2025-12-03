import requests
from bs4 import BeautifulSoup
import csv
import time

# 設定基礎 URL
base_url = "https://ssr1.scrape.center/page/{}"

# 準備 CSV 檔案寫入
csv_filename = "movie.csv"

# 開啟 CSV 檔案並設定標頭
with open(csv_filename, mode='w', encoding='utf-8-sig', newline='') as file:
    writer = csv.writer(file)
    # 寫入第一列標題
    writer.writerow(["電影名稱", "電影圖片 URL", "評分", "類型"])

    # 開始爬取 1 到 10 頁
    for page in range(1, 11):
        print(f"正在爬取第 {page} 頁...")
        
        # 組合當前頁面的 URL
        url = base_url.format(page)
        
        try:
            # 發送 GET 請求
            response = requests.get(url)
            
            # 檢查請求是否成功 (狀態碼 200)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # 找到所有電影卡片 (根據網站結構，通常是 .el-card__body 或 .item)
                # 在 ssr1 中，每個電影項目包在 class="el-card item" 裡面
                items = soup.find_all('div', class_='el-card')
                
                for item in items:
                    # 1. 提取電影名稱 (通常在 h2 標籤內)
                    title_tag = item.find('h2', class_='m-b-sm')
                    title = title_tag.text.strip() if title_tag else "未命名"
                    
                    # 2. 提取圖片 URL (在 img 標籤的 src 屬性)
                    img_tag = item.find('img', class_='cover')
                    image_url = img_tag['src'] if img_tag else "無圖片"
                    
                    # 3. 提取評分 (通常在 class="score" 的元素內)
                    score_tag = item.find(class_='score')
                    score = score_tag.text.strip() if score_tag else "無評分"
                    
                    # 4. 提取類型 (通常在按鈕 button 或 span 標籤內)
                    # 這裡尋找卡片下方的 categories 區域
                    categories_div = item.find('div', class_='categories')
                    if categories_div:
                        # 找到所有類型按鈕並組合成字串，例如 "劇情, 愛情"
                        buttons = categories_div.find_all('button')
                        categories_list = [btn.text.strip() for btn in buttons]
                        categories = ", ".join(categories_list)
                    else:
                        categories = "無類型"
                    
                    # 將這部電影的資料寫入 CSV
                    writer.writerow([title, image_url, score, categories])
            else:
                print(f"第 {page} 頁請求失敗，狀態碼: {response.status_code}")

        except Exception as e:
            print(f"爬取第 {page} 頁時發生錯誤: {e}")
        
        # 禮貌性暫停 1 秒，避免對伺服器造成過大負擔
        time.sleep(1)

print("-" * 30)
print(f"爬取完成！資料已儲存至 {csv_filename}")