import csv
import re

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time

# 対象URL
URLS_1 = []
URLS_2 = []
URLS_3 = []
for i in range(60001, 60442, 20):
    URLS_1.append(f"https://www.mizuhobank.co.jp/takarakuji/check/loto/backnumber/loto{i}.html")
for i in range(461, 1882, 20):
    URLS_2.append(f"https://www.mizuhobank.co.jp/takarakuji/check/loto/backnumber/detail.html?fromto={i}_{i+19}&type=loto6")
for i in range(8, 13):
    URLS_3.append(f"https://www.mizuhobank.co.jp/takarakuji/check/loto/loto6/index.html?year=2024&month={i}")
for i in range(1, 8):
    URLS_3.append(f"https://www.mizuhobank.co.jp/takarakuji/check/loto/loto6/index.html?year=2025&month={i}")

options = Options()
options.add_experimental_option('detach', True)
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

collected_data = []
collected_data.append({
    "time": "回数", 
    "num_1": "数字1", 
    "num_2": "数字2", 
    "num_3": "数字3", 
    "num_4": "数字4", 
    "num_5": "数字5", 
    "num_6": "数字6", 
    "num_b": "ボーナス数字"
})

for url in URLS_1:
    driver.get(url)
    time.sleep(1)
    for i in range(2, 22):
        data_item = {
            "time": int(driver.find_element("xpath", f"/html/body/main/article/section[1]/table[1]/tbody/tr[{i}]/th/p").text[1:-1]),
            "num_1": int(driver.find_element("xpath", f"/html/body/main/article/section[1]/table[1]/tbody/tr[{i}]/td[2]/p").text),
            "num_2": int(driver.find_element("xpath", f"/html/body/main/article/section[1]/table[1]/tbody/tr[{i}]/td[3]/p").text),
            "num_3": int(driver.find_element("xpath", f"/html/body/main/article/section[1]/table[1]/tbody/tr[{i}]/td[4]/p").text),
            "num_4": int(driver.find_element("xpath", f"/html/body/main/article/section[1]/table[1]/tbody/tr[{i}]/td[5]/p").text),
            "num_5": int(driver.find_element("xpath", f"/html/body/main/article/section[1]/table[1]/tbody/tr[{i}]/td[6]/p").text),
            "num_6": int(driver.find_element("xpath", f"/html/body/main/article/section[1]/table[1]/tbody/tr[{i}]/td[7]/p").text),
            "num_b": int(driver.find_element("xpath", f"/html/body/main/article/section[1]/table[1]/tbody/tr[{i}]/td[8]/p").text)
        }
        collected_data.append(data_item)

for url in URLS_2:
    driver.get(url)
    time.sleep(1)
    for i in range(2, 22):
        data_item = {
            "time": int(driver.find_element("xpath", f"/html/body/main/article/section[2]/div[1]/table/tbody/tr[{i}]/th").text[1:-1]),
            "num_1": int(driver.find_element("xpath", f"/html/body/main/article/section[2]/div[1]/table/tbody/tr[{i}]/td[2]").text),
            "num_2": int(driver.find_element("xpath", f"/html/body/main/article/section[2]/div[1]/table/tbody/tr[{i}]/td[3]").text),
            "num_3": int(driver.find_element("xpath", f"/html/body/main/article/section[2]/div[1]/table/tbody/tr[{i}]/td[4]").text),
            "num_4": int(driver.find_element("xpath", f"/html/body/main/article/section[2]/div[1]/table/tbody/tr[{i}]/td[5]").text),
            "num_5": int(driver.find_element("xpath", f"/html/body/main/article/section[2]/div[1]/table/tbody/tr[{i}]/td[6]").text),
            "num_6": int(driver.find_element("xpath", f"/html/body/main/article/section[2]/div[1]/table/tbody/tr[{i}]/td[7]").text),
            "num_b": int(driver.find_element("xpath", f"/html/body/main/article/section[2]/div[1]/table/tbody/tr[{i}]/td[8]").text)
        }
        collected_data.append(data_item)

