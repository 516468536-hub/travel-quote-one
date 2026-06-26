# -*- coding: utf-8 -*-
"""旅游报价手机版 - 基于 Python http.server 的纯 Web 应用"""

from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime, date, timedelta
import json, os, urllib.parse

# ===================== 数据层 =====================

ATTRACTIONS = [
    {"name": "野象谷（门票+观光车）", "low": 52, "high": 60},
    {"name": "曼掌村（泥塑）", "low": 10, "high": 10},
    {"name": "曼掌村（豆荚）", "low": 50, "high": 50},
    {"name": "大渡岗采菌子（门票+午餐）", "low": 140, "high": 280},
    {"name": "傣族园（门票+观光车）", "low": 48, "high": 105},
    {"name": "植物园（门票+观光车）", "low": 117, "high": 130},
    {"name": "森林公园（门票+观光车）", "low": 77, "high": 105},
    {"name": "曼听公园（门票+观光车）", "low": 38, "high": 40},
    {"name": "大佛寺（门票+观光车）", "low": 85, "high": 160},
    {"name": "傣秀（普票）", "low": 80, "high": 198},
    {"name": "傣秀（VIP座位）", "low": 130, "high": 260},
    {"name": "傣秀（贵宾）", "low": 180, "high": 360},
    {"name": "湄公河游轮（风味餐）", "low": 135, "high": 280},
    {"name": "湄公河游轮（水果餐）", "low": 135, "high": 280},
    {"name": "湄公河游轮（VIP票）", "low": 235, "high": 480},
    {"name": "澜沧江漂流（漂流）", "low": 60, "high": 220},
    {"name": "澜沧江漂流（快艇）", "low": 100, "high": 300},
    {"name": "傣族园三合一（门电快艇）", "low": 204, "high": 388},
    {"name": "望天树三合一（门船走咖）", "low": 120, "high": 198},
    {"name": "丛林飞跃（A段）", "low": 100, "high": 160},
    {"name": "丛林飞跃（B段）", "low": 190, "high": 350},
    {"name": "花园园（门票）", "low": 32, "high": 40},
    {"name": "花园园（门票+观光车）", "low": 40, "high": 80},
    {"name": "告庄金飞龙快艇", "low": 70, "high": 299},
    {"name": "普洱茶马古道", "low": 80, "high": 120},
    {"name": "普洱小熊猫基地", "low": 150, "high": 160},
    {"name": "曼听公园篝火晚会（普通座位）", "low": 80, "high": 160},
    {"name": "曼听公园篝火晚会（VIP座位）", "low": 120, "high": 280},
]

HOTELS = [
    {"name": "江暮377花园私墅（3钻）", "price": 350},
    {"name": "卓诚温德姆酒店（4钻）", "price": 200},
    {"name": "悦景庄独栋别墅", "price": 700},
    {"name": "悬崖酒店（4钻）", "price": 350},
]

VEHICLES = [
    {"name": "五座车", "price": 300},
    {"name": "七座车", "price": 500},
]

GUIDE_PRICE = 350

# ===================== Admin Data Persistence =====================

ADMIN_DIR = os.path.join(os.path.dirname(__file__), "admin_data")
PRICES_FILE = os.path.join(ADMIN_DIR, "prices.json")
QUOTES_LOG_FILE = os.path.join(ADMIN_DIR, "quotes_log.json")
STATS_FILE = os.path.join(ADMIN_DIR, "stats.json")

def ensure_admin_data():
    os.makedirs(ADMIN_DIR, exist_ok=True)
    if not os.path.exists(PRICES_FILE):
        save_prices()
    if not os.path.exists(QUOTES_LOG_FILE):
        with open(QUOTES_LOG_FILE, "w", encoding="utf-8") as f:
            json.dump({"quotes": []}, f, ensure_ascii=False)
    if not os.path.exists(STATS_FILE):
        today = datetime.now().strftime("%Y-%m-%d")
        with open(STATS_FILE, "w", encoding="utf-8") as f:
            json.dump({"total_visits": 0, "today_visits": 0, "today_date": today, "attraction_counts": {}}, f, ensure_ascii=False)

