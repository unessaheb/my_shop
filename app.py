from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse
import sqlite3
import os
import uuid
import base64
import json

DB_NAME = "jorvajoor.db"
ADMIN_PASSWORD = "unes123unes123##"

# --- راه‌اندازی دیتابیس ---
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY AUTOINCREMENT, p_code TEXT, name TEXT, price INTEGER, desc TEXT, image_base64 TEXT, category TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY AUTOINCREMENT, tracking_code TEXT, name TEXT, phone TEXT, address TEXT, cart_details TEXT, total_price INTEGER, post_price INTEGER, pay_method TEXT, status TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    c.execute('''CREATE TABLE IF NOT EXISTS chats (id INTEGER PRIMARY KEY AUTOINCREMENT, customer_name TEXT, message TEXT, reply TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    c.execute('''CREATE TABLE IF NOT EXISTS ads (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, image_base64 TEXT)''')
    
    settings = {"shop_name": "جورواجور", "phone": "09123456789", "address": "خیابان اصلی", "guide": "راهنمای خرید...", "post_price": "50000"}
    for k, v in settings.items():
        c.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (k, v))
    conn.commit()
    conn.close()

init_db()

# --- قالب‌ها ---
SHOP_HTML = """
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{SHOP_NAME}}</title>
    <style>
        :root { --wood: #8B5A2B; --pink: #FFB6C1; --cream: #FFFDD0; --dark: #4A3B32; }
        body { font-family: Tahoma, sans-serif; background: var(--cream); margin: 0; color: var(--dark); }
        .header { background: var(--wood); color: white; padding: 15px 20px; display: flex; justify-content: space-between; align-items: center; position: relative; }
        .header h1 { margin: 0; font-size: 22px; }
        .menu-btn { font-size: 26px; cursor: pointer; background: none; border: none; color: white; }
        .menu-content { display: none; position: absolute; top: 60px; right: 10px; background: white; border-radius: 10px; box-shadow: 0 4px 15px rgba(0,0,0,0.2); padding: 10px; width: 200px; z-index: 10; }
        .menu-content a { display: block; padding: 10px; text-decoration: none; color: var(--dark); border-bottom: 1px solid #eee; }
        
        .container { max-width: 1000px; margin: 20px auto; padding: 0 15px; }
        .categories { display: flex; gap: 10px; overflow-x: auto; padding-bottom: 10px; margin-bottom: 20px; }
        .categories a { padding: 10px 20px; background: white; text-decoration: none; color: var(--dark); border-radius: 20px; border: 1px solid var(--wood); font-weight: bold; white-space: nowrap; }
        .categories a:hover { background: var(--pink); }
        
        .search-box { display: flex; gap: 10px; margin-bottom: 20px; }
        .search-box input { flex: 1; padding: 12px; border-radius: 10px; border: 2px solid var(--wood); }
        .search-box button { padding: 12px 20px; background: var(--wood); color: white; border: none; border-radius: 10px; cursor: pointer; }

        .ads-container { display: flex; overflow-x: auto; gap: 10px; margin-bottom: 20px; }
        .ad { flex: 0 0 auto; background: var(--pink); padding: 15px; border-radius: 10px; font-weight: bold; }
        .ad img { width: 250px; height: 100px; object-fit: cover; }
        
        .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 20px; }
        .card { background: white; padding: 15px; border-radius: 15px; text-align: center; box-shadow: 0 4px 10px rgba(0,0,0,0.05); }
        .card img { width: 100%; height: 180px; object-fit: cover; border-radius: 10px; }
        .card .price { color: #ec4899; font-weight: bold; font-size: 18px; display: block; margin: 10px 0; }
        .btn { background: var(--wood); color: white; padding: 10px; text-decoration: none; border-radius: 8px; display: block; border: none; cursor: pointer; }
    </style>
    <script>
        function toggleMenu() { var x = document.getElementById("myMenu"); x.style.display = x.style.display === "block" ? "none" : "block"; }
        function searchProducts() {
            var query = document.getElementById("searchInput").value.toLowerCase();
            var cards = document.getElementsByClassName("card");
            for (var i = 0; i < cards.length; i++) {
                if (cards[i].innerText.toLowerCase().includes(query)) cards[i].style.display = "block";
                else cards[i].style.display = "none";
            }
        }
    </script>
</head>
<body>
    <div class="header">
        <h1>🛍️ {{SHOP_NAME}}</h1>
        <button class="menu-btn" onclick="toggleMenu()">☰</button>
        <div class="menu-content" id="myMenu">
            <a href="/">خانه</a><a href="/cart">🛒 سبد خرید</a><a href="/track">🔍 رهگیری</a>
            <a href="/guide">📖 راهنما</a><a href="/contact">📞 ارتباط</a><a href="/chat">💬 چت با ادمین</a><a href="/admin">⚙️ مدیر</a>
        </div>
    </div>
    <div class="container">
        <div class="search-box">
            <input type="text" id="searchInput" placeholder="جستجو..." onkeyup="searchProducts()">
            <button onclick="searchProducts()">جستجو</button>
        </div>
        <div class="categories">
            <a href="/">همه</a><a href="/?cat=مردانه">مردانه</a><a href="/?cat=زنانه">زنانه</a><a href="/?cat=بچه گانه">بچه گانه</a><a href="/?cat=اکسسوری">اکسسوری</a>
        </div>
        <div class="ads-container">{{ADS}}</div>
        <div class="grid">{{PRODUCTS}}</div>
    </div>
</body>
</html>
"""

CART_HTML = """
<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>سبد خرید</title>
<style>body{font-family:Tahoma;background:#FFFDD0;padding:20px;color:#4A3B32;}.container{max-width:600px;margin:auto;background:white;padding:20px;border-radius:15px;}.item{display:flex;justify-content:space-between;padding:10px 0;border-bottom:1px solid #eee;}.total{font-size:20px;font-weight:bold;margin-top:20px;color:#8B5A2B;}.btn{display:block;width:100%;padding:15px;background:#8B5A2B;color:white;text-align:center;text-decoration:none;border-radius:8px;margin-top:20px;border:none;cursor:pointer;}</style>
</head><body><div class="container"><h2>🛒 سبد خرید</h2>{{ITEMS}}<div class="total">جمع کل: {{TOTAL}} تومان</div>
<a href="/checkout" class="btn">ادامه و نهایی کردن خرید</a></div></body></html>
"""

CHECKOUT_HTML = """
<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>تصفیه حساب</title>
<style>body{font-family:Tahoma;background:#FFFDD0;padding:20px;color:#4A3B32;}.container{max-width:600px;margin:auto;background:white;padding:20px;border-radius:15px;}input,select{width:100%;padding:12px;margin-bottom:10px;border-radius:8px;border:1px solid #ccc;box-sizing:border-box;font-size:16px;font-family:Tahoma;}.radio-group{display:flex;gap:20px;margin-bottom:20px;}button{width:100%;padding:15px;background:#8B5A2B;color:white;border:none;border-radius:8px;font-size:16px;font-weight:bold;cursor:pointer;}</style>
</head><body><div class="container"><h2>📝 تصفیه حساب و ارسال</h2>
<p>هزینه پست: <b>{{POST_PRICE}} تومان</b></p>
<form method="POST" action="/checkout">
<input type="text" name="name" placeholder="نام و نام خانوادگی" required>
<input type="text" name="phone" placeholder="شماره تماس" required>
<textarea name="address" placeholder="آدرس کامل پستی" required></textarea>
<h3>روش پرداخت:</h3>
<div class="radio-group">
    <label><input type="radio" name="pay_method" value="پرداخت در محل" required> پرداخت در محل (فقط هزینه پست)</label>
    <label><input type="radio" name="pay_method" value="پرداخت آنلاین" required> پرداخت آنلاین (پست + جنس)</label>
</div>
<button type="submit">ثبت نهایی</button>
</form></div></body></html>
"""

TRACK_HTML = """
<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>رهگیری</title>
<style>body{font-family:Tahoma;background:#FFFDD0;text-align:center;padding:50px 20px;color:#4A3B32;}.container{max-width:500px;margin:auto;background:white;padding:20px;border-radius:15px;}input{width:100%;padding:12px;margin-bottom:10px;border-radius:8px;border:1px solid #ccc;box-sizing:border-box;}.result{background:#FFB6C1;padding:20px;border-radius:10px;margin-top:20px;}</style>
</head><body><div class="container"><h2>🔍 رهگیری</h2><form method="GET" action="/track"><input type="text" name="code" placeholder="کد رهگیری" required><button type="submit" style="width:100%;padding:12px;background:#8B5A2B;color:white;border:none;border-radius:8px;">رهگیری</button></form><div class="result">{{RESULT}}</div><br><a href="/">بازگشت</a></div></body></html>
"""

LOGIN_HTML = """
<html lang="fa" dir="rtl"><body style="font-family:Tahoma;background:#4A3B32;text-align:center;padding:50px;"><div style="background:#FFFDD0;padding:30px;border-radius:15px;max-width:400px;margin:auto;"><h2>ورود مدیر</h2><form method="POST" action="/admin"><input type="password" name="password" placeholder="رمز" required style="width:100%;padding:12px;margin-bottom:10px;"><button type="submit" style="width:100%;padding:12px;background:#8B5A2B;color:white;border:none;border-radius:5px;">ورود</button></form></div></body></html>
"""

ADMIN_HTML = """
<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>پنل مدیریت</title>
<style>body{font-family:Tahoma;background:#4A3B32;color:white;margin:0;padding:20px;}.container{max-width:1000px;margin:auto;background:#FFFDD0;color:#4A3B32;padding:20px;border-radius:15px;}input,select,textarea{width:100%;padding:10px;margin-bottom:10px;border-radius:5px;border:1px solid #ccc;box-sizing:border-box;}.btn{background:#8B5A2B;color:white;padding:10px;border:none;border-radius:5px;cursor:pointer;width:100%;}.tab{display:none;}.tab.active{display:block;}.tab-btn{padding:10px;background:#ddd;border:none;border-radius:5px;cursor:pointer;margin-left:5px;}.tab-btn.active{background:#8B5A2B;color:white;}.order-box{background:#fff;padding:15px;margin-bottom:10px;border-radius:8px;border-right:5px solid #8B5A2B;}</style>
<script>function showTab(id){document.querySelectorAll('.tab').forEach(t=>t.classList.remove('active'));document.querySelectorAll('.tab-btn').forEach(b=>b.classList.remove('active'));document.getElementById(id).classList.add('active');event.target.classList.add('active');}</script>
</head><body><div class="container"><h2>⚙️ پنل مدیریت</h2><a href="/" style="color:#8B5A2B;">مشاهده سایت</a><br><br>
<div><button class="tab-btn active" onclick="showTab('orders')">🧾 سفارش‌ها</button><button class="tab-btn" onclick="showTab('products')">📦 محصولات</button><button class="tab-btn" onclick="showTab('settings')">⚙️ تنظیمات</button><button class="tab-btn" onclick="showTab('chats')">💬 چت‌ها</button></div>

<div id="orders" class="tab active"><h3>سفارش‌ها و کدهای رهگیری</h3>{{ORDERS}}</div>

<div id="products" class="tab"><h3>افزودن محصول</h3>
<form method="POST" action="/add_product" enctype="multipart/form-data">
<input type="text" name="name" placeholder="نام" required>
<input type="number" name="price" placeholder="قیمت (عدد)" required>
<select name="category"><option>مردانه</option><option>زنانه</option><option>بچه گانه</option><option>اکسسوری</option></select>
<input type="text" name="desc" placeholder="توضیحات" required>
<input type="file" name="image" accept="image/*" required>
<button type="submit" class="btn">افزودن</button>
</form>
<h3>محصولات</h3><table border="1" style="width:100%;">{{ROWS}}</table></div>

<div id="settings" class="tab"><h3>تنظیمات</h3>
<form method="POST" action="/update_settings">
<input type="text" name="shop_name" value="{{SHOP_NAME}}" placeholder="نام شاپ">
<input type="text" name="phone" value="{{PHONE}}" placeholder="شماره تماس">
<input type="text" name="address" value="{{ADDRESS}}" placeholder="آدرس">
<input type="number" name="post_price" value="{{POST_PRICE}}" placeholder="هزینه پست">
<textarea name="guide" rows="5">{{GUIDE}}</textarea>
<button type="submit" class="btn">ذخیره</button>
</form></div>

<div id="chats" class="tab"><h3>چت مشتریان</h3>{{CHATS}}</div>

</div></body></html>
"""

class Handler(BaseHTTPRequestHandler):
    def send(self, code, text, ctype="text/html; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(text.encode('utf-8'))))
        self.end_headers()
        self.wfile.write(text.encode('utf-8'))

    def cookie(self, name):
        for c in self.headers.get('Cookie', '').split(';'):
            if name in c: return c.split('=')[1].strip()
        return None

    def get_cart_items(self):
        cart_cookie = self.cookie("cart")
        if not cart_cookie: return [], 0
        try: cart_ids = json.loads(cart_cookie)
        except: return [], 0
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        items = []
        total = 0
        for cid in cart_ids:
            c.execute("SELECT * FROM products WHERE id=?", (cid,))
            p = c.fetchone()
            if p:
                items.append(p)
                total += p[3]
        conn.close()
        return items, total

    def do_GET(self):
        p = urlparse(self.path).path
        q = parse_qs(urlparse(self.path).query)
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()

        def get_setting(k):
            c.execute("SELECT value FROM settings WHERE key=?", (k,))
            return c.fetchone()[0]

        if p == "/":
            shop_name, cat = get_setting("shop_name"), q.get("cat", [""])[0]
            c.execute("SELECT * FROM products WHERE category LIKE ?", ('%' + cat + '%',)) if cat else c.execute("SELECT * FROM products")
            prods = c.fetchall()
            cards = ""
            for x in prods:
                img = x[5] if x[5] else "https://via.placeholder.com/300"
                cards += f'<div class="card"><img src="{img}"><h3>{x[2]}</h3><div>کد: {x[1]}</div><p>{x[4]}</p><span class="price">{x[3]:,} تومان</span><a href="/add_to_cart?id={x[0]}" class="btn">افزودن به سبد</a></div>'
            
            c.execute("SELECT * FROM ads"); ads = c.fetchall()
            ads_html = "".join(f'<div class="ad">{f"<img src=\'{a[2]}\'>" if a[2] else a[1]}</div>' for a in ads)
            self.send(200, SHOP_HTML.replace("{{SHOP_NAME}}", shop_name).replace("{{PRODUCTS}}", cards).replace("{{ADS}}", ads_html))

        elif p == "/add_to_cart":
            p_id = q.get("id", [""])[0]
            try: cart_ids = json.loads(self.cookie("cart") or "[]")
            except: cart_ids = []
            cart_ids.append(p_id)
            self.send_response(302)
            self.send_header("Location", "/cart")
            self.send_header("Set-Cookie", f"cart={json.dumps(cart_ids)}")
            self.end_headers()

        elif p == "/cart":
            items, total = self.get_cart_items()
            items_html = "".join(f'<div class="item"><span>{x[2]}</span><span>{x[3]:,} تومان</span></div>' for x in items)
            if not items_html: items_html = "<p>سبد خالی است.</p>"
            self.send(200, CART_HTML.replace("{{ITEMS}}", items_html).replace("{{TOTAL}}", f"{total:,}"))

        elif p == "/checkout":
            post_price = int(get_setting("post_price"))
            self.send(200, CHECKOUT_HTML.replace("{{POST_PRICE}}", f"{post_price:,}"))

        elif p == "/track":
            code = q.get("code", [""])[0]
            c.execute("SELECT status FROM orders WHERE tracking_code=?", (code,))
            row = c.fetchone()
            res = f"وضعیت: <b>{row[0]}</b><br><br><i>منتظر پاسخ ادمین باشید.</i>" if row else "کد نامعتبر!"
            self.send(200, TRACK_HTML.replace("{{RESULT}}", res))

        elif p == "/admin":
            if self.cookie("admin") == "yes":
                c.execute("SELECT * FROM orders ORDER BY id DESC"); ords = c.fetchall()
                ohtml = ""
                sts = ["در حال پردازش", "در حال ارسال", "تحویل شده", "لغو شده"]
                for o in ords:
                    opts = "".join(f'<option value="{s}" {"selected" if s == o[8] else ""}>{s}</option>' for s in sts)
                    ohtml += f'<div class="order-box"><b>کد رهگیری: {o[1]}</b><br>مشتری: {o[2]} | {o[3]}<br>آدرس: {o[4]}<br>روش پرداخت: {o[7]}<br>مبلغ جنس: {o[5]:,} | پست: {o[6]:,}<br><form method="GET" action="/update_order/{o[1]}"><select name="status" onchange="this.form.submit()">{opts}</select></form></div>'
                if not ohtml: ohtml = "<p>سفارشی نیست.</p>"
                
                c.execute("SELECT * FROM products"); prods = c.fetchall()
                rows = "".join(f"<tr><td>{x[1]}</td><td>{x[2]}</td><td>{x[3]}</td><td>{x[6]}</td><td><a href='/delete/{x[0]}'>حذف</a></td></tr>" for x in prods)
                
                c.execute("SELECT * FROM chats ORDER BY id DESC"); chats = c.fetchall()
                chat_html = "".join(f"<div style='background:#FFB6C1;padding:10px;margin-bottom:5px;'><b>{ch[1]}:</b> {ch[2]}<br>{f'<b>پاسخ:</b> {ch[3]}' if ch[3] else f'<form method=POST action=/reply_chat><input type=hidden name=chat_id value={ch[0]}><input name=reply placeholder=پاسخ...><button>ارسال</button></form>'}</div>" for ch in chats)
                if not chat_html: chat_html = "<p>چتی نیست.</p>"

                html = ADMIN_HTML.replace("{{ORDERS}}", ohtml).replace("{{ROWS}}", rows).replace("{{PHONE}}", get_setting("phone")).replace("{{ADDRESS}}", get_setting("address")).replace("{{SHOP_NAME}}", get_setting("shop_name")).replace("{{GUIDE}}", get_setting("guide")).replace("{{POST_PRICE}}", get_setting("post_price")).replace("{{CHATS}}", chat_html)
                self.send(200, html)
            else: self.send(200, LOGIN_HTML)
        
        elif p.startswith("/update_order/"):
            c.execute("UPDATE orders SET status=? WHERE tracking_code=?", (q.get("status", [""])[0], p.split("/")[-1]))
            conn.commit(); self.send_response(302); self.send_header("Location", "/admin"); self.end_headers()

        conn.close()

    def do_POST(self):
        p = urlparse(self.path).path
        raw = self.rfile.read(int(self.headers.get('Content-Length', 0)))
        conn = sqlite3.connect(DB_NAME); c = conn.cursor()

        if p == "/admin":
            if parse_qs(raw.decode()).get("password", [""])[0] == ADMIN_PASSWORD:
                self.send_response(302); self.send_header("Location", "/admin"); self.send_header("Set-Cookie", "admin=yes"); self.end_headers()
            else: self.send(200, LOGIN_HTML.replace("</form>", "<p style='color:red'>رمز اشتباه!</p></form>"))

        elif p == "/checkout":
            d = parse_qs(raw.decode())
            items, item_total = self.get_cart_items()
            post_price = int(load_data := c.execute("SELECT value FROM settings WHERE key='post_price'").fetchone()[0])
            code = str(uuid.uuid4().hex)[:6].upper()
            
            c.execute("INSERT INTO orders (tracking_code, name, phone, address, total_price, post_price, pay_method, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                      (code, d.get("name", [""])[0], d.get("phone", [""])[0], d.get("address", [""])[0], item_total, post_price, d.get("pay_method", [""])[0], "در حال پردازش"))
            conn.commit()
            
            msg = f"<html><body style='text-align:center;padding:50px;font-family:Tahoma;background:#FFFDD0;'><h1>✅ سفارش ثبت شد!</h1><p>کد رهگیری شما:</p><h2 style='color:#8B5A2B;'>{code}</h2><p>مشخصات و نحوه پرداخت برای ادمین ارسال شد.</p><p>برای دیدن وضعیت، منتظر پاسخ ادمین باشید.</p><a href='/'>بازگشت به سایت</a></body></html>"
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Set-Cookie", "cart=; Max-Age=0"); self.end_headers()
            self.wfile.write(msg.encode('utf-8'))

        conn.close()

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8000))), Handler).serve_forever()
