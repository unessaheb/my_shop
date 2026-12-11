
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse
import json
import os
import uuid
import base64
import re

DB_FILE = "products.json"
ORDERS_FILE = "orders.json"
SETTINGS_FILE = "settings.json"
ADMIN_PASSWORD = "unes123unes123##"

def load_data(file, default):
    if os.path.exists(file):
        try:
            with open(file, "r", encoding="utf-8") as f:
                return json.load(f)
        except: pass
    return default

def save_data(file, data):
    with open(file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# --- قالب‌های HTML ---
SHOP_HTML = """
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>فروشگاه بزرگ من</title>
    <style>
        body { font-family: Tahoma; background: #f1f5f9; margin: 0; padding: 0; }
        .header { background: #4f46e5; color: white; padding: 15px 20px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; }
        .header a { color: white; text-decoration: none; margin-left: 15px; font-weight: bold; font-size: 14px; }
        .container { max-width: 900px; margin: 30px auto; padding: 0 20px; }
        .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 20px; }
        .card { background: white; padding: 20px; border-radius: 15px; box-shadow: 0 4px 10px rgba(0,0,0,0.05); text-align: center; }
        .card img { width: 100%; height: 180px; object-fit: cover; border-radius: 10px; margin-bottom: 15px; }
        .card h3 { margin: 0 0 10px; color: #1e293b; font-size: 18px; }
        .card p { color: #64748b; font-size: 14px; margin-bottom: 15px; }
        .card .price { color: #ec4899; font-weight: bold; font-size: 20px; margin-bottom: 15px; display: block; }
        .btn { background: #4f46e5; color: white; padding: 10px 15px; text-decoration: none; border-radius: 8px; font-size: 14px; display: inline-block; border: none; cursor: pointer; }
        .contact-box { background: white; padding: 20px; border-radius: 15px; margin-top: 30px; text-align: center; }
    </style>
</head>
<body>
    <div class="header">
        <h2>🛍️ فروشگاه بزرگ من</h2>
        <div><a href="/">خانه</a><a href="/track">🔍 رهگیری</a><a href="/admin">پنل مدیر</a></div>
    </div>
    <div class="container">
        <div class="grid">{{PRODUCTS}}</div>
        <div class="contact-box"><h3>📞 ارتباط با ما</h3><h2 style="color:#4f46e5;">{{CONTACT_PHONE}}</h2></div>
    </div>
</body>
</html>
"""

LOGIN_HTML = """
<!DOCTYPE html>
<html lang="fa" dir="rtl"><head><meta charset="UTF-8"><title>ورود مدیر</title>
<style>body{font-family:Tahoma;background:#1e293b;color:white;text-align:center;padding-top:100px;}
.form-box{background:#0f172a;padding:30px;border-radius:15px;max-width:400px;margin:auto;}
input{width:100%;padding:12px;margin-bottom:15px;border-radius:8px;border:none;box-sizing:border-box;}
button{width:100%;padding:12px;background:#38bdf8;color:#0f172a;border:none;border-radius:8px;font-weight:bold;cursor:pointer;}</style>
</head><body>
<div class="form-box"><h2>🔒 ورود به پنل مدیریت</h2>
<form method="POST" action="/admin">
<input type="password" name="password" placeholder="رمز عبور" required>
<button type="submit">ورود</button>
</form></div></body></html>
"""

ADMIN_HTML = """
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head><meta charset="UTF-8"><title>پنل مدیریت</title>
<style>
body{font-family:Tahoma;background:#1e293b;color:white;margin:0;padding:20px;}
.container{max-width:1000px;margin:auto;background:#0f172a;padding:30px;border-radius:15px;}
input,select{width:100%;padding:10px;margin-bottom:10px;border-radius:5px;border:none;box-sizing:border-box;font-family:Tahoma;}

button{background:#10b981;color:white;padding:12px;border:none;border-radius:5px;cursor:pointer;width:100%;font-weight:bold;margin-bottom:20px;}
table{width:100%;margin-top:20px;border-collapse:collapse;}
th,td{padding:10px;border-bottom:1px solid #334155;text-align:right;}
.del{background:#ef4444;padding:5px 10px;color:white;text-decoration:none;border-radius:5px;font-size:12px;}
.order-box{background:#334155;padding:15px;margin-bottom:10px;border-radius:8px;display:flex;justify-content:space-between;align-items:center;}
</style></head><body>
<div class="container">
<h2>⚙️ پنل مدیریت</h2>
<a href="/" style="color:#38bdf8;margin-bottom:20px;display:block;">مشاهده سایت</a>

<h3>افزودن محصول جدید (با عکس)</h3>
<form method="POST" action="/add_product" enctype="multipart/form-data">
<input type="text" name="name" placeholder="نام محصول" required>
<input type="text" name="price" placeholder="قیمت (مثلاً ۱۰۰,۰۰۰ تومان)" required>
<input type="text" name="desc" placeholder="توضیحات" required>
<input type="file" name="image" accept="image/*" required style="background:#fff;">
<button type="submit">افزودن محصول</button>
</form>

<h3>تنظیمات شماره تماس</h3>
<form method="POST" action="/update_settings">
<input type="text" name="phone" value="{{PHONE}}" placeholder="شماره تماس" required>
<button type="submit" style="background:#38bdf8;color:#0f172a;">ذخیره شماره</button>
</form>

<h3>محصولات فعلی</h3>
<table>
<tr><th>عکس</th><th>نام</th><th>قیمت</th><th>عملیات</th></tr>
{{ROWS}}
</table>

<h3 style="color:#10b981;margin-top:40px;">📦 مدیریت سفارش‌ها</h3>
{{ORDERS}}
</div></body></html>
"""

CART_HTML = """
<!DOCTYPE html>
<html lang="fa" dir="rtl"><head><meta charset="UTF-8"><title>سبد خرید</title>
<style>body{font-family:Tahoma;background:#f1f5f9;padding:20px;}
.container{max-width:600px;margin:auto;background:white;padding:30px;border-radius:15px;}
.item{display:flex;justify-content:space-between;border-bottom:1px solid #ccc;padding:15px 0;}
.total{font-size:20px;font-weight:bold;color:#4f46e5;margin-top:20px;text-align:left;}
.btn{display:block;width:100%;background:#10b981;color:white;text-align:center;padding:15px;text-decoration:none;border-radius:8px;font-size:18px;margin-top:20px;border:none;cursor:pointer;}</style>
</head><body>
<div class="container"><h2>🛒 سبد خرید</h2>{{ITEMS}}</div></body></html>
"""

TRACK_HTML = """
<!DOCTYPE html>
<html lang="fa" dir="rtl"><head><meta charset="UTF-8"><title>رهگیری سفارش</title>
<style>body{font-family:Tahoma;background:#f1f5f9;text-align:center;padding:50px;}
.container{max-width:500px;margin:auto;background:white;padding:30px;border-radius:15px;}
input{width:100%;padding:12px;margin-bottom:15px;border-radius:8px;border:1px solid #ccc;text-align:center;font-size:18px;}
button{width:100%;padding:12px;background:#4f46e5;color:white;border:none;border-radius:8px;font-size:16px;cursor:pointer;}
.result{background:#e0e7ff;color:#3730a3;padding:20px;border-radius:10px;margin-top:20px;font-size:18px;}</style>
</head><body>
<div class="container">
<h2>🔍 رهگیری سفارش</h2>
<form method="GET" action="/track">
<input type="text" name="code" placeholder="کد رهگیری" required>
<button type="submit">رهگیری</button>
</form>
<div class="result">{{RESULT}}</div>
<a href="/" style="display:block;margin-top:20px;color:#666;text-decoration:none;">بازگشت</a>
</div></body></html>
"""

class ShopHandler(BaseHTTPRequestHandler):
    def _send(self, code, content, ctype="text/html; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(content.encode('utf-8'))))
        self.end_headers()
        self.wfile.write(content.encode('utf-8'))

    def _get_cookie(self, name):
        cookies = self.headers.get('Cookie', '')
        for c in cookies.split(';'):
            if name in c:
                return c.split('=')[1].strip()
        return None

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

if path == "/":
            products = load_data(DB_FILE, [])
            settings = load_data(SETTINGS_FILE, {"phone": "09123456789"})
            cards = ""
            for p in products:
                img_src = p.get("image_base64", "https://via.placeholder.com/180")
                cards += f'<div class="card"><img src="{img_src}"><h3>{p["name"]}</h3><p>{p["desc"]}</p><span class="price">{p["price"]}</span><a href="/add_to_cart?id={p["id"]}" class="btn">افزودن به سبد</a></div>'
            html = SHOP_HTML.replace("{{PRODUCTS}}", cards).replace("{{CONTACT_PHONE}}", settings.get("phone", ""))
            self._send(200, html)

        elif path == "/add_to_cart":
            p_id = query.get("id", [""])[0]
            self.send_response(302)
            self.send_header("Location", "/cart")
            self.send_header("Set-Cookie", f"cart={p_id}")
            self.end_headers()

        elif path == "/cart":
            items, total = "", 0
            cart_id = self._get_cookie("cart")
            products = load_data(DB_FILE, [])
            if cart_id:
                for p in products:
                    if str(p["id"]) == cart_id:
                        items += f'<div class="item"><span>{p["name"]}</span><span>{p["price"]}</span></div>'
                        try: total += int(''.join(filter(str.isdigit, p["price"])))
                        except: pass
            if not items: items = "<p>سبد خرید خالی است.</p>"
            items += f'<div class="total">جمع کل: {total:,} تومان</div>'
            if cart_id:
                items += '<form method="POST" action="/checkout"><button type="submit" class="btn">ثبت سفارش نهایی</button></form>'
            self._send(200, CART_HTML.replace("{{ITEMS}}", items))

        elif path == "/checkout":
            tracking_code = str(uuid.uuid4().hex)[:6].upper()
            orders = load_data(ORDERS_FILE, [])
            orders.append({"code": tracking_code, "total": 500000, "status": "در حال پردازش"})
            save_data(ORDERS_FILE, orders)
            
            msg = f"<html><body style='text-align:center;font-family:Tahoma;padding:50px;'><h1>✅ سفارش ثبت شد!</h1><p>کد رهگیری شما:</p><h2 style='color:#4f46e5;background:#e0e7ff;display:inline-block;padding:10px 20px;border-radius:10px;'>{tracking_code}</h2><p>این کد را برای پیگیری ذخیره کنید.</p><br><a href='/'>بازگشت به سایت</a></body></html>"
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Set-Cookie", "cart=; Max-Age=0")
            self.end_headers()
            self.wfile.write(msg.encode('utf-8'))

        elif path == "/track":
            code = query.get("code", [""])[0]
            result = ""
            if code:
                orders = load_data(ORDERS_FILE, [])
                found = next((o for o in orders if o["code"] == code), None)
                result = f"وضعیت سفارش شما: <b>{found['status']}</b>" if found else "کد رهگیری نامعتبر است!"
            self._send(200, TRACK_HTML.replace("{{RESULT}}", result))

        elif path == "/admin":
            if self._get_cookie("admin_auth") == "yes": self.show_admin()
            else: self._send(200, LOGIN_HTML)

        elif path.startswith("/delete/"):
            p_id = int(path.split("/")[-1])
            products = load_data(DB_FILE, [])
            save_data(DB_FILE, [p for p in products if p["id"] != p_id])
            self.send_response(302)
            self.send_header("Location", "/admin")
            self.end_headers()

        elif path.startswith("/update_order/"):
            order_code = path.split("/")[-1]
            new_status = query.get("status", [""])[0]
            orders = load_data(ORDERS_FILE, [])
            for o in orders:
                if o["code"] == order_code: o["status"] = new_status
            save_data(ORDERS_FILE, orders)
            self.send_response(302)
            self.send_header("Location", "/admin")
            self.end_headers()
        else:
            self._send(404, "Not Found")
def show_admin(self):
        products = load_data(DB_FILE, [])
        settings = load_data(SETTINGS_FILE, {"phone": ""})
        
        rows = ""
        for p in products:
            img_src = p.get("image_base64", "")
            thumb = f'<img src="{img_src}" width="50" height="50" style="object-fit:cover; border-radius:5px;">' if img_src else "بدون عکس"
            rows += f'<tr><td>{thumb}</td><td>{p["name"]}</td><td>{p["price"]}</td><td><a href="/delete/{p["id"]}" class="del">حذف</a></td></tr>'
        
        orders = load_data(ORDERS_FILE, [])
        orders_html = ""
        statuses = ["در حال پردازش", "در حال ارسال", "تحویل شده", "لغو شده"]
        for o in orders:
            options = "".join(f'<option value="{s}" {"selected" if s == o["status"] else ""}>{s}</option>' for s in statuses)
            orders_html += f'<div class="order-box"><div><b>کد:</b> {o["code"]} | <b>وضعیت:</b> {o["status"]}</div><form method="GET" action="/update_order/{o["code"]}"><select name="status" onchange="this.form.submit()">{options}</select></form></div>'
        if not orders_html: orders_html = "<p>سفارشی وجود ندارد.</p>"

        html = ADMIN_HTML.replace("{{ROWS}}", rows).replace("{{ORDERS}}", orders_html).replace("{{PHONE}}", settings.get("phone", ""))
        self._send(200, html)

    def do_POST(self):
        path = urlparse(self.path).path
        
        if path == "/admin":
            length = int(self.headers.get('Content-Length', 0))
            data = parse_qs(self.rfile.read(length).decode('utf-8'))
            if data.get("password", [""])[0] == ADMIN_PASSWORD:
                self.send_response(302)
                self.send_header("Location", "/admin")
                self.send_header("Set-Cookie", "admin_auth=yes")
                self.end_headers()
            else:
                self._send(200, LOGIN_HTML.replace("</form>", "<p style='color:red'>رمز اشتباه!</p></form>"))

        elif path == "/add_product":
            if self._get_cookie("admin_auth") != "yes": return
            
            length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(length)
            ctype = self.headers.get('Content-Type', '')
            
            if 'multipart/form-data' in ctype:
                boundary = ctype.split("boundary=")[1].encode()
                parts = post_data.split(b'--' + boundary)
                
                form_data = {}
                image_b64 = ""

                for part in parts:
                    if b'Content-Disposition' in part:
                        header, _, body = part.partition(b'\r\n\r\n')
                        body = body.rstrip(b'\r\n')
                        name_match = re.search(b'name="([^"]+)"', header)
                        if name_match:
                            field_name = name_match.group(1).decode()
                            if b'filename=' in header:
                                if body:
                                    image_b64 = "data:image/jpeg;base64," + base64.b64encode(body).decode('utf-8')
                            else:
                                form_data[field_name] = body.decode('utf-8')
                
                products = load_data(DB_FILE, [])
                new_id = max([p["id"] for p in products], default=0) + 1
                products.append({
                    "id": new_id,
                    "name": form_data.get("name", ""),
                    "price": form_data.get("price", ""),
                    "desc": form_data.get("desc", ""),
                    "image_base64": image_b64
                })
                save_data(DB_FILE, products)
                
                self.send_response(302)
                self.send_header("Location", "/admin")
                self.end_headers()

elif path == "/update_settings":
            if self._get_cookie("admin_auth") != "yes": return
            length = int(self.headers.get('Content-Length', 0))
            data = parse_qs(self.rfile.read(length).decode('utf-8'))
            save_data(SETTINGS_FILE, {"phone": data.get("phone", [""])[0]})
            self.send_response(302)
            self.send_header("Location", "/admin")
            self.end_headers()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    server = HTTPServer(("0.0.0.0", port), ShopHandler)
    print(f"Server started at port {port}")
    server.serve_forever()
