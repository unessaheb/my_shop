from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse
import json
import os
import uuid
import base64

DB_FILE = "products.json"
ORDERS_FILE = "orders.json"
SETTINGS_FILE = "settings.json"
CHATS_FILE = "chats.json"
ADMIN_PASSWORD = "unes123unes123##"

def load_data(file, default):
    if os.path.exists(file):
        try:
            with open(file, "r", encoding="utf-8") as f: return json.load(f)
        except: pass
    return default

def save_data(file, data):
    with open(file, "w", encoding="utf-8") as f: json.dump(data, f, ensure_ascii=False, indent=4)

if not os.path.exists(SETTINGS_FILE):
    save_data(SETTINGS_FILE, {
        "shop_name": "جورواجور", "phone": "09123456789", "address": "خیابان اصلی", 
        "guide": "راهنمای خرید...", "card_number": "6037-XXXX-XXXX-XXXX", 
        "card_owner": "نام صاحب کارت", "post_in": "50000", "post_out": "80000"
    })
if not os.path.exists(DB_FILE): save_data(DB_FILE, [])
if not os.path.exists(ORDERS_FILE): save_data(ORDERS_FILE, [])
if not os.path.exists(CHATS_FILE): save_data(CHATS_FILE, [])

BASE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;700&display=swap');
:root { --bg: #f8f9fa; --surface: #ffffff; --text: #212529; --muted: #6c757d; --accent: #d97706; --accent-hover: #b45309; --border: #dee2e6; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: 'Vazirmatn', Tahoma, sans-serif; background: var(--bg); color: var(--text); line-height: 1.7; font-weight: 300; }
.header { background: var(--surface); border-bottom: 1px solid var(--border); padding: 0 5%; display: flex; justify-content: space-between; align-items: center; height: 70px; position: sticky; top: 0; z-index: 100; }
.header h1 { font-size: 22px; font-weight: 700; }
.menu-btn { font-size: 24px; cursor: pointer; background: none; border: none; color: var(--text); display: none; }
.nav-links { display: flex; gap: 25px; }
.nav-links a { text-decoration: none; color: var(--muted); font-weight: 400; font-size: 15px; transition: color 0.2s; }
.nav-links a:hover { color: var(--accent); }
.container { max-width: 1200px; margin: 40px auto; padding: 0 20px; }
.btn { background: var(--text); color: white; padding: 12px 24px; text-decoration: none; border-radius: 4px; display: inline-block; border: none; cursor: pointer; font-size: 15px; transition: background 0.2s; text-align: center; }
.btn:hover { background: var(--accent); }
.btn-accent { background: var(--accent); }
.btn-accent:hover { background: var(--accent-hover); }
input, select, textarea { width: 100%; padding: 14px; margin-bottom: 15px; border: 1px solid var(--border); border-radius: 4px; font-family: inherit; font-size: 15px; background: var(--surface); }
input:focus, select:focus, textarea:focus { outline: none; border-color: var(--accent); }
@media (max-width: 768px) {
    .menu-btn { display: block; }
    .nav-links { display: none; position: absolute; top: 70px; left: 0; right: 0; background: var(--surface); flex-direction: column; gap: 0; border-bottom: 1px solid var(--border); }
    .nav-links.active { display: flex; }
    .nav-links a { padding: 15px 5%; border-bottom: 1px solid var(--bg); }
}
</style>
<script>function toggleMenu() { document.querySelector('.nav-links').classList.toggle('active'); }</script>
"""

SHOP_HTML = f"""<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>{{{{SHOP_NAME}}}}</title>{BASE_CSS}
<style>.hero {{ background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 40px; text-align: center; margin-bottom: 40px; }}.hero h2 {{ font-size: 32px; font-weight: 700; margin-bottom: 10px; }}
.categories {{ display: flex; gap: 10px; overflow-x: auto; margin-bottom: 30px; justify-content: center; }}.categories a {{ padding: 10px 20px; background: var(--surface); color: var(--text); text-decoration: none; border: 1px solid var(--border); border-radius: 50px; font-size: 14px; transition: all 0.2s; }}.categories a:hover, .categories a.active {{ background: var(--text); color: white; border-color: var(--text); }}
.search-box {{ display: flex; gap: 10px; margin-bottom: 40px; max-width: 600px; margin-left: auto; margin-right: auto; }}
.grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 30px; }}
.card {{ background: var(--surface); border-radius: 8px; overflow: hidden; border: 1px solid var(--border); transition: transform 0.3s, box-shadow 0.3s; }}.card:hover {{ transform: translateY(-5px); box-shadow: 0 10px 20px rgba(0,0,0,0.05); }}
.card img {{ width: 100%; height: 250px; object-fit: cover; border-bottom: 1px solid var(--border); }}
.card-body {{ padding: 20px; }}.card h3 {{ font-size: 18px; font-weight: 700; margin-bottom: 5px; }}.card .code {{ font-size: 12px; color: var(--muted); margin-bottom: 15px; }}.card .price {{ font-size: 18px; font-weight: 700; color: var(--accent); margin-bottom: 15px; display: block; }}
</style></head><body>
<div class="header"><h1>🛍️ {{{{SHOP_NAME}}}}</h1><button class="menu-btn" onclick="toggleMenu()">☰</button>
<div class="nav-links"><a href="/">خانه</a><a href="/cart">سبد خرید</a><a href="/track">رهگیری</a><a href="/guide">راهنما</a><a href="/contact">ارتباط</a><a href="/chat">پشتیبانی</a><a href="/admin">مدیر</a></div></div>
<div class="container"><div class="hero"><h2>کالکشن جدید {{{{SHOP_NAME}}}}</h2><p>جدیدترین محصولات با بهترین کیفیت</p></div>
<div class="search-box"><input type="text" id="searchInput" placeholder="جستجوی محصول..." style="margin:0;"><button class="btn" onclick="searchProducts()">جستجو</button></div>
<div class="categories"><a href="/" class="active">همه</a><a href="/?cat=مردانه">مردانه</a><a href="/?cat=زنانه">زنانه</a><a href="/?cat=بچه گانه">بچه گانه</a><a href="/?cat=اکسسوری">اکسسوری</a></div>
<div class="grid">{{{{PRODUCTS}}}}</div></div>
<script>function searchProducts() {{ var q = document.getElementById("searchInput").value.toLowerCase(); var c = document.getElementsByClassName("card"); for (var i = 0; i < c.length; i++) {{ c[i].style.display = c[i].innerText.toLowerCase().includes(q) ? "block" : "none"; }} }}</script></body></html>"""

CART_HTML = f"""<html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">{BASE_CSS}</head><body><div class="header"><h1>🛒 سبد خرید</h1><button class="menu-btn" onclick="toggleMenu()">☰</button><div class="nav-links"><a href="/">ادامه خرید</a></div></div>
<div class="container" style="max-width:800px;"><div style="background:white;padding:30px;border-radius:8px;border:1px solid var(--border);">{{{{ITEMS}}}}</div>
<div style="display:flex;justify-content:space-between;align-items:center;margin-top:30px;padding-top:20px;border-top:1px solid var(--border);"><span style="font-size:18px;">جمع کل:</span><span style="font-size:24px;font-weight:700;color:var(--accent);">{{{{TOTAL}}}} تومان</span></div>
<a href="/checkout" class="btn btn-accent" style="width:100%;margin-top:20px;padding:15px;font-size:18px;">ادامه و پرداخت</a></div></body></html>"""

CHECKOUT_HTML = f"""<html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">{BASE_CSS}</head><body><div class="header"><h1>تکمیل سفارش</h1><button class="menu-btn" onclick="toggleMenu()">☰</button><div class="nav-links"><a href="/cart">بازگشت به سبد</a></div></div>
<div class="container" style="max-width:600px;"><div style="background:white;padding:30px;border-radius:8px;border:1px solid var(--border);">
<form method="POST" action="/pay"><label>نام و نام خانوادگی</label><input type="text" name="name" required>
<label>شماره تماس</label><input type="text" name="phone" required>
<label>آدرس پستی کامل</label><textarea name="address" rows="3" required></textarea>
<label>محل سکونت (هزینه پست)</label><select name="city" required><option value="">لطفاً انتخاب کنید</option><option value="in">داخل استان</option><option value="out">خارج استان</option></select>
<button type="submit" class="btn btn-accent" style="width:100%;">ثبت اطلاعات و رفتن به پرداخت</button></form></div></div></body></html>"""

PAY_HTML = f"""<html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">{BASE_CSS}</head><body><div class="header"><h1>پرداخت</h1></div>
<div class="container" style="max-width:600px;"><div style="background:var(--surface);padding:30px;border-radius:8px;border:1px solid var(--border);text-align:center;">
<h2 style="margin-bottom:20px;">کارت به کارت</h2><p style="color:var(--muted);margin-bottom:10px;">مبلغ قابل پرداخت (با احتساب پست)</p><h3 style="font-size:28px;color:var(--accent);margin-bottom:20px;">{{{{AMOUNT}}}} تومان</h3>
<div style="border:1px solid var(--border);padding:20px;border-radius:8px;background:var(--bg);margin-bottom:20px;"><p>شماره کارت:</p><h2 style="direction:ltr;letter-spacing:2px;margin:5px 0;">{{{{CARD_NUMBER}}}}</h2><p>به نام: <b>{{{{CARD_OWNER}}}}</b></p></div>
<p style="font-size:14px;color:#dc2626;margin-bottom:20px;">پس از واریز، تصویر رسید را بارگذاری کنید تا مدیر تایید کند.</p>
<form method="POST" action="/verify_payment" enctype="multipart/form-data"><input type="hidden" name="token" value="{{{{TOKEN}}}}">
<input type="file" name="receipt" accept="image/*" required style="background:var(--bg);padding:15px;border:1px dashed var(--border);">
<button type="submit" class="btn btn-accent" style="width:100%;margin-top:10px;">ارسال رسید و ثبت سفارش</button></form></div></div></body></html>"""

LOGIN_HTML = f"""<html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">{BASE_CSS}</head><body><div class="container" style="max-width:400px;margin-top:100px;"><div style="background:white;padding:40px;border-radius:8px;border:1px solid var(--border);"><h2 style="text-align:center;margin-bottom:20px;">ورود مدیر</h2><form method="POST" action="/admin"><input type="password" name="password" placeholder="رمز عبور" required><button type="submit" class="btn" style="width:100%;">ورود</button></form></div></div></body></html>"""

