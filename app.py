
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse
import json
import os

DB_FILE = "products.json"
ADMIN_PASSWORD = "younes123" # رمز عبور پنل مدیریت

def load_products():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    return [
        {"id": 1, "name": "هدفون بی‌سیم", "price": "۱,۲۰۰,۰۰۰ تومان", "desc": "کیفیت صدای عالی", "icon": "🎧"},
        {"id": 2, "name": "ساعت هوشمند", "price": "۳,۵۰۰,۰۰۰ تومان", "desc": "ضد آب و مناسب ورزش", "icon": "⌚"}
    ]

def save_products(products):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(products, f, ensure_ascii=False, indent=4)

SHOP_HTML = """
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>فروشگاه من</title>
    <style>
        body { font-family: Tahoma; background: #f1f5f9; margin: 0; padding: 0; }
        .header { background: #4f46e5; color: white; padding: 20px; text-align: center; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; }
        .header a { color: white; text-decoration: none; background: #ec4899; padding: 10px 20px; border-radius: 20px; font-weight: bold; font-size: 14px; }
        .container { max-width: 900px; margin: 30px auto; padding: 0 20px; }
        .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 20px; }
        .card { background: white; padding: 20px; border-radius: 15px; box-shadow: 0 4px 10px rgba(0,0,0,0.05); text-align: center; }
        .card .icon { font-size: 60px; margin-bottom: 15px; }
        .card h3 { margin: 0 0 10px; color: #1e293b; font-size: 18px; }
        .card p { color: #64748b; font-size: 14px; margin-bottom: 15px; }
        .card .price { color: #ec4899; font-weight: bold; font-size: 20px; }
    </style>
</head>
<body>
    <div class="header">
        <h2>🛍️ فروشگاه بزرگ من</h2>
        <a href="/admin">ورود مدیر</a>
    </div>
    <div class="container">
        <div class="grid">
            {{PRODUCTS}}
        </div>
    </div>
</body>
</html>
"""

ADMIN_HTML = """
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>پنل مدیریت</title>
    <style>
        body { font-family: Tahoma; background: #1e293b; color: white; margin: 0; padding: 0; }
        .header { background: #0f172a; padding: 20px; text-align: center; display: flex; justify-content: space-between; align-items: center; }
        .header a { color: #38bdf8; text-decoration: none; font-weight: bold; }
        .container { max-width: 800px; margin: 30px auto; padding: 20px; background: #0f172a; border-radius: 15px; }
        h3 { color: #38bdf8; border-bottom: 2px solid #334155; padding-bottom: 10px; }
        input { width: 100%; padding: 12px; margin-bottom: 10px; border-radius: 5px; border: none; box-sizing: border-box; font-family: Tahoma; }
        button { background: #10b981; color: white; padding: 12px 20px; border: none; border-radius: 5px; cursor: pointer; width: 100%; font-weight: bold; font-family: Tahoma; font-size: 16px; }
        button:hover { background: #059669; }
        table { width: 100%; margin-top: 20px; border-collapse: collapse; }
        th, td { padding: 12px; border-bottom: 1px solid #334155; text-align: right; }
        .del-btn { background: #ef4444; padding: 6px 12px; border-radius: 5px; color: white; text-decoration: none; font-size: 12px; }
    </style>
</head>
<body>
    <div class="header">
        <h2>⚙️ پنل مدیریت</h2>
        <a href="/">مشاهده سایت</a>
</div>
    <div class="container">
        <h3>افزودن محصول جدید</h3>
        <form method="POST" action="/add_product">
            <input name="name" placeholder="نام محصول (الزامی)" required>
            <input name="price" placeholder="قیمت (الزامی)" required>
            <input name="desc" placeholder="توضیحات" required>
            <input name="icon" placeholder="ایموجی (مثلاً 📱)" required>
            <button type="submit">افزودن به فروشگاه</button>
        </form>

        <h3>لیست محصولات فعلی</h3>
        <table>
            <tr><th>آیکون</th><th>نام</th><th>قیمت</th><th>عملیات</th></tr>
            {{ROWS}}
        </table>
    </div>
</body>
</html>
"""

class ShopHandler(BaseHTTPRequestHandler):
    def _send(self, code, content, ctype="text/html; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(content.encode('utf-8'))))
        self.end_headers()
        self.wfile.write(content.encode('utf-8'))

    def do_GET(self):
        parsed_path = urlparse(self.path).path
        if parsed_path == "/":
            products = load_products()
            cards = ""
            for p in products:
                cards += f'<div class="card"><div class="icon">{p["icon"]}</div><h3>{p["name"]}</h3><p>{p["desc"]}</p><p class="price">{p["price"]}</p></div>'
            self._send(200, SHOP_HTML.replace("{{PRODUCTS}}", cards))

        elif parsed_path == "/admin":
            products = load_products()
            rows = ""
            for p in products:
                rows += f'<tr><td>{p["icon"]}</td><td>{p["name"]}</td><td>{p["price"]}</td><td><a href="/delete/{p["id"]}" class="del-btn">حذف</a></td></tr>'
            self._send(200, ADMIN_HTML.replace("{{ROWS}}", rows))
        
        elif parsed_path.startswith("/delete/"):
            p_id = int(parsed_path.split("/")[-1])
            products = load_products()
            products = [p for p in products if p["id"] != p_id]
            save_products(products)
            self.send_response(302)
            self.send_header("Location", "/admin")
            self.end_headers()
        else:
            self._send(404, "<h1>صفحه پیدا نشد</h1>")

    def do_POST(self):
        parsed_path = urlparse(self.path).path
        length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(length).decode('utf-8')
        data = parse_qs(post_data)

        if parsed_path == "/add_product":
            products = load_products()
            new_id = max([p["id"] for p in products], default=0) + 1
            products.append({
                "id": new_id,
                "name": data.get("name", [""])[0],
                "price": data.get("price", [""])[0],
                "desc": data.get("desc", [""])[0],
                "icon": data.get("icon", [""])[0]
            })
            save_products(products)
            self.send_response(302)
            self.send_header("Location", "/admin")
            self.end_headers()

if __name__ == "__main__":
    # برای اجرا روی هاست‌ها، پورت به صورت داینامیک خونده می‌شه
    port = int(os.environ.get("PORT", 8000))
    server = HTTPServer(("0.0.0.0", port), ShopHandler)
    print(f"Server started at port {port}")
    server.serve_forever()