driver.get("https://www.mizuhobank.co.jp/takarakuji/check/loto/backnumber/detail.html?fromto=1901_1917&type=loto6")
time.sleep(1)
for i in range(2, 19):
    data_item = {
        "time": int(driver.find_element("xpath", f"/html/body/main/article/section[2]/div[1]/table/tbody/tr[{i}]/th").text[1:-1]),
        "num_1": int(driver.find_element("xpath", f"/html/body/main/article/section[2]/div[1]/table/tbody/tr[{i}]/td[2]").text),
        "num_2": int(driver.find_element("xpath", f"/html/body/main/article/section[2]/div[1]/table/tbody/tr[{i}]/td[3]").text),
        "num_3": int(driver.find_element("xpath", f"/html/body/main/article/section[2]/div[1]/table/tbody/tr[{i}]/td[4]").text),
        "num_4": int(driver.find_element("xpath", f"/html/body/main/article/section[2]/div[1]/table/tbody/tr[{i}]/td[5]").text),
        "num_5": int(driver.find_element("xpath", f"/html/body/main/article/section[2]/div[1]/table/tbody/tr[{i}]/td[6]").text),
        "num_6": int(driver.find_element("xpath", f"/html/body/main/article/section[2]/div[1]/table/tbody/tr[{i}]/td[7]").text),
        "num_b": int(driver.find_element("xpath", f"/html/body/main/article/section[2]/div[1]/table/tbody/tr[{i}]/td[8]").text)
    }
    collected_data.append(data_item)


for url in URLS_3:
    driver.get(url)
    time.sleep(1)
    for i in range(8, 0, -1):
        data_item = {
            "time": int(driver.find_element("xpath", f"/html/body/main/article/section[1]/div[2]/table[{i}]/tbody/tr[1]/th[2]").text[1:-1]),
            "num_1": int(driver.find_element("xpath", f"/html/body/main/article/section[1]/div[2]/table[{i}]/tbody/tr[3]/td[1]/p/b").text),
            "num_2": int(driver.find_element("xpath", f"/html/body/main/article/section[1]/div[2]/table[{i}]/tbody/tr[3]/td[2]/p/b").text),
            "num_3": int(driver.find_element("xpath", f"/html/body/main/article/section[1]/div[2]/table[{i}]/tbody/tr[3]/td[3]/p/b").text),
            "num_4": int(driver.find_element("xpath", f"/html/body/main/article/section[1]/div[2]/table[{i}]/tbody/tr[3]/td[4]/p/b").text),
            "num_5": int(driver.find_element("xpath", f"/html/body/main/article/section[1]/div[2]/table[{i}]/tbody/tr[3]/td[5]/p/b").text),
            "num_6": int(driver.find_element("xpath", f"/html/body/main/article/section[1]/div[2]/table[{i}]/tbody/tr[3]/td[6]/p/b").text),
            "num_b": int(driver.find_element("xpath", f"/html/body/main/article/section[1]/div[2]/table[{i}]/tbody/tr[4]/td[1]/p/b").text[1:3])
        }
        collected_data.append(data_item)
        
driver.quit()

# すべてのデータ取得が完了した後にCSVに書き出す
if collected_data:  # collected_dataが空でないことを確認
    # CSVファイル名
    filename = "loto6_results.csv"
    
    # 書き出すヘッダー情報（キー名）を取得
    # collected_dataの最初の辞書のキーをヘッダーとして使用
    header = collected_data[0].keys()

    # ファイルを開き、CSVライターを初期化
    # newline=''は空行の挿入を防ぐため
    # encoding='utf-8-sig'はExcelで文字化けしないようにするため
    with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=header)

        # ヘッダーを書き込む
        writer.writeheader()

        # collected_dataの各辞書をCSVの1行として書き込む
        writer.writerows(collected_data)

    print(f"データを'{filename}'に書き込みました。")