ADMIN_HTML = f"""<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">{BASE_CSS}
<style>.tab{{display:none;}}.tab.active{{display:block;}}.tab-btn{{padding:12px 20px;background:none;border:none;border-bottom:2px solid transparent;cursor:pointer;font-size:16px;font-weight:700;color:var(--muted);transition:0.2s;}}.tab-btn.active{{color:var(--text);border-bottom-color:var(--text);}}.admin-table{{width:100%;border-collapse:collapse;margin-top:20px;background:white;border-radius:8px;overflow:hidden;}}.admin-table th, .admin-table td{{padding:15px;text-align:right;border-bottom:1px solid var(--border);}}.admin-table th{{background:var(--bg);font-weight:700;}}.order-box{{background:white;border:1px solid var(--border);border-radius:8px;padding:20px;margin-bottom:20px;}}.form-box{{background:white;padding:30px;border-radius:8px;border:1px solid var(--border);}}</style>
<script>function showTab(id){{document.querySelectorAll('.tab').forEach(t=>t.classList.remove('active'));document.querySelectorAll('.tab-btn').forEach(b=>b.classList.remove('active'));document.getElementById(id).classList.add('active');event.target.classList.add('active');}}</script>
</head><body><div class="header"><h1>پنل مدیریت</h1><div class="nav-links"><a href="/">مشاهده سایت</a></div></div>
<div class="container"><div style="display:flex;border-bottom:1px solid var(--border);margin-bottom:30px;">
<button class="tab-btn active" onclick="showTab('orders')">سفارش‌ها</button><button class="tab-btn" onclick="showTab('products')">محصولات</button><button class="tab-btn" onclick="showTab('settings')">تنظیمات</button><button class="tab-btn" onclick="showTab('chats')">چت‌ها</button></div>

<div id="orders" class="tab active">{{{{ORDERS}}}}</div>

<div id="products" class="tab"><div class="form-box" style="margin-bottom:30px;"><h3>افزودن محصول جدید</h3><form method="POST" action="/add_product" enctype="multipart/form-data">
<input type="text" name="name" placeholder="نام محصول" required><input type="number" name="price" placeholder="قیمت (تومان)" required><input type="number" name="stock" placeholder="موجودی" required>
<select name="category"><option>مردانه</option><option>زنانه</option><option>بچه گانه</option><option>اکسسوری</option></select>
<textarea name="desc" placeholder="توضیحات" rows="3" required></textarea><input type="file" name="image" accept="image/*" required><button type="submit" class="btn" style="width:100%;">افزودن محصول</button></form></div>
<table class="admin-table"><tr><th>کد</th><th>نام</th><th>قیمت</th><th>موجودی</th><th>عملیات</th></tr>{{{{ROWS}}}}</table></div>

<div id="settings" class="tab"><div class="form-box"><h3>تنظیمات سایت</h3><form method="POST" action="/update_settings">
<label>نام شاپ</label><input type="text" name="shop_name" value="{{{{SHOP_NAME}}}}">
<label>شماره تماس</label><input type="text" name="phone" value="{{{{PHONE}}}}">
<label>آدرس</label><input type="text" name="address" value="{{{{ADDRESS}}}}">
<label>شماره کارت</label><input type="text" name="card_number" value="{{{{CARD_NUMBER}}}}">
<label>نام صاحب کارت</label><input type="text" name="card_owner" value="{{{{CARD_OWNER}}}}">
<label>هزینه پست داخل استان</label><input type="number" name="post_in" value="{{{{POST_IN}}}}">
<label>هزینه پست خارج استان</label><input type="number" name="post_out" value="{{{{POST_OUT}}}}">
<label>راهنمای خرید</label><textarea name="guide" rows="4">{{{{GUIDE}}}}</textarea>
<button type="submit" class="btn" style="width:100%;">ذخیره تغییرات</button></form></div></div>

<div id="chats" class="tab">{{{{CHATS}}}}</div></div></body></html>"""

