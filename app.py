import os
from functools import wraps
from flask import Flask, render_template_string, request, redirect, url_for, session, flash, jsonify

app = Flask(__name__)
app.secret_key = 'shopwave_secret_key_2024'

# ── Custom template filter for Indian Rupee formatting ────────────────────────
@app.template_filter('inr')
def inr_format(value):
    return "{:,}".format(int(value))

# ── Products ──────────────────────────────────────────────────────────────────
PRODUCTS = [
    {"id": 1,  "name": "Wireless Earbuds Pro",      "price": 12499, "category": "Tech",        "photo": "https://images.unsplash.com/photo-1590658268268-d6fc7aa8d821?auto=format&fit=crop&w=600&q=80", "description": "40-hour battery, adaptive noise cancellation, and premium sound in a pebble-sized case.", "stock": 30, "rating": 4.8, "reviews": 543},
    {"id": 2,  "name": "Smart Watch Series 8",       "price": 24999, "category": "Tech",        "photo": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=600&q=80", "description": "Always-on AMOLED display, SpO2 sensor, 14-day battery life and 5ATM water resistance.", "stock": 18, "rating": 4.7, "reviews": 311},
    {"id": 3,  "name": "Mechanical Keyboard",        "price": 8999,  "category": "Tech",        "photo": "https://images.unsplash.com/photo-1587829741301-dc798b83add3?auto=format&fit=crop&w=600&q=80", "description": "TKL layout, Cherry MX switches, per-key RGB and aircraft-grade aluminium top plate.", "stock": 22, "rating": 4.9, "reviews": 189},
    {"id": 4,  "name": "Bluetooth Speaker",          "price": 5499,  "category": "Tech",        "photo": "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?auto=format&fit=crop&w=600&q=80", "description": "360 degree surround sound, IPX7 waterproof, 24-hour playtime. Perfect for outdoor use.", "stock": 40, "rating": 4.6, "reviews": 274},
    {"id": 5,  "name": "Bamboo Wireless Charger",    "price": 2199,  "category": "Tech",        "photo": "https://images.unsplash.com/photo-1585771724684-38269d6639fd?auto=format&fit=crop&w=600&q=80", "description": "15W Qi2 fast-charging pad in natural bamboo. Compatible with all Qi devices.", "stock": 35, "rating": 4.5, "reviews": 192},
    {"id": 6,  "name": "Gaming Mouse",               "price": 3799,  "category": "Tech",        "photo": "https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?auto=format&fit=crop&w=600&q=80", "description": "25600 DPI optical sensor, 11 programmable buttons, ultra-lightweight 59g shell.", "stock": 28, "rating": 4.7, "reviews": 428},
    {"id": 7,  "name": "Minimal Desk Lamp",          "price": 3299,  "category": "Home",        "photo": "https://images.unsplash.com/photo-1507473885765-e6ed057f782c?auto=format&fit=crop&w=600&q=80", "description": "Sleek aluminium arm lamp with warm LED and stepless dimmer. Perfect for late-night work.", "stock": 15, "rating": 4.8, "reviews": 124},
    {"id": 8,  "name": "Indoor Monstera Plant",      "price": 1199,  "category": "Home",        "photo": "https://images.unsplash.com/photo-1463936575829-25148e1db1b8?auto=format&fit=crop&w=600&q=80", "description": "Live Swiss Cheese plant in a 14cm nursery pot. Thrives in indirect light, low maintenance.", "stock": 20, "rating": 4.9, "reviews": 87},
    {"id": 9,  "name": "Linen Throw Cushion",        "price": 1599,  "category": "Home",        "photo": "https://images.unsplash.com/photo-1555041469-a586c61ea9bc?auto=format&fit=crop&w=600&q=80", "description": "45x45cm stonewashed linen cover with feather-down insert. Available in 6 natural tones.", "stock": 50, "rating": 4.7, "reviews": 211},
    {"id": 10, "name": "Scented Soy Candle Set",     "price": 899,   "category": "Home",        "photo": "https://images.unsplash.com/photo-1603905751371-4bb14974b859?auto=format&fit=crop&w=600&q=80", "description": "Set of 3 hand-poured soy candles — Sandalwood, Jasmine and Sea Salt. 40-hour burn each.", "stock": 60, "rating": 4.8, "reviews": 305},
    {"id": 11, "name": "Rattan Wall Mirror",         "price": 4499,  "category": "Home",        "photo": "https://images.unsplash.com/photo-1618220179428-22790b461013?auto=format&fit=crop&w=600&q=80", "description": "60cm round mirror with handwoven natural rattan frame. Adds warmth to any room.", "stock": 12, "rating": 4.6, "reviews": 68},
    {"id": 12, "name": "Ceramic Pour-Over Set",      "price": 2799,  "category": "Kitchen",     "photo": "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?auto=format&fit=crop&w=600&q=80", "description": "Hand-thrown ceramic dripper with matching carafe and filters. For the ritual coffee drinker.", "stock": 8,  "rating": 4.9, "reviews": 89},
    {"id": 13, "name": "Cast Iron Skillet 26cm",     "price": 3999,  "category": "Kitchen",     "photo": "https://images.unsplash.com/photo-1585515320310-259814833e62?auto=format&fit=crop&w=600&q=80", "description": "Pre-seasoned cast iron with helper handle. Works on all hobs including induction.", "stock": 14, "rating": 4.8, "reviews": 163},
    {"id": 14, "name": "Handmade Ceramic Mug",       "price": 699,   "category": "Kitchen",     "photo": "https://images.unsplash.com/photo-1514866726338-ead4db3aef2b?auto=format&fit=crop&w=600&q=80", "description": "350ml stoneware mug, wheel-thrown with speckled glaze finish. Microwave and dishwasher safe.", "stock": 75, "rating": 4.7, "reviews": 412},
    {"id": 15, "name": "Glass Water Bottle 700ml",   "price": 1299,  "category": "Kitchen",     "photo": "https://images.unsplash.com/photo-1602143407259-b8c5e9e5d928?auto=format&fit=crop&w=600&q=80", "description": "Borosilicate glass with silicone sleeve, bamboo lid. Dishwasher safe, leak-proof.", "stock": 60, "rating": 4.8, "reviews": 267},
    {"id": 16, "name": "Acacia Wood Cutting Board",  "price": 2199,  "category": "Kitchen",     "photo": "https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?auto=format&fit=crop&w=600&q=80", "description": "Extra-large 45x30cm acacia board with juice groove and integrated handle.", "stock": 22, "rating": 4.7, "reviews": 97},
    {"id": 17, "name": "Leather Bifold Wallet",      "price": 1899,  "category": "Accessories", "photo": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?auto=format&fit=crop&w=600&q=80", "description": "Full-grain vegetable-tanned leather. Ages beautifully. 8 card slots and 2 cash pockets.", "stock": 40, "rating": 4.8, "reviews": 308},
    {"id": 18, "name": "Canvas Tote Bag",            "price": 899,   "category": "Accessories", "photo": "https://images.unsplash.com/photo-1591085686350-798c0f9fad46?auto=format&fit=crop&w=600&q=80", "description": "Heavy-duty 12oz canvas with leather handles and internal zip pocket. Fits A4 and laptop.", "stock": 80, "rating": 4.6, "reviews": 145},
    {"id": 19, "name": "Modular Travel Backpack",    "price": 7999,  "category": "Accessories", "photo": "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=600&q=80", "description": "30L capacity with magnetic modular pockets. Recycled ripstop nylon, 15 inch laptop sleeve.", "stock": 9,  "rating": 4.9, "reviews": 421},
    {"id": 20, "name": "Polarised Sunglasses",       "price": 2499,  "category": "Accessories", "photo": "https://images.unsplash.com/photo-1511499767150-a48a237f0083?auto=format&fit=crop&w=600&q=80", "description": "UV400 polarised lenses in acetate frames. Includes hardcase and cleaning cloth.", "stock": 35, "rating": 4.5, "reviews": 193},
    {"id": 21, "name": "Running Shoes Air Max",      "price": 6999,  "category": "Sports",      "photo": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=600&q=80", "description": "Responsive foam midsole, breathable mesh upper. Neutral support for daily training.", "stock": 24, "rating": 4.7, "reviews": 612},
    {"id": 22, "name": "Yoga Mat 6mm",               "price": 1799,  "category": "Sports",      "photo": "https://images.unsplash.com/photo-1601925228843-02e77f5b89ed?auto=format&fit=crop&w=600&q=80", "description": "Eco-friendly TPE mat with alignment lines, non-slip surface and carry strap.", "stock": 45, "rating": 4.8, "reviews": 389},
    {"id": 23, "name": "Adjustable Dumbbell 10kg",   "price": 3499,  "category": "Sports",      "photo": "https://images.unsplash.com/photo-1534438327276-14e5300c3a48?auto=format&fit=crop&w=600&q=80", "description": "Quick-select dial adjusts from 2 to 10kg in 2kg steps. Replaces 5 pairs of dumbbells.", "stock": 16, "rating": 4.6, "reviews": 174},
    {"id": 24, "name": "Insulated Sports Bottle",    "price": 1499,  "category": "Sports",      "photo": "https://images.unsplash.com/photo-1588776814546-ec7e074fa3e7?auto=format&fit=crop&w=600&q=80", "description": "750ml double-wall vacuum insulated. Keeps cold 24h, hot 12h. BPA-free stainless.", "stock": 55, "rating": 4.9, "reviews": 501},
]

USERS = {
    "admin": {"password": "admin123", "name": "Admin User",  "email": "admin@shopwave.com"},
    "demo":  {"password": "demo123",  "name": "Demo User",   "email": "demo@shopwave.com"},
}

ORDERS = []

# ── Helpers ───────────────────────────────────────────────────────────────────
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user' not in session:
            flash('Please log in to continue.', 'info')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def get_cart():
    return session.get('cart', {})

def cart_count():
    return sum(get_cart().values())

def cart_total():
    total = 0
    for pid, qty in get_cart().items():
        p = next((x for x in PRODUCTS if x['id'] == int(pid)), None)
        if p:
            total += p['price'] * qty
    return total

@app.context_processor
def inject_globals():
    return dict(
        cart_count=cart_count(),
        logged_in='user' in session,
        username=session.get('user', ''),
        user_name=session.get('user_name', '')
    )

# ── Shared base HTML ──────────────────────────────────────────────────────────
BASE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{% block title %}ShopWave{% endblock %}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;1,300&family=DM+Sans:wght@300;400;500&display=swap" rel="stylesheet">
<style>
:root {
  --bg:#fafaf8; --surface:#fff; --border:#e8e6e1;
  --text:#1a1916; --muted:#706e69; --accent:#2d2d2a;
  --cta:#1a1916; --cta-hover:#3d3c38;
  --success:#2e7d32; --error:#c62828; --info:#1565c0;
  --radius:8px; --radius-lg:16px;
  --shadow:0 1px 3px rgba(0,0,0,.06),0 4px 16px rgba(0,0,0,.04);
  --shadow-lg:0 8px 32px rgba(0,0,0,.10);
  --font-display:'Cormorant Garamond',Georgia,serif;
  --font-body:'DM Sans',system-ui,sans-serif;
  --t:.2s ease;
}
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
body{font-family:var(--font-body);background:var(--bg);color:var(--text);font-size:15px;line-height:1.6;-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}
img{max-width:100%;display:block}
input,button,select{font-family:inherit;font-size:inherit}

/* NAV */
.nav{position:sticky;top:0;z-index:100;background:rgba(250,250,248,.92);backdrop-filter:blur(12px);border-bottom:1px solid var(--border)}
.nav-inner{max-width:1200px;margin:0 auto;padding:0 2rem;height:64px;display:flex;align-items:center;gap:2rem}
.logo{font-family:var(--font-display);font-size:1.6rem;font-weight:500;letter-spacing:-.02em;white-space:nowrap}
.nav-search{flex:1;max-width:380px;position:relative}
.nav-search input{width:100%;padding:.5rem 1rem;background:var(--border);border:1px solid transparent;border-radius:100px;outline:none;transition:var(--t);font-size:.875rem}
.nav-search input:focus{background:var(--surface);border-color:var(--border)}
.search-dropdown{position:absolute;top:calc(100% + 6px);left:0;right:0;background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);box-shadow:var(--shadow-lg);display:none;z-index:200}
.search-dropdown.open{display:block}
.search-result-item{padding:.75rem 1rem;display:flex;justify-content:space-between;border-bottom:1px solid var(--border);cursor:pointer;transition:var(--t);font-size:.875rem}
.search-result-item:last-child{border-bottom:none}
.search-result-item:hover{background:var(--bg)}
.nav-links{display:flex;align-items:center;gap:1.5rem;margin-left:auto}
.nav-links a{font-size:.875rem;color:var(--muted);transition:var(--t)}
.nav-links a:hover{color:var(--text)}
.cart-btn{background:var(--cta);color:white!important;padding:.45rem 1.1rem;border-radius:100px;font-size:.85rem;font-weight:500;position:relative;transition:var(--t)!important}
.cart-btn:hover{background:var(--cta-hover)!important}
.cart-badge{position:absolute;top:-6px;right:-6px;background:#e53935;color:white;font-size:.65rem;font-weight:700;width:18px;height:18px;border-radius:50%;display:grid;place-items:center}

/* FLASH */
.flash-wrap{position:fixed;top:76px;right:1.5rem;z-index:500;display:flex;flex-direction:column;gap:.5rem}
.flash{padding:.75rem 1.25rem;border-radius:var(--radius);font-size:.875rem;font-weight:500;animation:slideIn .3s ease;box-shadow:var(--shadow-lg);max-width:320px}
.flash--success{background:#e8f5e9;color:var(--success);border:1px solid #a5d6a7}
.flash--error{background:#ffebee;color:var(--error);border:1px solid #ef9a9a}
.flash--info{background:#e3f2fd;color:var(--info);border:1px solid #90caf9}
@keyframes slideIn{from{opacity:0;transform:translateX(20px)}to{opacity:1;transform:translateX(0)}}

/* HERO */
.hero{min-height:520px;display:flex;align-items:center;padding:5rem 2rem;max-width:1200px;margin:0 auto;gap:4rem}
.hero-content{flex:1;max-width:520px}
.hero-tag{display:inline-block;background:var(--border);color:var(--muted);font-size:.75rem;font-weight:500;letter-spacing:.08em;text-transform:uppercase;padding:.3rem .9rem;border-radius:100px;margin-bottom:1.5rem}
.hero-title{font-family:var(--font-display);font-size:clamp(3rem,6vw,5rem);font-weight:300;line-height:1.1;letter-spacing:-.03em;margin-bottom:1.25rem}
.hero-title em{font-style:italic;color:var(--muted)}
.hero-sub{color:var(--muted);font-size:1.05rem;margin-bottom:2rem}
.hero-visual{flex:1;position:relative;height:360px;display:flex;align-items:center;justify-content:center}
.hero-shape{width:280px;height:280px;background:linear-gradient(135deg,#f0ede8,#e8e3da);border-radius:40% 60% 55% 45%/45% 50% 50% 55%;animation:morphBlob 8s ease-in-out infinite}
.hero-dots{position:absolute;inset:0;background-image:radial-gradient(var(--border) 1.5px,transparent 1.5px);background-size:24px 24px;opacity:.6;pointer-events:none;mask-image:radial-gradient(ellipse 60% 60% at 50% 50%,black,transparent)}
@keyframes morphBlob{0%,100%{border-radius:40% 60% 55% 45%/45% 50% 50% 55%}33%{border-radius:55% 45% 40% 60%/60% 40% 55% 45%}66%{border-radius:45% 55% 60% 40%/50% 55% 45% 50%}}

/* BUTTONS */
.btn{display:inline-flex;align-items:center;justify-content:center;padding:.7rem 1.75rem;border-radius:100px;font-size:.9rem;font-weight:500;cursor:pointer;border:none;transition:var(--t);white-space:nowrap}
.btn--primary{background:var(--cta);color:white}
.btn--primary:hover{background:var(--cta-hover);transform:translateY(-1px);box-shadow:0 4px 16px rgba(0,0,0,.15)}
.btn--ghost{background:transparent;color:var(--text);border:1px solid var(--border)}
.btn--ghost:hover{background:var(--bg);border-color:var(--text)}
.btn--disabled{background:var(--border);color:var(--muted);cursor:not-allowed}
.btn--full{width:100%}
.btn-add{padding:.35rem .9rem;border-radius:100px;background:var(--bg);border:1px solid var(--border);color:var(--text);font-size:.8rem;font-weight:500;cursor:pointer;transition:var(--t);white-space:nowrap}
.btn-add:hover{background:var(--cta);color:white;border-color:var(--cta)}
.btn-add--remove:hover{background:#ffebee;color:var(--error);border-color:#ef9a9a}

/* SECTIONS */
.container{max-width:1200px;margin:0 auto;padding:0 2rem}
.section{padding:5rem 0}
.section--alt{background:var(--surface)}
.section-header{display:flex;align-items:baseline;justify-content:space-between;margin-bottom:2.5rem}
.section-title{font-family:var(--font-display);font-size:2.2rem;font-weight:400;letter-spacing:-.02em;margin-bottom:2.5rem}
.section-header .section-title{margin-bottom:0}
.link-arrow{color:var(--muted);font-size:.875rem;transition:var(--t)}
.link-arrow:hover{color:var(--text)}

/* CATEGORY */
.category-grid{display:grid;grid-template-columns:repeat(5,1fr);gap:1rem}
.category-card{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-lg);padding:2rem 1.5rem;text-align:center;transition:var(--t);display:flex;flex-direction:column;align-items:center;gap:.75rem}
.category-card:hover{border-color:var(--accent);transform:translateY(-2px);box-shadow:var(--shadow)}
.category-icon{font-size:2.25rem}
.category-card span{font-weight:500;font-size:.95rem}

/* PRODUCTS */
.product-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:1.75rem}
.product-card{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-lg);overflow:hidden;transition:var(--t)}
.product-card:hover{transform:translateY(-3px);box-shadow:var(--shadow-lg)}
.product-img-wrap{display:block;position:relative;overflow:hidden}
.product-photo{width:100%;height:220px;object-fit:cover;display:block;transition:transform .45s ease}
.product-img-wrap:hover .product-photo{transform:scale(1.04)}
.product-overlay{position:absolute;inset:0;background:rgba(26,25,22,.45);display:flex;align-items:center;justify-content:center;opacity:0;transition:var(--t)}
.product-overlay span{color:white;font-size:.85rem;font-weight:500;letter-spacing:.05em}
.product-img-wrap:hover .product-overlay{opacity:1}
.product-info{padding:1.25rem}
.product-meta{display:flex;justify-content:space-between;align-items:center;margin-bottom:.4rem}
.product-cat{font-size:.72rem;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);font-weight:500}
.product-cat--lg{font-size:.8rem}
.product-rating{font-size:.8rem;color:var(--muted)}
.product-name{font-size:1rem;font-weight:500;margin-bottom:.4rem;line-height:1.35}
.product-name a:hover{text-decoration:underline;text-underline-offset:3px}
.product-desc{font-size:.82rem;color:var(--muted);line-height:1.5;margin-bottom:.75rem}
.product-footer{display:flex;align-items:center;justify-content:space-between}
.product-price{font-size:1.05rem;font-weight:600;letter-spacing:-.01em}

/* PROMO */
.promo-banner{padding:3.5rem 0;background:var(--text);color:white}
.promo-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:2rem;max-width:1200px;margin:0 auto;padding:0 2rem}
.promo-item{display:flex;align-items:center;gap:1rem}
.promo-icon{font-size:1.75rem;flex-shrink:0}
.promo-item div{display:flex;flex-direction:column}
.promo-item strong{font-size:.9rem}
.promo-item span{font-size:.8rem;opacity:.65}

/* SHOP LAYOUT */
.shop-layout{display:grid;grid-template-columns:220px 1fr;gap:3rem;padding:3rem 2rem}
.sidebar{position:sticky;top:80px;align-self:start}
.sidebar-block{margin-bottom:2rem}
.sidebar-block h4{font-size:.75rem;text-transform:uppercase;letter-spacing:.1em;color:var(--muted);margin-bottom:.75rem;font-weight:500}
.filter-list{list-style:none;display:flex;flex-direction:column;gap:.35rem}
.filter-list a{font-size:.875rem;color:var(--muted);padding:.3rem 0;display:block;transition:var(--t)}
.filter-list a:hover,.filter-list a.active{color:var(--text);font-weight:500}
.search-form{display:flex;gap:.5rem}
.search-form input{flex:1;padding:.5rem .75rem;border:1px solid var(--border);border-radius:var(--radius);background:var(--surface);outline:none}
.search-form input:focus{border-color:var(--accent)}
.search-form button{padding:.5rem .9rem;background:var(--cta);color:white;border:none;border-radius:var(--radius);cursor:pointer}
.product-grid--shop{grid-template-columns:repeat(3,1fr)}

/* PAGE HEADER */
.page-header{background:var(--surface);border-bottom:1px solid var(--border);padding:2.5rem 0}
.page-header .container h1{font-family:var(--font-display);font-size:2.5rem;font-weight:400}
.page-header .container p{color:var(--muted);font-size:.9rem;margin-top:.25rem}

/* DETAIL */
.breadcrumb{font-size:.8rem;color:var(--muted);padding:1.5rem 0}
.breadcrumb a:hover{color:var(--text)}
.breadcrumb span{color:var(--text)}
.detail-layout{display:grid;grid-template-columns:1fr 1fr;gap:4rem;padding-bottom:4rem}
.detail-img-wrap{position:relative}
.detail-real-img{width:100%;height:480px;object-fit:cover;border-radius:var(--radius-lg);border:1px solid var(--border);display:block}
.wishlist-btn{position:absolute;top:1rem;right:1rem;background:white;border:1px solid var(--border);padding:.45rem 1rem;border-radius:100px;font-size:.8rem;transition:var(--t);box-shadow:var(--shadow)}
.wishlist-btn:hover{border-color:#e57373;color:#e53935}
.detail-title{font-family:var(--font-display);font-size:2.4rem;font-weight:400;line-height:1.15;margin:.5rem 0 1rem}
.detail-rating{display:flex;align-items:center;gap:.75rem;color:var(--muted);font-size:.875rem;margin-bottom:1.25rem}
.stars{color:#f59e0b;font-size:1rem}
.detail-price{font-size:1.75rem;font-weight:600;margin-bottom:1.25rem}
.detail-desc{color:var(--muted);line-height:1.7;margin-bottom:1.5rem;font-size:.95rem}
.detail-stock{font-size:.875rem;font-weight:500;color:var(--success);margin-bottom:1.5rem}
.detail-stock--low{color:#e65100}
.qty-control{margin-bottom:1rem}
.qty-control label{font-size:.8rem;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);font-weight:500;display:block;margin-bottom:.5rem}
.qty-wrap{display:flex;align-items:center;border:1px solid var(--border);border-radius:var(--radius);width:fit-content;overflow:hidden}
.qty-btn{padding:.5rem .9rem;background:var(--bg);border:none;cursor:pointer;font-size:1.1rem;transition:var(--t)}
.qty-btn:hover{background:var(--border)}
.qty-wrap input[type=number]{width:52px;text-align:center;border:none;border-left:1px solid var(--border);border-right:1px solid var(--border);padding:.5rem;outline:none;-moz-appearance:textfield;background:white}
.qty-wrap input::-webkit-outer-spin-button,.qty-wrap input::-webkit-inner-spin-button{-webkit-appearance:none}
.detail-form{margin-bottom:1.5rem}
.detail-perks{display:flex;flex-direction:column;gap:.5rem;font-size:.82rem;color:var(--muted)}
.related-section{padding:3rem 0 4rem;border-top:1px solid var(--border)}
.related-section .section-title{margin-bottom:2rem}
.product-grid--related{grid-template-columns:repeat(3,1fr)}

/* CART */
.page-title{font-family:var(--font-display);font-size:2.5rem;font-weight:400;margin:2.5rem 0 2rem}
.cart-layout{display:grid;grid-template-columns:1fr 340px;gap:3rem;align-items:start;padding-bottom:4rem}
.cart-items{display:flex;flex-direction:column;gap:.75rem}
.cart-row{display:flex;align-items:center;gap:1.25rem;background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-lg);padding:1.25rem}
.cart-img-real{width:80px;height:80px;flex-shrink:0;object-fit:cover;border-radius:var(--radius);border:1px solid var(--border)}
.cart-details{flex:1;min-width:0}
.cart-details h3{font-size:.95rem;font-weight:500}
.cart-unit-price{font-size:.78rem;color:var(--muted);display:block;margin-top:.2rem}
.cart-qty{display:flex;align-items:center;gap:.75rem}
.qty-form{display:flex;align-items:center;gap:.35rem}
.qty-form .qty-btn{padding:.3rem .65rem;border:1px solid var(--border);border-radius:var(--radius);background:var(--bg);cursor:pointer}
.qty-form span{min-width:28px;text-align:center;font-weight:500}
.cart-price{font-weight:600;font-size:.95rem;min-width:80px;text-align:right}
.cart-remove{color:var(--muted);font-size:.75rem;padding:.35rem .5rem;border-radius:var(--radius);transition:var(--t)}
.cart-remove:hover{background:#ffebee;color:var(--error)}
.cart-summary{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-lg);padding:1.75rem;position:sticky;top:80px}
.cart-summary h3{font-size:1rem;font-weight:600;margin-bottom:1.25rem}
.summary-row{display:flex;justify-content:space-between;font-size:.9rem;color:var(--muted);padding:.45rem 0}
.summary-total{font-size:1rem;font-weight:600;color:var(--text);border-top:1px solid var(--border);margin-top:.5rem;padding-top:1rem}
.cart-summary .btn{margin-top:1.25rem}

/* CHECKOUT */
.checkout-layout{display:grid;grid-template-columns:1fr 340px;gap:3rem;align-items:start;padding-bottom:4rem}
.checkout-form h3{font-size:1rem;font-weight:600;margin-bottom:1.25rem}
.form-row{display:grid;grid-template-columns:1fr 1fr;gap:1rem}
.form-group{display:flex;flex-direction:column;gap:.4rem;margin-bottom:.9rem}
.form-group label{font-size:.78rem;text-transform:uppercase;letter-spacing:.07em;color:var(--muted);font-weight:500}
.form-group input{padding:.65rem .9rem;border:1px solid var(--border);border-radius:var(--radius);background:var(--surface);outline:none;transition:var(--t)}
.form-group input:focus{border-color:var(--accent)}
.checkout-item{display:flex;align-items:center;gap:.75rem;padding:.6rem 0;border-bottom:1px solid var(--border)}
.checkout-thumb{width:48px;height:48px;object-fit:cover;border-radius:var(--radius);flex-shrink:0;border:1px solid var(--border)}
.checkout-item-info{flex:1;min-width:0}
.checkout-item-name{font-size:.82rem;font-weight:500;display:block;line-height:1.3}
.checkout-item-qty{font-size:.75rem;color:var(--muted)}
.checkout-item-price{font-size:.85rem;font-weight:600;white-space:nowrap}
.payment-tabs{display:flex;gap:.5rem;margin-bottom:1.25rem;flex-wrap:wrap}
.pay-tab{padding:.45rem 1rem;border-radius:100px;border:1px solid var(--border);font-size:.82rem;cursor:pointer;transition:var(--t);color:var(--muted)}
.pay-tab--active{background:var(--cta);color:white;border-color:var(--cta)}

/* AUTH */
.auth-wrap{min-height:calc(100vh - 128px);display:flex;align-items:center;justify-content:center;padding:3rem 1.5rem}
.auth-card{width:100%;max-width:420px;background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-lg);padding:2.75rem}
.auth-card h1{font-family:var(--font-display);font-size:2rem;font-weight:400;margin-bottom:.35rem}
.auth-sub{color:var(--muted);font-size:.875rem;margin-bottom:2rem}
.auth-form{display:flex;flex-direction:column;gap:.25rem}
.auth-form .btn{margin-top:.75rem}
.auth-hint{background:var(--bg);border:1px solid var(--border);border-radius:var(--radius);padding:.9rem 1rem;font-size:.8rem;color:var(--muted);margin-top:1.25rem;line-height:1.6}
.auth-hint code{background:white;border:1px solid var(--border);padding:.1rem .4rem;border-radius:4px;font-family:monospace}
.auth-switch{text-align:center;font-size:.85rem;color:var(--muted);margin-top:1.5rem}
.auth-switch a{color:var(--text);font-weight:500;text-decoration:underline;text-underline-offset:3px}

/* ORDERS */
.orders-list{display:flex;flex-direction:column;gap:1rem;padding-bottom:4rem}
.order-card{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-lg);padding:1.5rem}
.order-header{display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:1rem}
.order-header h3{font-size:1rem;font-weight:600}
.order-date{font-size:.8rem;color:var(--muted)}
.order-status{font-size:.75rem;font-weight:600;padding:.3rem .8rem;border-radius:100px;text-transform:uppercase;letter-spacing:.06em}
.order-status--confirmed{background:#e8f5e9;color:var(--success)}
.order-items{display:flex;flex-wrap:wrap;gap:.5rem;margin-bottom:1rem}
.order-item-tag{background:var(--bg);border:1px solid var(--border);border-radius:100px;font-size:.78rem;padding:.25rem .75rem;color:var(--muted)}
.order-footer{display:flex;justify-content:space-between;font-size:.875rem;color:var(--muted);border-top:1px solid var(--border);padding-top:1rem}

/* SUCCESS */
.success-wrap{text-align:center;padding:5rem 1.5rem;max-width:480px;margin:0 auto}
.success-icon{width:72px;height:72px;background:#e8f5e9;color:var(--success);font-size:1.75rem;font-weight:700;border-radius:50%;display:flex;align-items:center;justify-content:center;margin:0 auto 1.5rem}
.success-wrap h1{font-family:var(--font-display);font-size:2.5rem;font-weight:400;margin-bottom:.75rem}
.success-sub{color:var(--muted);margin-bottom:2rem}
.success-card{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-lg);padding:1.5rem;text-align:left;margin-bottom:2rem}
.success-actions{display:flex;gap:1rem;justify-content:center}

/* EMPTY */
.empty-state{text-align:center;padding:6rem 2rem}
.empty-state>span{font-size:3.5rem;display:block;margin-bottom:1.25rem}
.empty-state h3{font-size:1.25rem;font-weight:600;margin-bottom:.5rem}
.empty-state p{color:var(--muted);margin-bottom:1.75rem}

/* FOOTER */
.footer{background:var(--text);color:rgba(255,255,255,.7);padding:3.5rem 0 2rem;margin-top:auto}
.footer-inner{max-width:1200px;margin:0 auto;padding:0 2rem}
.footer-brand .logo{color:white;display:block;margin-bottom:.5rem}
.footer-brand p{font-size:.875rem;margin-bottom:2rem}
.footer-links{display:flex;gap:1.5rem;flex-wrap:wrap;margin-bottom:2.5rem}
.footer-links a{font-size:.875rem;opacity:.7;transition:var(--t)}
.footer-links a:hover{opacity:1}
.footer-copy{font-size:.8rem;opacity:.4;border-top:1px solid rgba(255,255,255,.1);padding-top:1.5rem}

/* RESPONSIVE */
@media(max-width:1024px){.category-grid{grid-template-columns:repeat(3,1fr)}}
@media(max-width:900px){
  .product-grid,.product-grid--shop,.product-grid--related{grid-template-columns:repeat(2,1fr)}
  .category-grid{grid-template-columns:repeat(3,1fr)}
  .promo-grid{grid-template-columns:repeat(2,1fr)}
  .detail-layout{grid-template-columns:1fr;gap:2rem}
  .cart-layout,.checkout-layout{grid-template-columns:1fr}
  .shop-layout{grid-template-columns:1fr}
  .sidebar{position:static}
}
@media(max-width:600px){
  .nav-search{display:none}
  .hero{flex-direction:column;padding:3rem 1.5rem;min-height:auto}
  .hero-visual{display:none}
  .product-grid{grid-template-columns:1fr}
  .form-row{grid-template-columns:1fr}
  .cart-row{flex-wrap:wrap}
}

</style>
</head>
<body>
<nav class="nav">
  <div class="nav-inner">
    <a href="/" class="logo">ShopWave</a>
    <div class="nav-search">
      <input type="text" id="searchInput" placeholder="Search products…" autocomplete="off">
      <div class="search-dropdown" id="searchDropdown"></div>
    </div>
    <div class="nav-links">
      <a href="/products">Shop</a>
      {% if logged_in %}
        <a href="/wishlist">Wishlist</a>
        <a href="/orders">Orders</a>
        <a href="/logout">Logout</a>
      {% else %}
        <a href="/login">Login</a>
      {% endif %}
      <a href="/cart" class="cart-btn">Cart{% if cart_count > 0 %}<span class="cart-badge">{{ cart_count }}</span>{% endif %}</a>
    </div>
  </div>
</nav>
{% with messages = get_flashed_messages(with_categories=true) %}
  {% if messages %}
  <div class="flash-wrap">
    {% for cat, msg in messages %}
    <div class="flash flash--{{ cat }}">{{ msg }}</div>
    {% endfor %}
  </div>
  {% endif %}
{% endwith %}
{% block content %}{% endblock %}
<footer class="footer">
  <div class="footer-inner">
    <div class="footer-brand"><span class="logo">ShopWave</span><p>Curated goods for the considered life.</p></div>
    <div class="footer-links">
      <a href="/products">Shop All</a><a href="/cart">Cart</a>
      {% if logged_in %}<a href="/orders">Orders</a><a href="/wishlist">Wishlist</a>
      {% else %}<a href="/login">Login</a><a href="/register">Register</a>{% endif %}
    </div>
    <p class="footer-copy">© 2024 ShopWave — College Project</p>
  </div>
</footer>
<script>
// Live search
var searchInput = document.getElementById('searchInput');
var searchDropdown = document.getElementById('searchDropdown');
if (searchInput) {
  var debounce;
  searchInput.addEventListener('input', function () {
    clearTimeout(debounce);
    var q = searchInput.value.trim();
    if (q.length < 2) { searchDropdown.classList.remove('open'); searchDropdown.innerHTML = ''; return; }
    debounce = setTimeout(function () {
      fetch('/api/search?q=' + encodeURIComponent(q))
        .then(function(r){ return r.json(); })
        .then(function(data){
          if (!data.length) { searchDropdown.classList.remove('open'); return; }
          searchDropdown.innerHTML = data.map(function(p){
            return '<div class="search-result-item" onclick="location.href=\'/product/' + p.id + '\'">' +
              '<span>' + p.name + '</span>' +
              '<span style="color:var(--muted);font-size:.8rem">&#8377;' + p.price.toLocaleString('en-IN') + '</span>' +
              '</div>';
          }).join('');
          searchDropdown.classList.add('open');
        }).catch(function(){});
    }, 280);
  });
  document.addEventListener('click', function(e){ if (!searchInput.contains(e.target)) searchDropdown.classList.remove('open'); });
  searchInput.addEventListener('keydown', function(e){ if (e.key === 'Enter' && searchInput.value.trim()) window.location.href = '/products?q=' + encodeURIComponent(searchInput.value.trim()); });
}

// Auto-dismiss flash
document.querySelectorAll('.flash').forEach(function(el){
  setTimeout(function(){
    el.style.transition = 'opacity .4s ease, transform .4s ease';
    el.style.opacity = '0';
    el.style.transform = 'translateX(20px)';
    setTimeout(function(){ el.remove(); }, 400);
  }, 3500);
});

// Scroll animations
var observer = new IntersectionObserver(function(entries){
  entries.forEach(function(e){ if(e.isIntersecting){ e.target.style.opacity='1'; e.target.style.transform='translateY(0)'; }});
}, { threshold: 0.08 });
document.querySelectorAll('.product-card').forEach(function(card, i){
  card.style.opacity = '0';
  card.style.transform = 'translateY(24px)';
  card.style.transition = 'opacity .4s ease ' + (i * 0.06) + 's, transform .4s ease ' + (i * 0.06) + 's';
  observer.observe(card);
});

</script>
</body></html>"""

# ── Page templates ────────────────────────────────────────────────────────────
INDEX_T = BASE.replace("{% block content %}{% endblock %}", """{% block content %}
<section class="hero">
  <div class="hero-content">
    <span class="hero-tag">New Collection 2024</span>
    <h1 class="hero-title">Objects worth<br><em>living with.</em></h1>
    <p class="hero-sub">{{ total_products }} carefully selected products for everyday life.</p>
    <a href="/products" class="btn btn--primary">Explore Collection</a>
  </div>
  <div class="hero-visual"><div class="hero-shape"></div><div class="hero-dots"></div></div>
</section>
<section class="section">
  <div class="container">
    <h2 class="section-title">Shop by Category</h2>
    <div class="category-grid">
      {% set icons = {'Tech':'💻','Home':'🏠','Kitchen':'☕','Accessories':'🎒','Sports':'🏃'} %}
      {% for cat in categories %}
      <a href="/products?category={{ cat }}" class="category-card">
        <div class="category-icon">{{ icons.get(cat,'📦') }}</div><span>{{ cat }}</span>
      </a>{% endfor %}
    </div>
  </div>
</section>
<section class="section section--alt">
  <div class="container">
    <div class="section-header">
      <h2 class="section-title">Featured Products</h2>
      <a href="/products" class="link-arrow">View all →</a>
    </div>
    <div class="product-grid">
      {% for p in featured %}
      <div class="product-card">
        <a href="/product/{{ p.id }}" class="product-img-wrap">
          <img src="{{ p.photo }}" alt="{{ p.name }}" class="product-photo" loading="lazy">
          <div class="product-overlay"><span>Quick View</span></div>
        </a>
        <div class="product-info">
          <div class="product-meta"><span class="product-cat">{{ p.category }}</span><span class="product-rating">★ {{ p.rating }}</span></div>
          <h3 class="product-name"><a href="/product/{{ p.id }}">{{ p.name }}</a></h3>
          <div class="product-footer">
            <span class="product-price">₹{{ p.price | inr }}</span>
            <form action="/cart/add/{{ p.id }}" method="POST" style="display:inline">
              <input type="hidden" name="qty" value="1"><button class="btn-add" type="submit">+ Add</button>
            </form>
          </div>
        </div>
      </div>{% endfor %}
    </div>
  </div>
</section>
<section class="promo-banner">
  <div class="container"><div class="promo-grid">
    <div class="promo-item"><span class="promo-icon">🚚</span><div><strong>Free Shipping</strong><span>On orders over ₹999</span></div></div>
    <div class="promo-item"><span class="promo-icon">↩️</span><div><strong>30-Day Returns</strong><span>Hassle-free policy</span></div></div>
    <div class="promo-item"><span class="promo-icon">🔒</span><div><strong>Secure Checkout</strong><span>UPI, Cards & more</span></div></div>
    <div class="promo-item"><span class="promo-icon">⭐</span><div><strong>Quality Guarantee</strong><span>Handpicked products</span></div></div>
  </div></div>
</section>
{% endblock %}""")

PRODUCTS_T = BASE.replace("{% block content %}{% endblock %}", """{% block content %}
<div class="page-header"><div class="container">
  <h1>{{ active_category or 'All Products' }}</h1>
  <p>{{ products|length }} item{% if products|length != 1 %}s{% endif %}{% if search %} for "{{ search }}"{% endif %}</p>
</div></div>
<div class="shop-layout container">
  <aside class="sidebar">
    <div class="sidebar-block"><h4>Categories</h4><ul class="filter-list">
      <li><a href="/products" class="{% if not active_category %}active{% endif %}">All Products</a></li>
      {% for cat in categories %}
      <li><a href="/products?category={{ cat }}" class="{% if active_category == cat %}active{% endif %}">{{ cat }}</a></li>
      {% endfor %}
    </ul></div>
    <div class="sidebar-block"><h4>Sort By</h4><ul class="filter-list">
      <li><a href="/products?category={{ active_category }}&q={{ search }}&sort=default"     class="{% if sort=='default' %}active{% endif %}">Default</a></li>
      <li><a href="/products?category={{ active_category }}&q={{ search }}&sort=price_asc"   class="{% if sort=='price_asc' %}active{% endif %}">Price: Low to High</a></li>
      <li><a href="/products?category={{ active_category }}&q={{ search }}&sort=price_desc"  class="{% if sort=='price_desc' %}active{% endif %}">Price: High to Low</a></li>
      <li><a href="/products?category={{ active_category }}&q={{ search }}&sort=rating"      class="{% if sort=='rating' %}active{% endif %}">Top Rated</a></li>
    </ul></div>
    <div class="sidebar-block"><h4>Search</h4>
      <form action="/products" method="GET">
        <input type="hidden" name="category" value="{{ active_category }}">
        <div class="search-form">
          <input type="text" name="q" value="{{ search }}" placeholder="Search…">
          <button type="submit">→</button>
        </div>
      </form>
    </div>
  </aside>
  <main>
    {% if products %}
    <div class="product-grid product-grid--shop">
      {% for p in products %}
      <div class="product-card">
        <a href="/product/{{ p.id }}" class="product-img-wrap">
          <img src="{{ p.photo }}" alt="{{ p.name }}" class="product-photo" loading="lazy">
          <div class="product-overlay"><span>Quick View</span></div>
        </a>
        <div class="product-info">
          <div class="product-meta"><span class="product-cat">{{ p.category }}</span><span class="product-rating">★ {{ p.rating }}</span></div>
          <h3 class="product-name"><a href="/product/{{ p.id }}">{{ p.name }}</a></h3>
          <p class="product-desc">{{ p.description[:72] }}…</p>
          <div class="product-footer">
            <span class="product-price">₹{{ p.price | inr }}</span>
            <form action="/cart/add/{{ p.id }}" method="POST" style="display:inline">
              <input type="hidden" name="qty" value="1"><button class="btn-add" type="submit">+ Add</button>
            </form>
          </div>
        </div>
      </div>{% endfor %}
    </div>
    {% else %}
    <div class="empty-state"><span>🔍</span><h3>No products found</h3><p>Try a different search or category.</p><a href="/products" class="btn btn--primary">Clear filters</a></div>
    {% endif %}
  </main>
</div>
{% endblock %}""")

DETAIL_T = BASE.replace("{% block content %}{% endblock %}", """{% block content %}
<div class="container">
  <nav class="breadcrumb">
    <a href="/">Home</a> / <a href="/products">Shop</a> /
    <a href="/products?category={{ product.category }}">{{ product.category }}</a> / <span>{{ product.name }}</span>
  </nav>
  <div class="detail-layout">
    <div class="detail-img-wrap">
      <img src="{{ product.photo }}" alt="{{ product.name }}" class="detail-real-img">
      <a href="/wishlist/toggle/{{ product.id }}" class="wishlist-btn">♡ Save</a>
    </div>
    <div class="detail-info">
      <span class="product-cat product-cat--lg">{{ product.category }}</span>
      <h1 class="detail-title">{{ product.name }}</h1>
      <div class="detail-rating">
        <span class="stars">{% for i in range(5) %}{% if loop.index <= product.rating|int %}★{% else %}☆{% endif %}{% endfor %}</span>
        <span>{{ product.rating }} ({{ product.reviews }} reviews)</span>
      </div>
      <p class="detail-price">₹{{ product.price | inr }}</p>
      <p class="detail-desc">{{ product.description }}</p>
      <div class="detail-stock {% if product.stock <= 5 %}detail-stock--low{% endif %}">
        {% if product.stock > 5 %}✓ In stock — {{ product.stock }} available
        {% elif product.stock > 0 %}⚠ Only {{ product.stock }} left!
        {% else %}✗ Out of stock{% endif %}
      </div>
      {% if product.stock > 0 %}
      <form action="/cart/add/{{ product.id }}" method="POST" class="detail-form">
        <div class="qty-control"><label>Quantity</label>
          <div class="qty-wrap">
            <button type="button" class="qty-btn" onclick="changeQty(-1)">−</button>
            <input type="number" name="qty" id="qtyInput" value="1" min="1" max="{{ product.stock }}">
            <button type="button" class="qty-btn" onclick="changeQty(1)">+</button>
          </div>
        </div>
        <button class="btn btn--primary btn--full" type="submit">Add to Cart</button>
      </form>
      {% else %}
      <button class="btn btn--disabled btn--full" disabled>Out of Stock</button>
      {% endif %}
      <div class="detail-perks">
        <span>🚚 Free shipping on orders over ₹999</span>
        <span>↩️ 30-day easy returns</span>
        <span>🔒 Secure UPI and card checkout</span>
      </div>
    </div>
  </div>
  {% if related %}
  <div class="related-section">
    <h2 class="section-title">You might also like</h2>
    <div class="product-grid product-grid--related">
      {% for p in related %}
      <div class="product-card">
        <a href="/product/{{ p.id }}" class="product-img-wrap">
          <img src="{{ p.photo }}" alt="{{ p.name }}" class="product-photo" loading="lazy">
          <div class="product-overlay"><span>View</span></div>
        </a>
        <div class="product-info">
          <h3 class="product-name"><a href="/product/{{ p.id }}">{{ p.name }}</a></h3>
          <div class="product-footer">
            <span class="product-price">₹{{ p.price | inr }}</span>
            <form action="/cart/add/{{ p.id }}" method="POST" style="display:inline">
              <input type="hidden" name="qty" value="1"><button class="btn-add" type="submit">+ Add</button>
            </form>
          </div>
        </div>
      </div>{% endfor %}
    </div>
  </div>{% endif %}
</div>
<script>function changeQty(d){var i=document.getElementById('qtyInput');var v=parseInt(i.value)+d;if(v<1)v=1;if(v>parseInt(i.max))v=parseInt(i.max);i.value=v;}</script>
{% endblock %}""")

CART_T = BASE.replace("{% block content %}{% endblock %}", """{% block content %}
<div class="container">
  <h1 class="page-title">Shopping Cart</h1>
  {% if items %}
  <div class="cart-layout">
    <div class="cart-items">
      {% for item in items %}
      <div class="cart-row">
        <img src="{{ item.photo }}" alt="{{ item.name }}" class="cart-img-real">
        <div class="cart-details">
          <h3><a href="/product/{{ item.id }}">{{ item.name }}</a></h3>
          <span class="product-cat">{{ item.category }}</span>
          <span class="cart-unit-price">₹{{ item.price | inr }} each</span>
        </div>
        <div class="cart-qty">
          <form action="/cart/update" method="POST" class="qty-form">
            <input type="hidden" name="pid" value="{{ item.id }}">
            <button type="submit" name="qty" value="{{ item.qty - 1 }}" class="qty-btn">−</button>
            <span>{{ item.qty }}</span>
            <button type="submit" name="qty" value="{{ item.qty + 1 }}" class="qty-btn">+</button>
          </form>
        </div>
        <div class="cart-price">₹{{ item.subtotal | inr }}</div>
        <a href="/cart/remove/{{ item.id }}" class="cart-remove">✕</a>
      </div>{% endfor %}
    </div>
    <div class="cart-summary">
      <h3>Order Summary</h3>
      <div class="summary-row"><span>Subtotal</span><span>₹{{ total | inr }}</span></div>
      <div class="summary-row"><span>Shipping</span><span>{% if total >= 999 %}Free{% else %}₹99{% endif %}</span></div>
      <div class="summary-row summary-total"><span>Total</span><span>₹{{ (total if total >= 999 else total + 99) | inr }}</span></div>
      <a href="/checkout" class="btn btn--primary btn--full">Proceed to Checkout</a>
      <a href="/products" class="btn btn--ghost btn--full" style="margin-top:.75rem">Continue Shopping</a>
    </div>
  </div>
  {% else %}
  <div class="empty-state"><span>🛒</span><h3>Your cart is empty</h3><p>Add some products to get started.</p><a href="/products" class="btn btn--primary">Start Shopping</a></div>
  {% endif %}
</div>{% endblock %}""")

CHECKOUT_T = BASE.replace("{% block content %}{% endblock %}", """{% block content %}
<div class="container">
  <h1 class="page-title">Checkout</h1>
  <div class="checkout-layout">
    <div class="checkout-form">
      <h3>Delivery Details</h3>
      <form method="POST" action="/checkout">
        <div class="form-row">
          <div class="form-group"><label>Full Name</label><input type="text" name="name" required placeholder="Rahul Sharma"></div>
          <div class="form-group"><label>Email</label><input type="email" name="email" required placeholder="rahul@example.com"></div>
        </div>
        <div class="form-group"><label>Address</label><input type="text" name="address" required placeholder="Flat 4B, Residency Road, Bhopal MP 462001"></div>
        <div class="form-row">
          <div class="form-group"><label>Phone</label><input type="tel" name="phone" placeholder="+91 98765 43210"></div>
          <div class="form-group"><label>PIN Code</label><input type="text" name="zip" placeholder="462001"></div>
        </div>
        <h3 style="margin-top:2rem">Payment (Demo)</h3>
        <div class="payment-tabs">
          <span class="pay-tab pay-tab--active">💳 Card</span>
          <span class="pay-tab">📱 UPI</span>
          <span class="pay-tab">🏦 Net Banking</span>
        </div>
        <div class="form-group"><label>Card Number</label><input type="text" placeholder="4111 1111 1111 1111" maxlength="19"></div>
        <div class="form-row">
          <div class="form-group"><label>Expiry</label><input type="text" placeholder="MM/YY" maxlength="5"></div>
          <div class="form-group"><label>CVV</label><input type="text" placeholder="123" maxlength="3"></div>
        </div>
        <button type="submit" class="btn btn--primary btn--full" style="margin-top:1.5rem">
          Place Order — ₹{{ (total if total >= 999 else total + 99) | inr }}
        </button>
      </form>
    </div>
    <div class="cart-summary">
      <h3>Your Order ({{ items|length }} items)</h3>
      {% for item in items %}
      <div class="checkout-item">
        <img src="{{ item.photo }}" alt="{{ item.name }}" class="checkout-thumb">
        <div class="checkout-item-info">
          <span class="checkout-item-name">{{ item.name }}</span>
          <span class="checkout-item-qty">Qty: {{ item.qty }}</span>
        </div>
        <span class="checkout-item-price">₹{{ item.subtotal | inr }}</span>
      </div>{% endfor %}
      <div class="summary-row" style="border-top:1px solid var(--border);padding-top:.75rem;margin-top:.75rem">
        <span>Shipping</span><span>{% if total >= 999 %}Free{% else %}₹99{% endif %}</span>
      </div>
      <div class="summary-row summary-total">
        <span>Total</span><span>₹{{ (total if total >= 999 else total + 99) | inr }}</span>
      </div>
    </div>
  </div>
</div>{% endblock %}""")

LOGIN_T = BASE.replace("{% block content %}{% endblock %}", """{% block content %}
<div class="auth-wrap">
  <div class="auth-card">
    <h1>Welcome back</h1>
    <p class="auth-sub">Sign in to your ShopWave account</p>
    <form method="POST" action="/login" class="auth-form">
      <div class="form-group"><label>Username</label><input type="text" name="username" required placeholder="demo" autofocus></div>
      <div class="form-group"><label>Password</label><input type="password" name="password" required placeholder="demo123"></div>
      <button type="submit" class="btn btn--primary btn--full">Sign In</button>
    </form>
    <div class="auth-hint"><strong>Demo accounts:</strong><br>username: <code>demo</code> / password: <code>demo123</code><br>username: <code>admin</code> / password: <code>admin123</code></div>
    <p class="auth-switch">No account? <a href="/register">Register here</a></p>
  </div>
</div>{% endblock %}""")

REGISTER_T = BASE.replace("{% block content %}{% endblock %}", """{% block content %}
<div class="auth-wrap">
  <div class="auth-card">
    <h1>Create account</h1>
    <p class="auth-sub">Join ShopWave today</p>
    <form method="POST" action="/register" class="auth-form">
      <div class="form-group"><label>Full Name</label><input type="text" name="name" required placeholder="Rahul Sharma"></div>
      <div class="form-group"><label>Email</label><input type="email" name="email" required placeholder="rahul@example.com"></div>
      <div class="form-group"><label>Username</label><input type="text" name="username" required placeholder="rahul99"></div>
      <div class="form-group"><label>Password (min. 6 chars)</label><input type="password" name="password" required placeholder="••••••••" minlength="6"></div>
      <button type="submit" class="btn btn--primary btn--full">Create Account</button>
    </form>
    <p class="auth-switch">Already have an account? <a href="/login">Sign in</a></p>
  </div>
</div>{% endblock %}""")

ORDERS_T = BASE.replace("{% block content %}{% endblock %}", """{% block content %}
<div class="container">
  <h1 class="page-title">My Orders</h1>
  {% if orders %}
  <div class="orders-list">
    {% for order in orders|reverse %}
    <div class="order-card">
      <div class="order-header">
        <div><h3>Order #{{ order.id }}</h3><span class="order-date">{{ order.date }}</span></div>
        <span class="order-status order-status--confirmed">{{ order.status }}</span>
      </div>
      <div class="order-items">
        {% for item in order.items %}<span class="order-item-tag">{{ item.name }} x{{ item.qty }}</span>{% endfor %}
      </div>
      <div class="order-footer">
        <span>{{ order.items|length }} item{% if order.items|length != 1 %}s{% endif %}</span>
        <span class="order-total">Total: <strong>₹{{ order.total | inr }}</strong></span>
      </div>
    </div>{% endfor %}
  </div>
  {% else %}
  <div class="empty-state"><span>📦</span><h3>No orders yet</h3><p>Start shopping to see your orders here.</p><a href="/products" class="btn btn--primary">Shop Now</a></div>
  {% endif %}
</div>{% endblock %}""")

SUCCESS_T = BASE.replace("{% block content %}{% endblock %}", """{% block content %}
<div class="container">
  <div class="success-wrap">
    <div class="success-icon">✓</div>
    <h1>Order Confirmed!</h1>
    {% if order %}
    <p class="success-sub">Thank you! Here is your summary:</p>
    <div class="success-card">
      <div class="summary-row"><span>Order ID</span><strong>#{{ order.id }}</strong></div>
      <div class="summary-row"><span>Status</span><span class="order-status order-status--confirmed">{{ order.status }}</span></div>
      <div class="summary-row"><span>Items</span><span>{{ order.items|length }}</span></div>
      <div class="summary-row summary-total"><span>Total</span><span>₹{{ order.total | inr }}</span></div>
    </div>{% endif %}
    <div class="success-actions">
      <a href="/orders" class="btn btn--primary">View Orders</a>
      <a href="/products" class="btn btn--ghost">Continue Shopping</a>
    </div>
  </div>
</div>{% endblock %}""")

WISHLIST_T = BASE.replace("{% block content %}{% endblock %}", """{% block content %}
<div class="container">
  <h1 class="page-title">Your Wishlist</h1>
  {% if items %}
  <div class="product-grid">
    {% for p in items %}
    <div class="product-card">
      <a href="/product/{{ p.id }}" class="product-img-wrap">
        <img src="{{ p.photo }}" alt="{{ p.name }}" class="product-photo" loading="lazy">
        <div class="product-overlay"><span>Quick View</span></div>
      </a>
      <div class="product-info">
        <div class="product-meta"><span class="product-cat">{{ p.category }}</span><span class="product-rating">★ {{ p.rating }}</span></div>
        <h3 class="product-name"><a href="/product/{{ p.id }}">{{ p.name }}</a></h3>
        <div class="product-footer">
          <span class="product-price">₹{{ p.price | inr }}</span>
          <div style="display:flex;gap:.5rem">
            <form action="/cart/add/{{ p.id }}" method="POST" style="display:inline">
              <input type="hidden" name="qty" value="1"><button class="btn-add" type="submit">+ Add</button>
            </form>
            <a href="/wishlist/toggle/{{ p.id }}" class="btn-add btn-add--remove">✕</a>
          </div>
        </div>
      </div>
    </div>{% endfor %}
  </div>
  {% else %}
  <div class="empty-state"><span>♡</span><h3>Your wishlist is empty</h3><p>Save items you love for later.</p><a href="/products" class="btn btn--primary">Browse Products</a></div>
  {% endif %}
</div>{% endblock %}""")

# ── Routes ────────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template_string(INDEX_T,
        featured=PRODUCTS[:6],
        categories=sorted({p['category'] for p in PRODUCTS}),
        total_products=len(PRODUCTS))

@app.route('/products')
def products():
    category = request.args.get('category', '')
    search   = request.args.get('q', '').lower()
    sort     = request.args.get('sort', 'default')
    filtered = PRODUCTS[:]
    if category:
        filtered = [p for p in filtered if p['category'] == category]
    if search:
        filtered = [p for p in filtered if search in p['name'].lower() or search in p['description'].lower()]
    if sort == 'price_asc':   filtered.sort(key=lambda x: x['price'])
    elif sort == 'price_desc': filtered.sort(key=lambda x: x['price'], reverse=True)
    elif sort == 'rating':     filtered.sort(key=lambda x: x['rating'], reverse=True)
    return render_template_string(PRODUCTS_T,
        products=filtered,
        categories=sorted({p['category'] for p in PRODUCTS}),
        active_category=category, search=search, sort=sort)

@app.route('/product/<int:pid>')
def product_detail(pid):
    product = next((p for p in PRODUCTS if p['id'] == pid), None)
    if not product:
        flash('Product not found.', 'error')
        return redirect('/products')
    related = [p for p in PRODUCTS if p['category'] == product['category'] and p['id'] != pid][:3]
    return render_template_string(DETAIL_T, product=product, related=related)

@app.route('/cart')
def cart():
    items = []
    for pid, qty in get_cart().items():
        p = next((x for x in PRODUCTS if x['id'] == int(pid)), None)
        if p:
            items.append({**p, 'qty': qty, 'subtotal': p['price'] * qty})
    return render_template_string(CART_T, items=items, total=cart_total())

@app.route('/cart/add/<int:pid>', methods=['POST'])
def add_to_cart(pid):
    qty  = int(request.form.get('qty', 1))
    cart = get_cart()
    cart[str(pid)] = cart.get(str(pid), 0) + qty
    session['cart'] = cart
    flash('Added to cart!', 'success')
    return redirect(request.referrer or '/products')

@app.route('/cart/update', methods=['POST'])
def update_cart():
    pid = request.form.get('pid')
    qty = int(request.form.get('qty', 1))
    cart = get_cart()
    if qty <= 0: cart.pop(str(pid), None)
    else: cart[str(pid)] = qty
    session['cart'] = cart
    return redirect('/cart')

@app.route('/cart/remove/<pid>')
def remove_from_cart(pid):
    cart = get_cart()
    cart.pop(str(pid), None)
    session['cart'] = cart
    flash('Item removed.', 'info')
    return redirect('/cart')

@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart_data = get_cart()
    if not cart_data:
        flash('Your cart is empty.', 'info')
        return redirect('/products')
    items = []
    for pid, qty in cart_data.items():
        p = next((x for x in PRODUCTS if x['id'] == int(pid)), None)
        if p:
            items.append({**p, 'qty': qty, 'subtotal': p['price'] * qty})
    if request.method == 'POST':
        order = {
            'id': len(ORDERS) + 1001,
            'user': session['user'],
            'items': items,
            'total': cart_total(),
            'status': 'Confirmed',
            'date': '2024-12-15',
        }
        ORDERS.append(order)
        session['cart'] = {}
        flash('Order placed successfully!', 'success')
        return redirect('/order/success/' + str(order['id']))
    return render_template_string(CHECKOUT_T, items=items, total=cart_total())

@app.route('/order/success/<int:oid>')
@login_required
def order_success(oid):
    order = next((o for o in ORDERS if o['id'] == oid), None)
    return render_template_string(SUCCESS_T, order=order)

@app.route('/orders')
@login_required
def orders():
    user_orders = [o for o in ORDERS if o['user'] == session['user']]
    return render_template_string(ORDERS_T, orders=user_orders)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user' in session:
        return redirect('/')
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = USERS.get(username)
        if user and user['password'] == password:
            session['user']      = username
            session['user_name'] = user['name']
            flash('Welcome back, ' + user['name'] + '!', 'success')
            return redirect(request.args.get('next') or '/')
        flash('Invalid username or password.', 'error')
    return render_template_string(LOGIN_T)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        name     = request.form.get('name', '').strip()
        email    = request.form.get('email', '').strip()
        if username in USERS:
            flash('Username already taken.', 'error')
        elif len(password) < 6:
            flash('Password must be at least 6 characters.', 'error')
        else:
            USERS[username] = {'password': password, 'name': name, 'email': email}
            session['user']      = username
            session['user_name'] = name
            flash('Welcome, ' + name + '!', 'success')
            return redirect('/')
    return render_template_string(REGISTER_T)

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect('/')

@app.route('/wishlist')
@login_required
def wishlist():
    wish  = session.get('wishlist', [])
    items = [p for p in PRODUCTS if p['id'] in wish]
    return render_template_string(WISHLIST_T, items=items)

@app.route('/wishlist/toggle/<int:pid>')
@login_required
def toggle_wishlist(pid):
    wish = session.get('wishlist', [])
    if pid in wish:
        wish.remove(pid)
        flash('Removed from wishlist.', 'info')
    else:
        wish.append(pid)
        flash('Added to wishlist!', 'success')
    session['wishlist'] = wish
    return redirect(request.referrer or '/products')

@app.route('/api/search')
def api_search():
    q       = request.args.get('q', '').lower()
    results = [p for p in PRODUCTS if q in p['name'].lower()][:5]
    return jsonify([{'id': p['id'], 'name': p['name'], 'price': p['price']} for p in results])

# ── Run ───────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
