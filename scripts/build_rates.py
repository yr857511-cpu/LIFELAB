"""한국은행(ECOS)에서 은행 주담대 평균 금리를 받아 data/rates.json으로 저장해요.
키가 없으면 ECOS 공개 샘플 키(최근 10건까지)로 받아요. 저장소 Secrets에 ECOS_KEY를 넣으면 그 키를 써요."""
import json, os, sys, urllib.request, datetime

KEY = os.environ.get("ECOS_KEY") or "sample"
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "rates.json")

def latest(stat, item):
    now = datetime.date.today()
    start = (now.replace(day=1) - datetime.timedelta(days=270)).strftime("%Y%m")
    url = f"https://ecos.bok.or.kr/api/StatisticSearch/{KEY}/json/kr/1/10/{stat}/M/{start}/{now:%Y%m}/{item}"
    with urllib.request.urlopen(url, timeout=30) as r:
        rows = json.load(r).get("StatisticSearch", {}).get("row", [])
    rows = [x for x in rows if x.get("DATA_VALUE") not in (None, "")]
    if not rows:
        raise SystemExit(f"no data for {stat}/{item}")
    x = rows[-1]
    return {"m": f'{x["TIME"][:4]}-{x["TIME"][4:6]}', "v": round(float(x["DATA_VALUE"]), 2)}

data = {"mort": latest("121Y006", "BECBLA0302")}  # 예금은행 주택담보대출 금리(신규취급액, 월)
if not (1 <= data["mort"]["v"] <= 15):
    raise SystemExit(f"이상한 값이라 저장 안 함: {data}")

old = None
if os.path.exists(OUT):
    with open(OUT, encoding="utf-8") as f:
        old = json.load(f)
if old and old.get("mort") == data["mort"]:
    print("바뀐 값 없음", data); sys.exit(0)
data["built"] = datetime.date.today().isoformat()
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)
print("저장", data)