def load_prices():
    global ATTRACTIONS, HOTELS, VEHICLES
    try:
        with open(PRICES_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if "attractions" in data: ATTRACTIONS = data["attractions"]
        if "hotels" in data: HOTELS = data["hotels"]
        if "vehicles" in data: VEHICLES = data["vehicles"]
    except Exception:
        pass

def save_prices():
    data = {"attractions": ATTRACTIONS, "hotels": HOTELS, "vehicles": VEHICLES}
    with open(PRICES_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def sync_memory():
    load_prices()
    save_prices()

def load_stats():
    try:
        with open(STATS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        today = datetime.now().strftime("%Y-%m-%d")
        return {"total_visits": 0, "today_visits": 0, "today_date": today, "attraction_counts": {}}

def save_stats(stats):
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)

def record_visit():
    stats = load_stats()
    today = datetime.now().strftime("%Y-%m-%d")
    if stats["today_date"] != today:
        stats["today_date"] = today
        stats["today_visits"] = 0
    stats["total_visits"] += 1
    stats["today_visits"] += 1
    save_stats(stats)

def record_attraction_click(name):
    stats = load_stats()
    counts = stats.get("attraction_counts", {})
    counts[name] = counts.get(name, 0) + 1
    stats["attraction_counts"] = counts
    save_stats(stats)

def load_quotes_log():
    try:
        with open(QUOTES_LOG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"quotes": []}

def save_quotes_log(qlog):
    with open(QUOTES_LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(qlog, f, ensure_ascii=False, indent=2)


# ===================== Price Calculation =====================

def calc_total(sel, peak, adults, children, days, vprice, hprice, guide):
    pm = {a["name"]: a for a in ATTRACTIONS}
    t = 0.0
    for n in sel:
        p = pm[n]
        pr = p["high"] if peak else p["low"]
        t += pr * adults + pr * children * 0.5
    t += vprice * days
    rooms = (adults + children + 1) // 2 if adults + children > 0 else 1
    t += hprice * rooms * days
    if guide:
        t += GUIDE_PRICE * days
    return round(t, 2), rooms

# ===================== HTML =====================

with open(os.path.join(os.path.dirname(__file__), "page.html"), "r", encoding="utf-8") as f:
    HTML = f.read()

ADMIN_HTML_PATH = os.path.join(os.path.dirname(__file__), "admin.html")
if os.path.exists(ADMIN_HTML_PATH):
    with open(ADMIN_HTML_PATH, "r", encoding="utf-8") as f:
        ADMIN_HTML = f.read()
else:
    ADMIN_HTML = "<html><body><h1>Admin page not found</h1></body></html>"

# ===================== HTTP Handler =====================

class Handler(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path == "/api/data":
            self.send_json({
                "at": ATTRACTIONS,
                "an": [a["name"] for a in ATTRACTIONS],
                "ho": HOTELS,
                "ve": VEHICLES,
            })
        elif self.path == "/":
            record_visit()
            self.send_html(HTML)
        elif self.path == "/admin":
            self.send_html(ADMIN_HTML)
        elif self.path == "/api/admin/prices":
            data = {
                "attractions": ATTRACTIONS,
                "hotels": HOTELS,
                "vehicles": VEHICLES,
            }
            self.send_json(data)
        elif self.path == "/api/admin/quotes":
            self.handle_get_quotes()
        elif self.path.startswith("/api/admin/quotes/detail"):
            self.handle_get_quote_detail()
        elif self.path == "/api/admin/stats":
            self.handle_get_stats()
        else:
            self.send_error(404)

    def handle_get_quotes(self):
        qd = os.path.join(os.path.expanduser("~"), "旅游报价_quotes")
        quotes = []
        if os.path.exists(qd):
            files = sorted(os.listdir(qd), reverse=True)
            for fn in files:
                if fn.endswith(".txt"):
                    fp = os.path.join(qd, fn)
                    try:
                        mtime = os.path.getmtime(fp)
                        ts = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M:%S")
                        with open(fp, "r", encoding="utf-8") as f:
                            content = f.read()
                        lines = content.strip().split("\n")
                        summary = ""
                        for line in lines:
                            if "总报价" in line or "总价" in line:
                                summary = line.strip()
                                break
                        if not summary and len(lines) > 1:
                            summary = lines[-1].strip()
                        quotes.append({"filename": fn, "time": ts, "summary": summary})
                    except Exception:
                        pass
        self.send_json({"quotes": quotes})

    def handle_get_quote_detail(self):
        qs = urllib.parse.urlparse(self.path).query
        params = urllib.parse.parse_qs(qs)
        fn = params.get("filename", [None])[0]
        if not fn:
            self.send_json({"ok": False, "error": "Missing filename"})
            return
        qd = os.path.join(os.path.expanduser("~"), "旅游报价_quotes")
        fp = os.path.join(qd, fn)
        if not os.path.exists(fp):
            self.send_json({"ok": False, "error": "File not found"})
            return
        with open(fp, "r", encoding="utf-8") as f:
            content = f.read()
        self.send_json({"ok": True, "filename": fn, "content": content})

    def handle_get_stats(self):
        stats = load_stats()
        qd = os.path.join(os.path.expanduser("~"), "旅游报价_quotes")
        total_quotes = 0
        if os.path.exists(qd):
            total_quotes = len([f for f in os.listdir(qd) if f.endswith(".txt")])
        counts = stats.get("attraction_counts", {})
        top10 = sorted(counts.items(), key=lambda x: -x[1])[:10]
        self.send_json({
            "total_visits": stats["total_visits"],
            "today_visits": stats["today_visits"],
            "total_quotes": total_quotes,
            "total_attractions": len(ATTRACTIONS),
            "top_attractions": [{"name": n, "count": c} for n, c in top10],
        })

    def log_quote(self, body, filename):
        qlog = load_quotes_log()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        all_a = []
        for day_obj in body.get("dd", []):
            for a in day_obj.get("attrs", []):
                if a and a not in all_a:
                    all_a.append(a)
        total, _ = calc_total(
            all_a, body.get("p", False),
            body.get("ad", 0), body.get("ch", 0),
            body.get("dy", 0), body.get("vp", 0),
            body.get("hp", 0), body.get("ng", False)
        )
        entry = {
            "filename": filename,
            "time": now,
            "adults": body.get("ad", 0),
            "children": body.get("ch", 0),
            "days": body.get("dy", 0),
            "vehicle": body.get("vt", ""),
            "hotel": body.get("hn", ""),
            "peak": body.get("p", False),
            "total": total,
            "attractions": all_a,
        }
        qlog["quotes"].insert(0, entry)
        save_quotes_log(qlog)
        for a in all_a:
            record_attraction_click(a)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}

        if self.path == "/api/admin/login":
            pw = body.get("password", "")
            self.send_json({"ok": pw == "admin123"})

        elif self.path == "/api/admin/prices":
            global ATTRACTIONS, HOTELS, VEHICLES
            if "attractions" in body: ATTRACTIONS = body["attractions"]
            if "hotels" in body: HOTELS = body["hotels"]
            if "vehicles" in body: VEHICLES = body["vehicles"]
            save_prices()
            self.send_json({"ok": True})

        elif self.path == "/api/admin/attractions/add":
            name = body.get("name", "").strip()
            low = body.get("low", 0)
            high = body.get("high", 0)
            if not name:
                self.send_json({"ok": False, "error": "名称不能为空"})
                return
            ATTRACTIONS.append({"name": name, "low": low, "high": high})
            save_prices()
            self.send_json({"ok": True})

        elif self.path == "/api/admin/attractions/delete":
            name = body.get("name", "").strip()
            ATTRACTIONS[:] = [a for a in ATTRACTIONS if a["name"] != name]
            save_prices()
            self.send_json({"ok": True})

        elif self.path == "/api/admin/hotels/add":
            name = body.get("name", "").strip()
            price = body.get("price", 0)
            if not name:
                self.send_json({"ok": False, "error": "名称不能为空"})
                return
            HOTELS.append({"name": name, "price": price})
            save_prices()
            self.send_json({"ok": True})

        elif self.path == "/api/admin/hotels/delete":
            name = body.get("name", "").strip()
            HOTELS[:] = [h for h in HOTELS if h["name"] != name]
            save_prices()
            self.send_json({"ok": True})

        elif self.path == "/api/admin/vehicles/add":
            name = body.get("name", "").strip()
            price = body.get("price", 0)
            if not name:
                self.send_json({"ok": False, "error": "名称不能为空"})
                return
            VEHICLES.append({"name": name, "price": price})
            save_prices()
            self.send_json({"ok": True})

        elif self.path == "/api/admin/vehicles/delete":
            name = body.get("name", "").strip()
            VEHICLES[:] = [v for v in VEHICLES if v["name"] != name]
            save_prices()
            self.send_json({"ok": True})

        elif self.path == "/api/admin/sync-data":
            sync_memory()
            self.send_json({"ok": True, "attractions": len(ATTRACTIONS), "hotels": len(HOTELS), "vehicles": len(VEHICLES)})

        elif self.path == "/api/admin/stats/visit":
            record_visit()
            self.send_json({"ok": True})

        elif self.path == "/api/calc":
            total, rooms = calc_total(body["a"], body["p"], body["ad"], body["ch"], body["dy"], body["vp"], body["hp"], body["ng"])
            pm = {a["name"]: a for a in ATTRACTIONS}
            ac = sum((pm[n]["high"] if body["p"] else pm[n]["low"]) * body["ad"] + (pm[n]["high"] if body["p"] else pm[n]["low"]) * body["ch"] * 0.5 for n in body["a"])
            lines = [
                "【费用明细】",
                f"景点门票合计：{ac:.2f}元",
                f"车辆费用：{body['vp'] * body['dy']:.2f}元",
                f"住宿费用：{body['hp'] * rooms * body['dy']:.2f}元（{rooms}间房）",
            ]
            if body["ng"]: lines.append(f"导游费用：{GUIDE_PRICE * body['dy']:.2f}元")
            lines.append(f"\n【总报价】¥ {total}")
            self.send_json({"t": total, "dt": "\n".join(lines)})

        elif self.path == "/api/submit":
            dd = body["dd"]
            all_a = []
            for day_obj in dd:
                for a in day_obj["attrs"]:
                    if a and a not in all_a: all_a.append(a)
            total, rooms = calc_total(all_a, body["p"], body["ad"], body["ch"], body["dy"], body["vp"], body["hp"], body["ng"])
            now = datetime.now()
            lines = [
                "=" * 40,
                f"报价单生成时间：{now.strftime('%Y-%m-%d %H:%M:%S')}",
                "=" * 40,
                "【行程安排】",
            ]
            for i, day_obj in enumerate(dd):
                attrs_str = "、".join(day_obj["attrs"]) if day_obj["attrs"] else "无景点"
                lines.append(f"第{i+1}天 ({day_obj['dt']})：{attrs_str}")
            lines += [
                "",
                "【基础配置】",
                f"淡旺季：{'旺季' if body['p'] else '淡季'}",
                f"成人数：{body['ad']}  儿童数：{body['ch']} (儿童半价)",
                f"车辆：{body['vt']}，日租金：{body['vp']}元/天",
                f"住宿：{body['hn']}，单价：{body['hp']}元/间/晚",
                f"导游：{'需要' if body['ng'] else '不需要'} ({GUIDE_PRICE}元/天)",
                "",
                "【费用明细】",
                f"行程总天数：{body['dy']}天",
                f"景点总数：{len(all_a)}个",
            ]
            pm = {a["name"]: a for a in ATTRACTIONS}
            ac = sum((pm[n]["high"] if body["p"] else pm[n]["low"]) * body["ad"] + (pm[n]["high"] if body["p"] else pm[n]["low"]) * body["ch"] * 0.5 for n in all_a)
            lines += [
                f"景点门票合计：{ac:.2f}元",
                f"车辆费用：{body['vp'] * body['dy']}元",
                f"住宿费用：{body['hp'] * rooms * body['dy']}元（{rooms}间房）",
            ]
            if body["ng"]: lines.append(f"导游费用：{GUIDE_PRICE * body['dy']}元")
            lines += ["", f"【总报价】¥ {total}", "=" * 40]
            text = "\n".join(lines)
            qd = os.path.join(os.path.expanduser("~"), "旅游报价_quotes")
            os.makedirs(qd, exist_ok=True)
            fn = f"quote_{now.strftime('%Y%m%d_%H%M%S')}.txt"
            with open(os.path.join(qd, fn), "w", encoding="utf-8") as f:
                f.write(text)
            self.log_quote(body, fn)
            self.send_json({"ok": True, "t": total, "txt": text, "fn": fn})
        else:
            self.send_error(404)

    def send_html(self, html):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))

    def send_json(self, data):
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))

    def send_error(self, code):
        self.send_response(code)
        self.end_headers()

    def log_message(self, fmt, *args):
        pass

if __name__ == "__main__":
    ensure_admin_data()
    load_prices()
    import socket
    try:
        ip = socket.gethostbyname(socket.gethostname())
    except:
        ip = "192.168.0.105"
    print("=" * 50)
    print("  旅游报价 App - 手机版")
    print("=" * 50)
    print()
    print(f"  ✅ 电脑打开：http://localhost:5000")
    print(f"  🔧 管理后台：http://localhost:5000/admin")
    print(f"  📱 手机打开：http://{ip}:5000")
    print()
    print("  ⚠️ 如果手机无法连接，请检查：")
    print("  1. 手机和电脑连的是同一个 WiFi")
    print("  2. 在手机上用 Safari/Chrome 输入上方地址")
    print()
    print("  按 Ctrl+C 停止服务")
    print("=" * 50)
    server = HTTPServer(("0.0.0.0", 5000), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n服务已停止")
        server.server_close()