TRACK_HTML = f"""<html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">{BASE_CSS}</head><body><div class="header"><h1>رهگیری سفارش</h1><div class="nav-links"><a href="/">خانه</a></div></div>
<div class="container" style="max-width:500px;"><div class="form-box" style="text-align:center;">
<form method="GET" action="/track"><input type="text" name="code" placeholder="کد رهگیری" required><button type="submit" class="btn" style="width:100%;">بررسی وضعیت</button></form>
<div style="background:var(--bg);padding:20px;border-radius:8px;margin-top:20px;font-weight:700;">{{{{RESULT}}}}</div></div></div></body></html>"""

CHAT_HTML = f"""<html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">{BASE_CSS}
<style>.chat-container{{background:white;border:1px solid var(--border);border-radius:8px;height:500px;display:flex;flex-direction:column;}}.chat-history{{flex:1;padding:20px;overflow-y:auto;display:flex;flex-direction:column;gap:15px;}}.msg-user{{background:var(--text);color:white;padding:12px 18px;border-radius:8px 8px 0 8px;align-self:flex-end;max-width:75%;}}.msg-admin{{background:var(--bg);padding:12px 18px;border-radius:8px 8px 8px 0;align-self:flex-start;max-width:75%;border:1px solid var(--border);}}.chat-input{{display:flex;gap:10px;padding:20px;border-top:1px solid var(--border);}}</style>
</head><body><div class="header"><h1>پشتیبانی</h1><div class="nav-links"><a href="/">خانه</a></div></div>
<div class="container" style="max-width:700px;"><div class="chat-container"><div class="chat-history" id="chat-box">{{{{MESSAGES}}}}</div>
<form method="POST" action="/send_chat" class="chat-input"><input type="text" name="name" placeholder="نام شما" required style="width:150px;margin:0;"><input type="text" name="message" placeholder="پیام خود را بنویسید..." required style="flex:1;margin:0;"><button type="submit" class="btn">ارسال</button></form></div></div>
<script>document.getElementById('chat-box').scrollTop = document.getElementById('chat-box').scrollHeight;</script></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def send(self, code, text, ctype="text/html; charset=utf-8"):
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(text.encode('utf-8')))); self.end_headers(); self.wfile.write(text.encode('utf-8'))
    def cookie(self, name):
        for c in self.headers.get('Cookie', '').split(';'):
            if name in c: return c.split('=')[1].strip()
        return None
    def do_GET(self):
        p = urlparse(self.path).path; q = parse_qs(urlparse(self.path).query)
        if p == "/":
            st = load_data(SETTINGS_FILE, {}); prods = load_data(DB_FILE, []); cat = q.get("cat", [""])[0]
            if cat: prods = [x for x in prods if x.get("category") == cat]
            cards = "".join(f'<div class="card"><img src="{x.get("image_base64","")}"><div class="card-body"><h3>{x["name"]}</h3><div class="code">کد: {x["p_code"]}</div><span class="price">{x["price"]:,} تومان</span><a href="/add_to_cart?id={x["id"]}" class="btn" style="width:100%;">افزودن به سبد</a></div></div>' for x in prods if x.get("stock", 1) > 0)
            self.send(200, SHOP_HTML.replace("{{SHOP_NAME}}", st.get("shop_name","")).replace("{{PRODUCTS}}", cards))
        elif p == "/add_to_cart":
            p_id = q.get("id", [""])[0]
            try: cart = json.loads(self.cookie("cart") or "[]")
            except: cart = []
            cart.append(p_id); self.send_response(302); self.send_header("Location", "/cart"); self.send_header("Set-Cookie", f"cart={json.dumps(cart)}"); self.end_headers()
        elif p == "/remove_from_cart":
            p_id = q.get("id", [""])[0]
            try: cart = json.loads(self.cookie("cart") or "[]")
            except: cart = []
            if p_id in cart: cart.remove(p_id)
            self.send_response(302); self.send_header("Location", "/cart"); self.send_header("Set-Cookie", f"cart={json.dumps(cart)}"); self.end_headers()
        elif p == "/cart":
            try: cart = json.loads(self.cookie("cart") or "[]")
            except: cart = []
            prods = load_data(DB_FILE, []); items, total = "", 0
            for cid in cart:
                item = next((x for x in prods if str(x["id"]) == cid), None)
                if item: items += f'<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--border);padding:15px 0;"><div><b>{item["name"]}</b><br><span style="color:var(--muted);">{item["price"]:,} تومان</span></div><a href="/remove_from_cart?id={item["id"]}" style="color:#dc2626;text-decoration:none;font-size:14px;">حذف</a></div>'; total += item["price"]
            self.send(200, CART_HTML.replace("{{ITEMS}}", items if items else "<p style='text-align:center;color:var(--muted);'>سبد خرید شما خالی است.</p>").replace("{{TOTAL}}", f"{total:,}"))
        elif p == "/checkout": self.send(200, CHECKOUT_HTML)
        elif p == "/track":
            code = q.get("code", [""])[0]; ords = load_data(ORDERS_FILE, []); f = next((o for o in ords if o["tracking_code"] == code), None)
            res = f"وضعیت سفارش: <span style='color:var(--accent);'>{f['status']}</span>" if f else "کد رهگیری نامعتبر است."
            self.send(200, TRACK_HTML.replace("{{RESULT}}", res))
        elif p == "/admin":
            if self.cookie("admin") == "yes":
                st = load_data(SETTINGS_FILE, {}); prods = load_data(DB_FILE, []); ords = load_data(ORDERS_FILE, []); chats = load_data(CHATS_FILE, [])
                rows = "".join(f"<tr><td>{x['p_code']}</td><td>{x['name']}</td><td>{x['price']:,}</td><td>{x.get('stock',0)}</td><td><a href='/edit_stock/{x['id']}' style='color:#2563eb;text-decoration:none;'>موجودی</a> | <a href='/delete/{x['id']}' style='color:#dc2626;text-decoration:none;'>حذف</a></td></tr>" for x in prods)
                sts = ["در انتظار تایید رسید", "در حال پردازش", "در حال ارسال", "تحویل شده", "لغو شده"]
                ohtml = ""
                for o in ords:
                    opts = "".join(f'<option value="{s}" {"selected" if s==o["status"] else ""}>{s}</option>' for s in sts)
                    receipt = f'<div style="margin-top:15px;"><b>رسید پرداخت:</b><br><img src="{o["receipt"]}" style="max-width:200px;border-radius:4px;border:1px solid var(--border);margin-top:5px;"></div>' if o.get("receipt") else ""
                    approve_btn = f'<a href="/approve_order/{o["token"]}" class="btn btn-accent" style="margin-top:15px;display:block;">✅ تایید پرداخت و صدور کد رهگیری</a>' if o["status"] == "در انتظار تایید رسید" else ""
                    ohtml += f'<div class="order-box"><div style="display:flex;justify-content:space-between;margin-bottom:10px;"><b>کد رهگیری: {o.get("tracking_code", "صادر نشده")}</b><span style="color:var(--muted);font-size:14px;">{o["status"]}</span></div><p><b>مشتری:</b> {o["name"]} - {o["phone"]}</p><p><b>آدرس:</b> {o["address"]}</p><p><b>محل سکونت:</b> {o.get("city", "")}</p><p><b>مبلغ جنس:</b> {o["total_price"]:,} | <b>پست:</b> {o["post_price"]:,}</p>{approve_btn}{receipt}</div>'
                chtml = "".join(f"<div class='order-box'><b>{c['name']}:</b> {c['msg']}<br>{f'<div style=\"margin-top:10px;color:var(--accent);\"><b>پاسخ:</b> {c[\"reply\"]}</div>' if c.get('reply') else f'<form method=POST action=/reply_chat style=\"margin-top:10px;display:flex;gap:10px;\"><input type=hidden name=idx value={i}><input name=reply placeholder=پاسخ... style=\"margin:0;\"><button class=btn>ارسال</button></form>'}</div>" for i, c in enumerate(chats))
                html = ADMIN_HTML.replace("{{ORDERS}}", ohtml or "<p style='color:var(--muted);'>سفارشی ثبت نشده است.</p>").replace("{{ROWS}}", rows).replace("{{CHATS}}", chtml or "<p style='color:var(--muted);'>پیامی وجود ندارد.</p>")
                for k, v in st.items(): html = html.replace(f"{{{{{k.upper()}}}}}", str(v))
                self.send(200, html)
            else: self.send(200, LOGIN_HTML)
        elif p == "/chat":
            chats = load_data(CHATS_FILE, [])
            msgs = "".join(f'<div class="msg-user">{c["msg"]}</div>' + (f'<div class="msg-admin">{c["reply"]}</div>' if c.get("reply") else "") for c in chats)
            self.send(200, CHAT_HTML.replace("{{MESSAGES}}", msgs or "<p style='text-align:center;color:var(--muted);margin-top:20px;'>پیامی وجود ندارد. اولین پیام را بفرستید!</p>"))
        elif p.startswith("/approve_order/"):
            token = p.split("/")[-1]; ords = load_data(ORDERS_FILE, [])
            for o in ords:
                if o["token"] == token:
                    o["tracking_code"] = str(uuid.uuid4().hex)[:6].upper()
                    o["status"] = "در حال پردازش"
            save_data(ORDERS_FILE, ords); self.send_response(302); self.send_header("Location", "/admin"); self.end_headers()
        elif p.startswith("/edit_stock/"):
            p_id = p.split("/")[-1]
            self.send(200, f"<html><head>{BASE_CSS}</head><body><div class='container' style='max-width:400px;margin-top:100px;'><div class='form-box'><h3>ویرایش موجودی</h3><form method='POST' action='/update_stock/{p_id}'><input type='number' name='stock' placeholder='موجودی جدید' required><button type='submit' class='btn' style='width:100%;'>ذخیره</button></form></div></div></body></html>")
        elif p.startswith("/delete/"):
            p_id = p.split("/")[-1]; save_data(DB_FILE, [x for x in load_data(DB_FILE, []) if str(x["id"]) != p_id])
            self.send_response(302); self.send_header("Location", "/admin"); self.end_headers()
        elif p.startswith("/update_order/"):
            code = p.split("/")[-1]; ords = load_data(ORDERS_FILE, [])
            for o in ords:
                if o["tracking_code"] == code: o["status"] = q.get("status", [""])[0]
            save_data(ORDERS_FILE, ords); self.send_response(302); self.send_header("Location", "/admin"); self.end_headers()
    def do_POST(self):
        p = urlparse(self.path).path; raw = self.rfile.read(int(self.headers.get('Content-Length', 0)))
        if p == "/admin":
            if parse_qs(raw.decode()).get("password", [""])[0] == ADMIN_PASSWORD:
                self.send_response(302); self.send_header("Location", "/admin"); self.send_header("Set-Cookie", "admin=yes"); self.end_headers()
            else: self.send(200, LOGIN_HTML.replace("</form>", "<p style='color:#dc2626;text-align:center;margin-bottom:10px;'>رمز اشتباه است.</p></form>"))
        elif p == "/add_product":
            b = self.headers.get('Content-Type').split("boundary=")[1].encode(); parts = raw.split(b'--' + b); fd, img = {}, ""
            for x in parts:
                if b'filename="' in x: h, _, body = x.partition(b'\r\n\r\n'); img = "data:image/jpeg;base64," + base64.b64encode(body.rstrip(b'\r\n')).decode()
                elif b'name="' in x: h, _, body = x.partition(b'\r\n\r\n'); fd[h.split(b'name="')[1].split(b'"')[0].decode()] = body.rstrip(b'\r\n').decode('utf-8', errors='ignore')
            prods = load_data(DB_FILE, []); new_id = max([x["id"] for x in prods], default=0) + 1
            prods.append({"id": new_id, "p_code": f"J-{new_id+1000}", "name": fd.get("name"), "price": int(fd.get("price")), "desc": fd.get("desc"), "category": fd.get("category"), "stock": int(fd.get("stock")), "image_base64": img})
            save_data(DB_FILE, prods); self.send_response(302); self.send_header("Location", "/admin"); self.end_headers()
        elif p == "/update_settings":
            d = parse_qs(raw.decode()); st = load_data(SETTINGS_FILE, {})
            for k in ["shop_name", "phone", "address", "guide", "card_number", "card_owner", "post_in", "post_out"]:
                if k in d: st[k] = d[k][0]
            save_data(SETTINGS_FILE, st); self.send_response(302); self.send_header("Location", "/admin"); self.end_headers()
        elif p == "/pay":
            d = parse_qs(raw.decode())
            try: cart = json.loads(self.cookie("cart") or "[]")
            except: cart = []
            prods = load_data(DB_FILE, []); total = 0; new_prods = []
            for x in prods:
                qty = cart.count(str(x["id"]))
                if qty > 0: total += x["price"] * qty; x["stock"] -= qty
                new_prods.append(x)
            save_data(DB_FILE, new_prods)
            
            st = load_data(SETTINGS_FILE, {})
            city = d.get("city", ["in"])[0]
            post_price = int(st.get("post_in", 50000)) if city == "in" else int(st.get("post_out", 80000))
            
            token = str(uuid.uuid4().hex)[:10]
            ords = load_data(ORDERS_FILE, [])
            ords.append({"token": token, "name": d.get("name")[0], "phone": d.get("phone")[0], "address": d.get("address")[0], "city": "داخل استان" if city=="in" else "خارج استان", "total_price": total, "post_price": post_price, "status": "در انتظار تایید رسید", "tracking_code": "", "receipt": ""})
            save_data(ORDERS_FILE, ords)
            self.send(200, PAY_HTML.replace("{{AMOUNT}}", f"{total+post_price:,}").replace("{{TOKEN}}", token).replace("{{CARD_NUMBER}}", st.get("card_number", "")).replace("{{CARD_OWNER}}", st.get("card_owner", "")))
        elif p == "/verify_payment":
            b = self.headers.get('Content-Type').split("boundary=")[1].encode(); parts = raw.split(b'--' + b); fd, img = {}, ""
            for x in parts:
                if b'filename="' in x: h, _, body = x.partition(b'\r\n\r\n'); img = "data:image/jpeg;base64," + base64.b64encode(body.rstrip(b'\r\n')).decode()
                elif b'name="' in x: h, _, body = x.partition(b'\r\n\r\n'); fd[h.split(b'name="')[1].split(b'"')[0].decode()] = body.rstrip(b'\r\n').decode('utf-8', errors='ignore')
            
            token = fd.get("token"); ords = load_data(ORDERS_FILE, [])
            for o in ords:
                if o["token"] == token: o["receipt"] = img
            save_data(ORDERS_FILE, ords)
            
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Set-Cookie", "cart=; Max-Age=0"); self.end_headers()
            self.wfile.write("<html><body style='text-align:center;padding:50px;font-family:Tahoma;background:#FFF9F0;'><h1>✅ سفارش ثبت شد!</h1><p>رسید شما دریافت شد و در انتظار تایید مدیر است.</p><p>پس از تایید، کد رهگیری برای شما صادر می‌شود.</p><a href='/'>بازگشت</a></body></html>".encode())
        elif p == "/send_chat":
            d = parse_qs(raw.decode()); chats = load_data(CHATS_FILE, [])
            chats.append({"name": d.get("name")[0], "msg": d.get("message")[0], "reply": ""}); save_data(CHATS_FILE, chats)
            self.send_response(302); self.send_header("Location", "/chat"); self.end_headers()
        elif p == "/reply_chat":
            d = parse_qs(raw.decode()); chats = load_data(CHATS_FILE, [])
            chats[int(d.get("idx", [""])[0])]["reply"] = d.get("reply", [""])[0]
            save_data(CHATS_FILE, chats); self.send_response(302); self.send_header("Location", "/admin"); self.end_headers()
        elif p.startswith("/update_stock/"):
            p_id = p.split("/")[-1]; d = parse_qs(raw.decode()); prods = load_data(DB_FILE, [])
            for x in prods:
                if str(x["id"]) == p_id: x["stock"] = int(d.get("stock")[0])
            save_data(DB_FILE, prods); self.send_response(302); self.send_header("Location", "/admin"); self.end_headers()

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8000))), Handler).serve_forever()
