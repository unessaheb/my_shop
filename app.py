from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse
import sqlite3
import os
import uuid
import base64

DB_NAME = "jorvajoor.db"
ADMIN_PASSWORD = "unes123unes123##"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY AUTOINCREMENT, p_code TEXT, name TEXT, price TEXT, desc TEXT, image_base64 TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY AUTOINCREMENT, tracking_code TEXT, name TEXT, phone TEXT, address TEXT, total INTEGER, status TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    c.execute('''CREATE TABLE IF NOT EXISTS chats (id INTEGER PRIMARY KEY AUTOINCREMENT, customer_name TEXT, message TEXT, reply TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    c.execute('''CREATE TABLE IF NOT EXISTS ads (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, image_base64 TEXT)''')
    
    settings = {"shop_name": "جورواجور", "phone": "09123456789", "address": "خیابان اصلی، پلاک ۱", "guide": "به فروشگاه ما خوش آمدید! برای خرید، محصول را انتخاب کرده و به سبد اضافه کنید. پرداخت در محل."}
    for k, v in settings.items():
        c.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (k, v))
    
    c.execute("SELECT COUNT(*) FROM products")
    if c.fetchone()[0] == 0:
        c.execute("INSERT INTO products (p_code, name, price, desc, image_base64) VALUES (?, ?, ?, ?, ?)", ("J-1001", "محصول نمونه", "۱۰۰,۰۰۰ تومان", "توضیحات نمونه", ""))
    conn.commit()
    conn.close()

init_db()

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
        .menu-content a:hover { background: var(--pink); }
        
        .container { max-width: 1000px; margin: 20px auto; padding: 0 15px; }
        /* استایل بخش جستجو */
        .search-box { display: flex; gap: 10px; margin-bottom: 20px; }
        .search-box input { flex: 1; padding: 15px; border-radius: 10px; border: 2px solid var(--wood); font-size: 16px; font-family: Tahoma; outline: none; }
        .search-box button { padding: 15px 30px; background: var(--wood); color: white; border: none; border-radius: 10px; font-size: 16px; cursor: pointer; font-weight: bold; }
        .search-box button:hover { background: #6b4423; }

        .ads-container { display: flex; overflow-x: auto; gap: 10px; margin-bottom: 20px; }
        .ad { flex: 0 0 auto; background: var(--pink); padding: 15px; border-radius: 10px; font-weight: bold; }
        .ad img { width: 250px; height: 100px; object-fit: cover; border-radius: 5px; }
        
        .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 20px; }
        .card { background: white; padding: 15px; border-radius: 15px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); text-align: center; }
        .card img { width: 100%; height: 200px; object-fit: cover; border-radius: 10px; margin-bottom: 15px; }
        .card h3 { margin: 0 0 5px; color: var(--wood); }
        .card .p_code { font-size: 12px; color: #999; margin-bottom: 10px; }
        .card .price { color: #ec4899; font-weight: bold; font-size: 20px; margin-bottom: 15px; display: block; }
        .btn { background: var(--wood); color: white; padding: 12px 20px; text-decoration: none; border-radius: 8px; font-size: 16px; display: block; width: 100%; box-sizing: border-box; border: none; cursor: pointer; }
        .btn:hover { background: #6b4423; }
        
        .chat-box { background: white; padding: 20px; border-radius: 15px; margin-top: 30px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); }
        .chat-box input, .chat-box textarea { width: 100%; padding: 12px; margin-bottom: 10px; border-radius: 8px; border: 1px solid #ccc; box-sizing: border-box; font-family: Tahoma; }
    </style>
    <script>
        function toggleMenu() {
            var x = document.getElementById("myMenu");
            if (x.style.display === "block") { x.style.display = "none"; } else { x.style.display = "block"; }
        }
    </script>
</head>
<body>
    <div class="header">
        <h1>🛍️ {{SHOP_NAME}}</h1>
        <button class="menu-btn" onclick="toggleMenu()">☰</button>
        <div class="menu-content" id="myMenu">
            <a href="/">خانه</a>
            <a href="/track">🔍 رهگیری سفارش</a>
            <a href="/guide">📖 راهنمای خرید</a>
            <a href="/contact">📞 ارتباط با ما</a>
            <a href="/chat">💬 گفتگو با ادمین</a>
            <a href="/admin">⚙️ ورود مدیر</a>
        </div>
    </div>
    
    <div class="container">
        <!-- بخش جستجو -->
        <div class="search-box">
            <input type="text" id="searchInput" placeholder="نام محصول را جستجو کنید...">
            <button onclick="searchProducts()">جستجو</button>
        </div>

        <div class="ads-container">{{ADS}}</div>
        <div class="grid" id="productsGrid">{{PRODUCTS}}</div>
    </div>

    <script>
        // تابع جستجوی زنده (بدون رفرش صفحه)
        function searchProducts() {
            var query = document.getElementById("searchInput").value.toLowerCase();
            var cards = document.getElementsByClassName("card");
            
            for (var i = 0; i < cards.length; i++) {
                var title = cards[i].getElementsByTagName("h3")[0].innerText.toLowerCase();
                var code = cards[i].getElementsByClassName("p_code")[0].innerText.toLowerCase();
                if (title.includes(query) || code.includes(query)) {
                    cards[i].style.display = "block";
                } else {
                    cards[i].style.display = "none";
                }
            }
        }
        
        // اجرای جستجو با زدن دکمه Enter
        document.getElementById("searchInput").addEventListener("keyup", function(event) {
            if (event.key === "Enter") {
                searchProducts();
            }
        });
    </script>
</body>
</html>
"""

LOGIN_HTML = """
<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>ورود مدیر</title>
<style>body{font-family:Tahoma;background:#4A3B32;color:white;text-align:center;padding:50px 20px;}.form-box{background:#FFFDD0;color:#4A3B32;padding:30px;border-radius:15px;max-width:400px;margin:auto;}input{width:100%;padding:15px;margin-bottom:15px;border-radius:8px;border:1px solid #ccc;box-sizing:border-box;font-size:16px;}button{width:100%;padding:15px;background:#8B5A2B;color:white;border:none;border-radius:8px;font-weight:bold;font-size:16px;cursor:pointer;}</style>
</head><body><div class="form-box"><h2>🔒 ورود مدیر</h2><form method="POST" action="/admin"><input type="password" name="password" placeholder="رمز" required><button type="submit">ورود</button></form></div></body></html>
"""

ADMIN_HTML = """
<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>پنل مدیریت</title>
<style>
body{font-family:Tahoma;background:#4A3B32;color:white;margin:0;padding:20px;}
.container{max-width:1000px;margin:auto;background:#FFFDD0;color:#4A3B32;padding:20px;border-radius:15px;}
h2, h3 { color: #8B5A2B; }
input,select,textarea{width:100%;padding:12px;margin-bottom:10px;border-radius:5px;border:1px solid #ccc;box-sizing:border-box;font-size:16px;font-family:Tahoma;}
button{background:#8B5A2B;color:white;padding:15px;border:none;border-radius:5px;cursor:pointer;width:100%;font-weight:bold;margin-bottom:20px;font-size:16px;}
table{width:100%;margin-top:20px;border-collapse:collapse;font-size:14px;}
th,td{padding:10px;border-bottom:1px solid #ccc;text-align:right;}
.del{background:#ef4444;padding:8px 12px;color:white;text-decoration:none;border-radius:5px;font-size:14px;}
.chat-box{background:#FFB6C1;padding:15px;margin-bottom:10px;border-radius:8px;}
.tab { display: none; } .tab.active { display: block; }
.tab-buttons { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 20px; }
.tab-btn { padding: 10px; background: #e0e0e0; border: none; border-radius: 5px; cursor: pointer; font-weight: bold; }
.tab-btn.active { background: #8B5A2B; color: white; }
</style>
<script>
function showTab(id) {
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.getElementById(id).classList.add('active');
    event.target.classList.add('active');
}
</script>
</head><body>
<div class="container">
<h2>⚙️ پنل مدیریت</h2><a href="/" style="color:#8B5A2B;margin-bottom:20px;display:block;">مشاهده سایت</a>

<div class="tab-buttons">
    <button class="tab-btn active" onclick="showTab('products')">📦 محصولات</button>
    <button class="tab-btn" onclick="showTab('settings')">⚙️ تنظیمات</button>
    <button class="tab-btn" onclick="showTab('chats')">💬 چت‌ها</button>
    <button class="tab-btn" onclick="showTab('ads')">📢 تبلیغات</button>
    <button class="tab-btn" onclick="showTab('orders')">🧾 سفارش‌ها</button>
</div>

<div id="products" class="tab active">
    <h3>افزودن محصول</h3>
    <form method="POST" action="/add_product" enctype="multipart/form-data">
        <input type="text" name="name" placeholder="نام محصول" required>
        <input type="text" name="price" placeholder="قیمت" required>
        <input type="text" name="desc" placeholder="توضیحات" required>
        <input type="file" name="image" accept="image/*" required style="background:#fff;">
        <button type="submit">افزودن</button>
    </form>
    <h3>لیست محصولات</h3>
    <table><tr><th>کد</th><th>عکس</th><th>نام</th><th>قیمت</th><th>عملیات</th></tr>{{ROWS}}</table>
</div>

<div id="settings" class="tab">
    <h3>تغییرات سایت</h3>
    <form method="POST" action="/update_settings">
        <label>نام شاپ:</label><input type="text" name="shop_name" value="{{SHOP_NAME}}" required>
        <label>شماره تماس:</label><input type="text" name="phone" value="{{PHONE}}" required>
        <label>آدرس:</label><input type="text" name="address" value="{{ADDRESS}}" required>
        <label>راهنمای خرید:</label><textarea name="guide" rows="5" required>{{GUIDE}}</textarea>
        <button type="submit">ذخیره تغییرات</button>
    </form>
</div>

<div id="chats" class="tab">
    <h3>پیام‌های مشتریان</h3>
    {{CHATS}}
</div>

<div id="ads" class="tab">
    <h3>افزودن تبلیغ</h3>
    <form method="POST" action="/add_ad" enctype="multipart/form-data">
        <input type="text" name="title" placeholder="متن تبلیغ" required>
        <input type="file" name="image" accept="image/*" style="background:#fff;">
        <button type="submit">افزودن تبلیغ</button>
    </form>
    <h3>تبلیغات فعلی</h3>
    {{AD_ROWS}}
</div>

<div id="orders" class="tab">
    <h3>سفارش‌ها</h3>
    {{ORDERS}}
</div>

</div></body></html>
"""

SIMPLE_PAGE_HTML = """
<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>{{TITLE}}</title>
<style>body{font-family:Tahoma;background:#FFFDD0;text-align:center;padding:50px 20px;color:#4A3B32;}.container{max-width:500px;margin:auto;background:white;padding:30px;border-radius:15px;box-shadow:0 4px 15px rgba(0,0,0,0.1);}a{color:#8B5A2B;text-decoration:none;font-weight:bold;}</style>
</head><body><div class="container"><h2>{{TITLE}}</h2><div style="font-size:18px;line-height:2;">{{CONTENT}}</div><br><br><a href="/">بازگشت به سایت</a></div></body></html>
"""

CHECKOUT_HTML = """
<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>تکمیل سفارش</title>
<style>body{font-family:Tahoma;background:#FFFDD0;padding:20px;color:#4A3B32;}.container{max-width:500px;margin:auto;background:white;padding:20px;border-radius:15px;}input{width:100%;padding:12px;margin-bottom:10px;border-radius:8px;border:1px solid #ccc;box-sizing:border-box;font-size:16px;font-family:Tahoma;}button{width:100%;padding:15px;background:#8B5A2B;color:white;border:none;border-radius:8px;font-size:16px;cursor:pointer;font-weight:bold;}</style>
</head><body><div class="container"><h2>📝 اطلاعات ارسال</h2>
<form method="POST" action="/checkout">
<input type="text" name="name" placeholder="نام و نام خانوادگی" required>
<input type="text" name="phone" placeholder="شماره تماس" required>
<input type="text" name="address" placeholder="آدرس کامل" required>
<button type="submit">ثبت نهایی سفارش</button>
</form></div></body></html>
"""

TRACK_HTML = """
<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>رهگیری</title>
<style>body{font-family:Tahoma;background:#FFFDD0;text-align:center;padding:50px 20px;color:#4A3B32;}.container{max-width:500px;margin:auto;background:white;padding:30px;border-radius:15px;}input{width:100%;padding:15px;margin-bottom:15px;border-radius:8px;border:1px solid #ccc;box-sizing:border-box;font-size:18px;}button{width:100%;padding:15px;background:#8B5A2B;color:white;border:none;border-radius:8px;font-size:16px;font-weight:bold;cursor:pointer;}.result{background:#FFB6C1;color:#4A3B32;padding:20px;border-radius:10px;margin-top:20px;font-size:18px;}</style>
</head><body><div class="container"><h2>🔍 رهگیری</h2><form method="GET" action="/track"><input type="text" name="code" placeholder="کد رهگیری" required><button type="submit">رهگیری</button></form><div class="result">{{RESULT}}</div><br><a href="/" style="color:#8B5A2B;">بازگشت</a></div></body></html>
"""

CHAT_CLIENT_HTML = """
<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>گفتگو با ادمین</title>
<style>body{font-family:Tahoma;background:#FFFDD0;padding:20px;color:#4A3B32;}.container{max-width:500px;margin:auto;background:white;padding:20px;border-radius:15px;}input,textarea{width:100%;padding:12px;margin-bottom:10px;border-radius:8px;border:1px solid #ccc;box-sizing:border-box;font-family:Tahoma;}button{width:100%;padding:15px;background:#8B5A2B;color:white;border:none;border-radius:8px;font-weight:bold;font-size:16px;}</style>
</head><body><div class="container"><h2>💬 گفتگو با ادمین</h2>
<form method="POST" action="/send_chat">
<input type="text" name="name" placeholder="نام شما" required>
<textarea name="message" placeholder="پیام شما..." rows="4" required></textarea>
<button type="submit">ارسال پیام</button>
</form><br><a href="/" style="color:#8B5A2B;">بازگشت</a></div></body></html>
"""

class Handler(BaseHTTPRequestHandler):
    def send(self, code, text, ctype="text/html; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(text.encode('utf-8'))))
        self.end_headers()
        self.wfile.write(text.encode('utf-8'))

    def cookie(self, name):
        c = self.headers.get('Cookie', '')
        for p in c.split(';'):
            if name in p: return p.split('=')[1].strip()
        return None

    def do_GET(self):
        p = urlparse(self.path).path
        q = parse_qs(urlparse(self.path).query)
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()

        def get_setting(k):
            c.execute("SELECT value FROM settings WHERE key=?", (k,))
            return c.fetchone()[0]

        if p == "/":
            shop_name = get_setting("shop_name")
            c.execute("SELECT * FROM products")
            prods = c.fetchall()
            
            cards = ""
            for x in prods:
                img = x[5] if x[5] else "https://via.placeholder.com/300"
                cards += f'<div class="card"><img src="{img}"><h3>{x[2]}</h3><div class="p_code">کد: {x[1]}</div><p>{x[4]}</p><span class="price">{x[3]}</span><a href="/checkout?id={x[0]}" class="btn">خرید</a></div>'
            
            c.execute("SELECT * FROM ads")
            ads = c.fetchall()
            ads_html = ""
            for a in ads:
                if a[2]:
                    ads_html += f'<div class="ad"><img src="{a[2]}"></div>'
                else:
                    ads_html += f'<div class="ad">{a[1]}</div>'
            
            html = SHOP_HTML.replace("{{SHOP_NAME}}", shop_name).replace("{{PRODUCTS}}", cards).replace("{{ADS}}", ads_html)
            self.send(200, html)

        elif p == "/guide":
            self.send(200, SIMPLE_PAGE_HTML.replace("{{TITLE}}", "راهنمای خرید").replace("{{CONTENT}}", get_setting("guide")))
            
        elif p == "/contact":
            content = f"شماره تماس: <b>{get_setting('phone')}</b><br><br>آدرس: <b>{get_setting('address')}</b>"
            self.send(200, SIMPLE_PAGE_HTML.replace("{{TITLE}}", "ارتباط با ما").replace("{{CONTENT}}", content))

        elif p == "/chat":
            self.send(200, CHAT_CLIENT_HTML)

        elif p == "/checkout":
            self.send(200, CHECKOUT_HTML)

        elif p == "/track":
            code = q.get("code", [""])[0]
            c.execute("SELECT status FROM orders WHERE tracking_code=?", (code,))
            row = c.fetchone()
            res = f"وضعیت: <b>{row[0]}</b>" if row else "کد نامعتبر!"
            self.send(200, TRACK_HTML.replace("{{RESULT}}", res))

        elif p == "/admin":
            if self.cookie("admin") == "yes":
                c.execute("SELECT * FROM products")
                prods = c.fetchall()
                rows = "".join(f"<tr><td>{x[1]}</td><td><img src='{x[5]}' width='50'></td><td>{x[2]}</td><td>{x[3]}</td><td><a href='/delete/{x[0]}' class='del'>حذف</a></td></tr>" for x in prods)
                
                c.execute("SELECT * FROM chats ORDER BY id DESC")
                chats = c.fetchall()
                chat_html = ""
                for ch in chats:
                    reply_box = f"<div style='background:white; padding:10px; border-radius:5px; margin-top:5px;'><b>پاسخ شما:</b> {ch[3]}</div>" if ch[3] else f"<form method='POST' action='/reply_chat' style='margin-top:10px;'><input type='hidden' name='chat_id' value='{ch[0]}'><input type='text' name='reply' placeholder='پاسخ...' required><button type='submit' style='padding:10px;'>ارسال پاسخ</button></form>"
                    chat_html += f"<div class='chat-box'><b>{ch[1]}:</b> {ch[2]}<br>{reply_box}</div>"
                if not chat_html: chat_html = "<p>هیچ پیامی وجود ندارد.</p>"

                c.execute("SELECT * FROM ads")
                ads = c.fetchall()
                ad_rows = "".join(f"<div style='background:#eee;padding:10px;margin-bottom:5px;'>{a[1]} <a href='/delete_ad/{a[0]}' class='del'>حذف</a></div>" for a in ads)
                if not ad_rows: ad_rows = "<p>هیچ تبلیغی وجود ندارد.</p>"

                c.execute("SELECT * FROM orders ORDER BY id DESC")
                ords = c.fetchall()
                sts = ["در حال پردازش", "در حال ارسال", "تحویل شده", "لغو شده"]
                ohtml = ""
                for o in ords:
                    opts = "".join(f'<option value="{s}" {"selected" if s == o[6] else ""}>{s}</option>' for s in sts)
                    ohtml += f'<div style="background:#eee;padding:15px;margin-bottom:10px;border-radius:8px;"><b>کد رهگیری:</b> {o[1]}<br><b>مشتری:</b> {o[2]}<br><b>تلفن:</b> {o[3]}<br><b>آدرس:</b> {o[4]}<br><b>مبلغ:</b> {o[5]:,} تومان<br><form method="GET" action="/update_order/{o[1]}"><select name="status" onchange="this.form.submit()">{opts}</select></form></div>'
                if not ohtml: ohtml = "<p>سفارشی وجود ندارد.</p>"

                html = ADMIN_HTML.replace("{{ROWS}}", rows).replace("{{PHONE}}", get_setting("phone")).replace("{{ADDRESS}}", get_setting("address")).replace("{{SHOP_NAME}}", get_setting("shop_name")).replace("{{GUIDE}}", get_setting("guide")).replace("{{CHATS}}", chat_html).replace("{{AD_ROWS}}", ad_rows).replace("{{ORDERS}}", ohtml)
                self.send(200, html)
            else:
                self.send(200, LOGIN_HTML)

        elif p.startswith("/delete/"):
            c.execute("DELETE FROM products WHERE id=?", (p.split("/")[-1],))
            conn.commit()
            self.send_response(302)
            self.send_header("Location", "/admin")
            self.end_headers()
        
        elif p.startswith("/delete_ad/"):
            c.execute("DELETE FROM ads WHERE id=?", (p.split("/")[-1],))
            conn.commit()
            self.send_response(302)
            self.send_header("Location", "/admin")
            self.end_headers()

        elif p.startswith("/update_order/"):
            c.execute("UPDATE orders SET status=? WHERE tracking_code=?", (q.get("status", [""])[0], p.split("/")[-1]))
            conn.commit()
            self.send_response(302)
            self.send_header("Location", "/admin")
            self.end_headers()

        conn.close()

    def do_POST(self):
        p = urlparse(self.path).path
        l = int(self.headers.get('Content-Length', 0))
        raw = self.rfile.read(l)
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()

        if p == "/admin":
            d = parse_qs(raw.decode())
            if d.get("password", [""])[0] == ADMIN_PASSWORD:
                self.send_response(302)
                self.send_header("Location", "/admin")
                self.send_header("Set-Cookie", "admin=yes")
                self.end_headers()
            else:
                self.send(200, LOGIN_HTML.replace("</form>", "<p style='color:red'>رمز اشتباه!</p></form>"))

        elif p == "/add_product":
            if self.cookie("admin") != "yes": return
            b = self.headers.get('Content-Type').split("boundary=")[1].encode()
            parts = raw.split(b'--' + b)
            fd, img = {}, ""
            for x in parts:
                if b'filename="' in x:
                    h, _, body = x.partition(b'\r\n\r\n')
                    img = "data:image/jpeg;base64," + base64.b64encode(body.rstrip(b'\r\n')).decode()
                elif b'name="' in x:
                    h, _, body = x.partition(b'\r\n\r\n')
                    n = h.split(b'name="')[1].split(b'"')[0].decode()
                    fd[n] = body.rstrip(b'\r\n').decode('utf-8', errors='ignore')
            
            c.execute("SELECT COUNT(*) FROM products")
            num = c.fetchone()[0] + 1001
            p_code = f"J-{num}"
            
            c.execute("INSERT INTO products (p_code, name, price, desc, image_base64) VALUES (?, ?, ?, ?, ?)", (p_code, fd.get("name"), fd.get("price"), fd.get("desc"), img))
            conn.commit()
            self.send_response(302)
            self.send_header("Location", "/admin")
            self.end_headers()

        elif p == "/update_settings":
            if self.cookie("admin") != "yes": return
            d = parse_qs(raw.decode())
            for k in ["shop_name", "phone", "address", "guide"]:
                c.execute("UPDATE settings SET value=? WHERE key=?", (d.get(k, [""])[0], k))
            conn.commit()
            self.send_response(302)
            self.send_header("Location", "/admin")
            self.end_headers()

        elif p == "/add_ad":
            if self.cookie("admin") != "yes": return
            b = self.headers.get('Content-Type').split("boundary=")[1].encode()
            parts = raw.split(b'--' + b)
            fd, img = {}, ""
            for x in parts:
                if b'filename="' in x:
                    h, _, body = x.partition(b'\r\n\r\n')
                    img = "data:image/jpeg;base64," + base64.b64encode(body.rstrip(b'\r\n')).decode()
                elif b'name="' in x:
                    h, _, body = x.partition(b'\r\n\r\n')
                    n = h.split(b'name="')[1].split(b'"')[0].decode()
                    fd[n] = body.rstrip(b'\r\n').decode('utf-8', errors='ignore')
            c.execute("INSERT INTO ads (title, image_base64) VALUES (?, ?)", (fd.get("title"), img))
            conn.commit()
            self.send_response(302)
            self.send_header("Location", "/admin")
            self.end_headers()

        elif p == "/reply_chat":
            if self.cookie("admin") != "yes": return
            d = parse_qs(raw.decode())
            c.execute("UPDATE chats SET reply=? WHERE id=?", (d.get("reply", [""])[0], d.get("chat_id", [""])[0]))
            conn.commit()
            self.send_response(302)
            self.send_header("Location", "/admin")
            self.end_headers()

        elif p == "/send_chat":
            d = parse_qs(raw.decode())
            c.execute("INSERT INTO chats (customer_name, message) VALUES (?, ?)", (d.get("name", [""])[0], d.get("message", [""])[0]))
            conn.commit()
            self.send(200, SIMPLE_PAGE_HTML.replace("{{TITLE}}", "پیام ارسال شد").replace("{{CONTENT}}", "پیام شما با موفقیت ثبت شد. به زودی پاسخ می‌دهیم."))

        elif p == "/checkout":
            d = parse_qs(raw.decode())
            cart_id = self.cookie("cart")
            total = 0
            if cart_id:
                c.execute("SELECT price FROM products WHERE id=?", (cart_id,))
                row = c.fetchone()
                if row:
                    try: total = int(''.join(filter(str.isdigit, row[0])))
                    except: pass
            
            code = str(uuid.uuid4().hex)[:6].upper()
            c.execute("INSERT INTO orders (tracking_code, name, phone, address, total, status) VALUES (?, ?, ?, ?, ?, ?)",
                      (code, d.get("name", [""])[0], d.get("phone", [""])[0], d.get("address", [""])[0], total, "در حال پردازش"))
            conn.commit()
            self.send(200, SIMPLE_PAGE_HTML.replace("{{TITLE}}", "✅ سفارش ثبت شد!").replace("{{CONTENT}}", f"کد رهگیری شما: <b>{code}</b><br>همکاران ما به زودی با شما تماس می‌گیرند."))

        conn.close()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
