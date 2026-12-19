"""抓取臺灣銀行牌告匯率（日圓 JPY），寫入 rate.json 供網站使用。"""
import csv, io, json, sys, urllib.request
from datetime import datetime, timezone, timedelta

URL = "https://rate.bot.com.tw/xrt/flcsv/0/day"
req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
raw = urllib.request.urlopen(req, timeout=30).read()
text = raw.decode("utf-8-sig", errors="replace")
row = next((r for r in csv.reader(io.StringIO(text)) if r and r[0].strip() == "JPY"), None)
if not row:
    print(repr(text[:800]))
    sys.exit("找不到 JPY 匯率")
cells = [c.strip() for c in row]
sell = cells.index("本行賣出")
buy = cells.index("本行買入")
def num(v):
    v = float(v)
    if v <= 0:
        raise ValueError
    return v
data = {
    "source": "臺灣銀行牌告匯率",
    "currency": "JPY",
    "cashSell": num(cells[sell + 1]),
    "spotSell": num(cells[sell + 2]),
    "cashBuy": num(cells[buy + 1]),
    "spotBuy": num(cells[buy + 2]),
    "updated": datetime.now(timezone(timedelta(hours=8))).strftime("%Y/%m/%d %H:%M"),
}
old = {}
try:
    old = json.load(open("rate.json", encoding="utf-8"))
except Exception:
    pass
if all(old.get(k) == data[k] for k in ("cashSell", "spotSell", "cashBuy", "spotBuy")):
    print("匯率沒有變動")
    sys.exit(0)
json.dump(data, open("rate.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(data)
