#!/usr/bin/env python3
"""Bosstore static site generator (v2).
Source of truth: bosstore-crawl/data/products.json (scraped from bosstore.bg). Nothing is invented:
names, brands, codes, descriptions, spec rows and images all come from that file.
Outputs: catalog pages, produkti/*.html, assets/{base.css,catalog.css,site.js}, WebP images, sitemap.xml, robots.txt."""
import json, os, re, shutil, glob, hashlib, datetime, html as H
from collections import OrderedDict
from bs4 import BeautifulSoup
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"   # project root (this file lives in _tools/)
CRAWL = ROOT + "_tools/"                                                  # data/products.json (+ optional images/ originals)
SITE = "https://bosstore.bg"
TODAY = datetime.date.today().isoformat()

# ───────────────────────────── CSS ─────────────────────────────
BASE_CSS = r"""
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
@keyframes pagein{from{opacity:0}to{opacity:1}}
body{animation:pagein .3s ease}
html .reveal{opacity:0;transform:translateY(18px);transition:opacity .6s ease,transform .6s ease}
html .reveal.in{opacity:1;transform:none}
#header{transition:box-shadow .25s ease}
#header.scrolled{box-shadow:0 4px 18px rgba(0,0,0,.13)}
.btn,.nav-call,button{-webkit-tap-highlight-color:transparent}
.btn:active,.nav-call:active{transform:translateY(1px)}
.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition:none!important;animation:none!important}}
body{font-family:'Inter',Arial,sans-serif;color:#1c1c1c;background:#fff;line-height:1.65;-webkit-font-smoothing:antialiased;overflow-x:hidden}
a{text-decoration:none;color:inherit}
ul{list-style:none}
img{max-width:100%;display:block;height:auto}
[id]{scroll-margin-top:96px}
:root{--red:#C8181E;--red-dark:#a01217;--dark:#111;--dark-2:#1e1e1e;--dark-3:#2c2c2c;--grey-dark:#4a4a4a;--grey-mid:#6f6f6f;--grey-light:#f5f5f5;--border:#e2e2e2;--white:#fff;--ease:.2s ease;--radius:5px;--radius-lg:10px;--shadow:0 2px 12px rgba(0,0,0,.08);--shadow-md:0 4px 24px rgba(0,0,0,.11);--shadow-lg:0 8px 40px rgba(0,0,0,.14)}
:focus-visible{outline:2px solid var(--red);outline-offset:2px}
.skip-link{position:absolute;left:12px;top:-60px;z-index:1000;background:var(--red);color:#fff;padding:10px 16px;border-radius:var(--radius);font-weight:700;font-size:.9rem}
.skip-link:focus{top:12px}

/* top bar */
.topbar{background:var(--dark-3);color:rgba(255,255,255,.7);font-size:.78rem;font-weight:500}
.topbar-inner{max-width:1280px;margin:0 auto;padding:8px 28px;display:flex;justify-content:center;align-items:center;flex-wrap:wrap;gap:8px 24px}
.topbar-group{display:flex;align-items:center;gap:20px;flex-wrap:wrap}
.topbar-item{display:flex;align-items:center;gap:6px}
.topbar-item svg{opacity:.55;flex-shrink:0}
.topbar-phone{color:#fff!important;font-weight:700;font-size:.82rem}
.topbar a{transition:color var(--ease)}.topbar a:hover{color:#ff6b70}

/* header + nav */
#header{position:sticky;top:0;z-index:500;background:#fff;border-bottom:2px solid var(--red);box-shadow:0 1px 8px rgba(0,0,0,.07)}
.header-inner{max-width:1280px;margin:0 auto;padding:0 28px;display:flex;align-items:center;justify-content:space-between;height:68px;gap:16px}
.logo{display:flex;align-items:center;flex-shrink:0}.logo img{height:54px;width:auto;display:block}@media(max-width:480px){.logo img{height:40px}}
.logo-name{font-size:1.6rem;font-weight:800;letter-spacing:-.035em;color:var(--dark)}
.logo-name span{color:var(--red)}
.logo-tagline{font-size:.5rem;font-weight:600;letter-spacing:.2em;text-transform:uppercase;color:var(--grey-mid);margin-top:3px}
.menu-toggle{display:none;width:44px;height:44px;border:1px solid var(--border);border-radius:var(--radius);background:#fff;color:var(--dark);cursor:pointer;align-items:center;justify-content:center;margin-left:auto}
.main-nav{display:flex;align-items:center;gap:0}
.lang-switch{display:inline-flex;align-items:center;gap:6px;height:38px;padding:0 12px;border:1px solid var(--border);border-radius:var(--radius);background:#fff;color:var(--dark-3);font-size:.8rem;font-weight:700;letter-spacing:.04em;flex-shrink:0;transition:border-color var(--ease),color var(--ease),background var(--ease)}
.lang-switch:hover{border-color:var(--red);color:var(--red);background:#fdf1f1}
.lang-switch svg{opacity:.75}
@media(min-width:1201px){.lang-switch{order:3;margin-left:14px}}
.nav-search{position:relative}
@media(min-width:1201px){.main-nav{flex:1;justify-content:center;position:relative;padding-right:186px}.nav-call{position:absolute;right:0;margin-left:0}.nav-search{position:absolute;right:131px;z-index:2;top:50%;transform:translateY(-50%)}}
@media(min-width:1201px) and (max-width:1279px){.nav-link{padding:8px 10px}}
.nav-search label{position:relative;display:block}
.nav-search svg{position:absolute;left:11px;top:50%;transform:translateY(-50%);color:var(--grey-mid);pointer-events:none}
.nav-search input{width:40px;height:38px;padding:0 12px 0 33px;cursor:pointer;border:1px solid var(--border);border-radius:var(--radius);background:var(--grey-light);font:500 .84rem 'Inter',Arial,sans-serif;color:var(--dark);transition:border-color var(--ease),background var(--ease),width var(--ease)}
.nav-search input:focus,.nav-search input:not(:placeholder-shown){cursor:text;outline:none;border-color:var(--red);background:#fff;width:210px;box-shadow:0 0 0 3px rgba(200,24,30,.12)}
.nav-search input::-webkit-search-cancel-button{cursor:pointer}
.search-results{position:absolute;top:calc(100% + 8px);right:0;width:360px;max-width:92vw;background:#fff;border:1px solid var(--border);border-radius:var(--radius-lg);box-shadow:var(--shadow-md);overflow:hidden;z-index:700}
.search-results[hidden]{display:none}
.search-results a{display:block;padding:9px 14px;border-bottom:1px solid var(--border);font-size:.84rem;font-weight:600;color:var(--dark-3);line-height:1.35}
.search-results a:last-child{border-bottom:none}
.search-results a small{display:block;font-weight:500;color:var(--grey-mid);font-size:.74rem}
.search-results a:hover,.search-results a.sel{background:#fdf1f1;color:var(--red)}
.search-empty{padding:12px 14px;font-size:.84rem;color:var(--grey-mid)}
.nav-item{position:relative}
.nav-link{display:flex;align-items:center;gap:4px;padding:8px 13px;font-size:.84rem;font-weight:600;color:var(--dark-3);border-radius:var(--radius);transition:color var(--ease),background var(--ease);white-space:nowrap}
.nav-link:hover,.nav-item:hover>.nav-link,.nav-link.active{color:var(--red);background:#fdf1f1}
.nav-chevron{transition:transform var(--ease);flex-shrink:0}
.nav-item:hover .nav-chevron{transform:rotate(180deg)}
.dropdown{position:absolute;top:calc(100% + 6px);left:50%;transform:translateX(-50%) translateY(-4px);background:#fff;border:1px solid var(--border);border-top:2px solid var(--red);border-radius:0 0 var(--radius-lg) var(--radius-lg);box-shadow:var(--shadow-md);min-width:210px;padding:10px 0;opacity:0;visibility:hidden;pointer-events:none;transition:opacity var(--ease),transform var(--ease)}
.dropdown::before{content:'';position:absolute;left:0;right:0;top:-8px;height:8px}
.nav-item:hover .dropdown,.nav-item:focus-within .dropdown{opacity:1;visibility:visible;pointer-events:auto;transform:translateX(-50%) translateY(0)}
.dd-heading{font-size:.67rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--grey-mid);padding:10px 18px 5px;border-top:1px solid var(--border);margin-top:4px}
.dd-heading:first-child{border-top:none;margin-top:0}
.dropdown a{display:block;padding:6px 18px;font-size:.84rem;font-weight:500;color:var(--dark-3);transition:color var(--ease),background var(--ease)}
.dropdown a:hover{color:var(--red);background:#fdf1f1}
.dropdown-mega{min-width:480px;padding:20px 22px;display:grid;grid-template-columns:1fr 1fr;gap:0 28px}
.mega-heading{font-size:.66rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--red);padding:10px 0 6px;border-bottom:1px solid var(--border);margin-bottom:2px;margin-top:8px}
.mega-heading:first-child{margin-top:0}
.dropdown-mega a{display:block;padding:5px 0;font-size:.83rem;font-weight:500;color:var(--dark-3);transition:color var(--ease),padding-left var(--ease)}
.dropdown-mega a:hover{color:var(--red);padding-left:5px;background:none}
.nav-call{margin-left:14px;display:flex;align-items:center;gap:7px;padding:9px 18px;background:var(--red);color:#fff!important;border-radius:var(--radius);font-size:.84rem;font-weight:700;transition:background var(--ease);white-space:nowrap;flex-shrink:0}
.nav-call:hover{background:var(--red-dark)}

/* buttons / CTA strip */
.btn{display:inline-flex;align-items:center;gap:8px;padding:13px 26px;border-radius:var(--radius);font-size:.9rem;font-weight:700;transition:background var(--ease),box-shadow var(--ease),color var(--ease);cursor:pointer;border:none}
.btn-white{background:#fff;color:var(--red)}.btn-white:hover{background:#f0f0f0;box-shadow:0 4px 16px rgba(0,0,0,.15)}
.cta-strip{background:var(--red);padding:18px 28px}.cta-strip .btn{padding:9px 20px;font-size:.86rem}
.cta-strip-inner{max-width:1280px;margin:0 auto;display:flex;align-items:center;justify-content:space-between;gap:24px;flex-wrap:wrap}
.cta-strip-title{font-size:1.1rem;font-weight:800;color:#fff;margin-bottom:1px}
.cta-strip-sub{font-size:.84rem;color:rgba(255,255,255,.8)}

/* footer */
footer{background:var(--dark);color:rgba(255,255,255,.6)}
.footer-top{max-width:1280px;margin:0 auto;padding:30px 28px 20px;display:grid;grid-template-columns:minmax(170px,.8fr) auto auto minmax(0,2.2fr);gap:24px 36px;align-items:start}
.foot-logo{display:block;height:48px;width:auto;margin-bottom:10px}
.foot-tagline{font-size:.8rem;color:rgba(255,255,255,.55);line-height:1.55;max-width:230px}
.foot-heading{font-size:.67rem;font-weight:700;letter-spacing:.13em;text-transform:uppercase;color:#fff;margin-bottom:10px}
.foot-links{display:grid;grid-template-columns:auto auto;gap:7px 22px;white-space:nowrap}.foot-links.one{grid-template-columns:auto}
.foot-links a{font-size:.82rem;line-height:1.4;color:rgba(255,255,255,.55);transition:color var(--ease)}.foot-links a:hover{color:#ff6b70}
.foot-contact{display:grid;grid-template-columns:auto 1fr;gap:0 28px}.nowrap{white-space:nowrap}
.foot-contact-row{display:flex;gap:9px;font-size:.8rem;line-height:1.45;color:rgba(255,255,255,.55);margin-bottom:7px;align-items:flex-start}
.foot-contact-row svg{flex-shrink:0;margin-top:3px;color:var(--red)}
.foot-contact-row strong{color:#fff}.foot-contact-row a:hover{color:#ff6b70}
.footer-bottom{border-top:1px solid rgba(255,255,255,.07);max-width:1280px;margin:0 auto;padding:12px 28px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
.footer-copy{font-size:.76rem;color:rgba(255,255,255,.4)}

/* back to top */
#back-top{position:fixed;right:20px;bottom:calc(20px + env(safe-area-inset-bottom,0px));z-index:400;width:46px;height:46px;border-radius:50%;background:var(--red);color:#fff;display:flex;align-items:center;justify-content:center;cursor:pointer;border:none;box-shadow:0 4px 14px rgba(0,0,0,.28);opacity:0;visibility:hidden;transform:translateY(12px);transition:opacity .25s ease,transform .25s ease,visibility .25s,background var(--ease);-webkit-tap-highlight-color:transparent;touch-action:manipulation}
#back-top.show{opacity:1;visibility:visible;transform:none}
#back-top:active{transform:scale(.92)}
@media(hover:hover){#back-top:hover{background:var(--red-dark)}}

/* ── tablet / mobile ── */
@media(max-width:1200px){
 .menu-toggle{display:inline-flex}
 .header-inner{height:60px;padding:0 18px}
 .main-nav{display:none;position:absolute;left:0;right:0;top:100%;background:#fff;flex-direction:column;align-items:stretch;gap:0;padding:6px 18px 20px;border-bottom:2px solid var(--red);box-shadow:var(--shadow-md);max-height:calc(100vh - 60px);max-height:calc(100dvh - 60px);overflow-y:auto;overscroll-behavior:contain}
 .main-nav.open{display:flex}
 .nav-item{border-bottom:1px solid var(--border)}
 .nav-link{padding:14px 4px;font-size:.96rem;justify-content:space-between;border-radius:0;background:none!important}
 .nav-link.active{color:var(--red)}
 .nav-chevron{width:40px;height:40px;padding:14px;margin:-10px -8px -10px 0}
 .nav-item:hover .nav-chevron{transform:none}
 .nav-item.open .nav-chevron{transform:rotate(180deg)}
 .dropdown,.nav-item:hover .dropdown,.nav-item:focus-within .dropdown{position:static;transform:none!important;opacity:1;visibility:visible;pointer-events:auto;display:none;border:none;border-left:2px solid var(--red);border-radius:0;box-shadow:none;min-width:0!important;margin:0 0 12px 4px;padding:2px 0 2px 14px}
 .dropdown::before{display:none}
 .nav-item.open .dropdown,.nav-item.open:hover .dropdown{display:block}
 .nav-item.open .dropdown-mega{display:grid;grid-template-columns:1fr;gap:0}
 .dropdown a,.dropdown-mega a{padding:9px 0}
 .dropdown-mega{padding:2px 0 2px 14px}
 .dropdown-mega a:hover{padding-left:0}
 .nav-call{margin:16px 0 0;justify-content:center;padding:13px 18px}
 .lang-switch{margin-left:auto;height:40px;padding:0 11px}
 .menu-toggle{margin-left:10px}
 .nav-search{order:-1;margin:10px 0 4px}
 .nav-search input,.nav-search input:focus,.nav-search input:not(:placeholder-shown){width:100%;height:44px;font-size:1rem;cursor:text}
 .search-results{position:static;width:100%;max-width:none;margin-top:6px;box-shadow:none}
}
@media(max-width:1100px){
 .footer-top{grid-template-columns:1fr 1fr;gap:22px 28px}
 .foot-contact{grid-template-columns:auto 1fr}
}
@media(max-width:640px){
 .topbar-inner{padding:7px 18px}
 .topbar-item.hide-sm{display:none}
 .footer-top{grid-template-columns:1fr;padding:28px 18px 18px}
 .footer-bottom{padding:16px 18px}
 .cta-strip{padding:18px}
 .foot-contact{grid-template-columns:1fr}.nowrap{white-space:normal}
 #back-top{right:14px;bottom:calc(14px + env(safe-area-inset-bottom,0px));width:44px;height:44px}
}
"""

CATALOG_CSS = r"""
/* category hero */
.cat-hero{background:var(--dark);color:#fff;padding:56px 28px 0;position:relative;overflow:hidden}
.cat-hero-grid{position:absolute;inset:0;opacity:.04;background-image:linear-gradient(rgba(255,255,255,.5) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.5) 1px,transparent 1px);background-size:60px 60px}
.cat-hero-accent{position:absolute;right:0;top:0;bottom:0;width:35%;background:linear-gradient(135deg,transparent 30%,rgba(200,24,30,.14) 100%)}
.cat-hero-inner{max-width:1280px;margin:0 auto;position:relative;z-index:2}
.breadcrumb{display:flex;align-items:center;gap:8px;font-size:.8rem;color:rgba(255,255,255,.6);margin-bottom:18px;flex-wrap:wrap}
.breadcrumb a{color:rgba(255,255,255,.6);transition:color var(--ease)}.breadcrumb a:hover{color:#fff}
.breadcrumb-sep{opacity:.4}
.cat-hero-title{font-size:clamp(1.9rem,5vw,3.2rem);font-weight:800;letter-spacing:-.03em;margin-bottom:12px;line-height:1.1}
.cat-hero-title span{color:#ff4a50}
.cat-hero-desc{font-size:1rem;color:rgba(255,255,255,.68);max-width:640px;line-height:1.7;margin-bottom:36px}
.subnav-wrap{position:relative;z-index:2;background:rgba(0,0,0,.35);border-top:1px solid rgba(255,255,255,.08)}
.subnav{max-width:1280px;margin:0 auto;display:flex;flex-wrap:wrap}
.subnav a{padding:16px 20px;font-size:.87rem;font-weight:600;color:rgba(255,255,255,.7);border-bottom:3px solid transparent;transition:all var(--ease);white-space:nowrap}
.subnav a:hover{color:#fff;border-bottom-color:var(--red);background:rgba(255,255,255,.04)}

/* catalog */
.catalog-body{max-width:1280px;margin:0 auto;padding:0 28px}
.cat-section{padding:64px 0;border-bottom:1px solid var(--border)}
.cat-section:last-child{border-bottom:none}
.cat-section-header{margin-bottom:36px}
.section-label{display:inline-flex;align-items:center;gap:8px;font-size:.72rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--red);margin-bottom:10px}
.section-label::before{content:'';display:inline-block;width:20px;height:2px;background:var(--red)}
.section-title{font-size:clamp(1.5rem,2.5vw,2rem);font-weight:800;letter-spacing:-.02em;color:var(--dark);margin-bottom:6px}
.section-desc{font-size:.93rem;color:var(--grey-mid)}
.group-title{font-size:1.02rem;font-weight:700;color:var(--dark);margin:34px 0 16px;padding-bottom:8px;border-bottom:1px solid var(--border);display:flex;align-items:baseline;gap:10px}
.group-title:first-of-type{margin-top:0}
.group-count{font-size:.76rem;font-weight:600;color:var(--grey-mid)}
.product-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:20px}
.product-card{display:flex;flex-direction:column;border:1px solid var(--border);border-radius:var(--radius-lg);overflow:hidden;background:#fff;color:inherit;transition:box-shadow var(--ease),transform var(--ease),border-color var(--ease)}
.product-card:hover{box-shadow:var(--shadow-lg);transform:translateY(-3px);border-color:transparent}
.product-thumb{aspect-ratio:1/1;background:#fff;border-bottom:1px solid var(--border);display:flex;align-items:center;justify-content:center;overflow:hidden}
.product-thumb img{width:100%;height:100%;object-fit:contain;padding:10px}
.product-card-top{padding:16px 18px 18px}
.product-brand{display:inline-block;padding:3px 10px;border-radius:100px;font-size:.68rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;margin-bottom:10px;background:var(--grey-light);color:var(--grey-dark)}
.product-name{font-size:.93rem;font-weight:700;color:var(--dark);margin-bottom:6px;line-height:1.3;overflow-wrap:anywhere}
.product-code{font-size:.76rem;color:var(--grey-mid);font-weight:500;overflow-wrap:anywhere}
.empty-note{padding:40px 28px;border:1px dashed var(--border);border-radius:var(--radius-lg);color:var(--grey-dark);background:var(--grey-light);max-width:760px}

/* product detail */
.pd-wrap{max-width:1280px;margin:0 auto;padding:36px 28px 72px}
.pd-crumb{display:flex;flex-wrap:wrap;gap:8px;font-size:.8rem;color:var(--grey-mid);margin-bottom:26px}
.pd-crumb a{color:var(--grey-dark)}.pd-crumb a:hover{color:var(--red)}
.pd-top{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:48px;align-items:start}
.pd-img{border:1px solid var(--border);border-radius:var(--radius-lg);background:#fff;aspect-ratio:1/1;display:flex;align-items:center;justify-content:center;overflow:hidden}
.pd-img img{width:100%;height:100%;object-fit:contain;padding:18px}
.pd-brand{display:inline-block;font-size:.72rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--red);margin-bottom:10px}
.pd-title{font-size:clamp(1.4rem,3vw,2.1rem);font-weight:800;letter-spacing:-.02em;line-height:1.2;color:var(--dark);margin-bottom:18px;overflow-wrap:anywhere}
.pd-meta{border-top:1px solid var(--border);margin-top:6px}
.pd-meta div{display:flex;justify-content:space-between;gap:16px;padding:11px 0;border-bottom:1px solid var(--border);font-size:.9rem}
.pd-meta span:first-child{color:var(--grey-mid)}.pd-meta span:last-child{font-weight:600;color:var(--dark);text-align:right;overflow-wrap:anywhere}
.pd-back{display:inline-flex;align-items:center;gap:6px;margin-top:22px;font-size:.88rem;font-weight:600;color:var(--red)}
.pd-back:hover{text-decoration:underline}
.pd-section{margin-top:52px}
.pd-section h2{font-size:1.25rem;font-weight:800;letter-spacing:-.01em;margin-bottom:16px;padding-bottom:10px;border-bottom:2px solid var(--red);display:inline-block}
.pd-desc{font-size:.93rem;color:var(--grey-dark);line-height:1.75;max-width:900px;overflow-wrap:anywhere}
.pd-desc p{margin-bottom:12px}.pd-desc ul,.pd-desc ol{margin:0 0 14px 22px}.pd-desc ul{list-style:disc}.pd-desc ol{list-style:decimal}
.pd-desc h3,.pd-desc h4{color:var(--dark);margin:20px 0 8px;font-size:1rem}
.pd-desc img{max-width:100%;height:auto;display:inline-block}
.table-wrap{overflow-x:auto;margin:0 0 16px;-webkit-overflow-scrolling:touch}
.pd-desc table,.pd-spec table{border-collapse:collapse;width:100%;font-size:.88rem}
.pd-desc td,.pd-desc th,.pd-spec td,.pd-spec th{border:1px solid var(--border);padding:9px 12px;text-align:left;vertical-align:top}
.pd-desc th,.pd-spec th{background:var(--grey-light);color:var(--dark)}
.pd-spec{max-width:760px}.pd-spec td:first-child{color:var(--grey-dark);width:55%}.pd-spec td:last-child{font-weight:600;color:var(--dark)}
.related-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:20px}

@media(max-width:1100px){.product-grid,.related-grid{grid-template-columns:repeat(3,1fr)}}
@media(max-width:900px){.pd-top{grid-template-columns:1fr;gap:28px}.related-grid{grid-template-columns:repeat(2,1fr)}}
@media(max-width:768px){
 .product-grid{grid-template-columns:repeat(2,1fr);gap:14px}
 .cat-hero{padding:36px 18px 0}
 .catalog-body{padding:0 18px}.cat-section{padding:44px 0}
 .subnav{flex-wrap:nowrap;overflow-x:auto;-webkit-overflow-scrolling:touch;scrollbar-width:none}.subnav::-webkit-scrollbar{display:none}
 .subnav a{padding:14px 16px}
 .pd-wrap{padding:24px 18px 56px}
 .product-card-top{padding:12px 14px 14px}
}
@media(max-width:420px){.product-grid,.related-grid{gap:10px}.product-name{font-size:.86rem}.pd-meta div{flex-direction:column;gap:2px}.pd-meta span:last-child{text-align:left}}
"""

_fc = ROOT + "assets/fonts/inter.css"
BASE_CSS = (open(_fc, encoding="utf-8").read() if os.path.exists(_fc) else "") + BASE_CSS + r"""
/* click-to-load map (no third-party request before the visitor asks for it) */
"""
CATALOG_CSS += r"""
/* legal pages */
.legal{max-width:820px;margin:0 auto;padding:44px 28px 72px}
.legal h1{font-size:clamp(1.6rem,4vw,2.2rem);font-weight:800;letter-spacing:-.02em;color:var(--dark);margin:14px 0 6px}
.legal .legal-date{font-size:.82rem;color:var(--grey-mid);margin-bottom:28px}
.legal h2{font-size:1.1rem;font-weight:800;color:var(--dark);margin:30px 0 10px;padding-bottom:8px;border-bottom:2px solid var(--red);display:inline-block}
.legal p,.legal li{font-size:.94rem;color:var(--grey-dark);line-height:1.75;margin-bottom:10px}
.legal ul{list-style:disc;margin:0 0 12px 22px}
.legal a{color:var(--red);font-weight:600}.legal a:hover{text-decoration:underline}
.legal .legal-crumb{font-size:.8rem;color:var(--grey-mid)}.legal .legal-crumb a{color:var(--grey-dark);font-weight:500}
@media(max-width:768px){.legal{padding:28px 18px 56px}}
"""
SITE_JS = r"""(function(){
 var sf=document.querySelector('.nav-search');
 if(sf){var inp=sf.querySelector('input'),box=sf.querySelector('.search-results'),root=sf.getAttribute('data-root')||'',EN=document.documentElement.lang==='en',data=null,loading=false,sel=-1;
  function norm(s){return (s||'').toLowerCase()}
  function load(cb){if(data)return cb();if(loading)return;loading=true;var s=document.createElement('script');s.src=(sf.getAttribute('data-assets')||root)+'assets/'+(EN?'search-en.js':'search.js');s.onload=function(){data=window.BOSS_SEARCH||[];cb()};s.onerror=function(){data=[];cb()};document.head.appendChild(s)}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  function render(){var q=norm(inp.value).trim();sel=-1;if(q.length<2){box.hidden=true;box.innerHTML='';return}
   var tk=q.split(/\s+/),res=[];for(var i=0;i<data.length&&res.length<8;i++){var d=data[i],h=norm(d[0]+' '+d[1]+' '+d[2]+' '+(d[4]||''));if(tk.every(function(w){return h.indexOf(w)>-1}))res.push(d)}
   box.innerHTML=res.length?res.map(function(d){return '<a href="'+root+d[3]+'">'+esc(d[0])+(d[1]?'<small>'+esc(d[1])+'</small>':'')+'</a>'}).join(''):'<div class="search-empty">'+(EN?'No products found.':'Няма намерени продукти.')+'</div>';box.hidden=false}
  inp.addEventListener('input',function(){load(render)});
  inp.addEventListener('focus',function(){if(inp.value.length>1)load(render);else load(function(){})});
  inp.addEventListener('keydown',function(e){var a=box.querySelectorAll('a');
   if(e.key==='ArrowDown'||e.key==='ArrowUp'){if(!a.length)return;e.preventDefault();sel=(sel+(e.key==='ArrowDown'?1:-1)+a.length)%a.length;a.forEach(function(n,i){n.classList.toggle('sel',i===sel)})}
   else if(e.key==='Enter'){var t=a[sel>-1?sel:0];if(t)location.href=t.href}
   else if(e.key==='Escape'){box.hidden=true}});
  document.addEventListener('click',function(e){if(!sf.contains(e.target))box.hidden=true});}
 var cs=document.querySelectorAll('[data-count]');
 function run(e){var n=+e.getAttribute('data-count'),t0=null,d=1400;if(matchMedia('(prefers-reduced-motion:reduce)').matches){e.textContent=n;return}
  function st(ts){if(!t0)t0=ts;var p=Math.min((ts-t0)/d,1),v=Math.round(n*(1-Math.pow(1-p,3)));e.textContent=v;if(p<1)requestAnimationFrame(st)}requestAnimationFrame(st)}
 if(cs.length){if('IntersectionObserver'in window){var io=new IntersectionObserver(function(en){en.forEach(function(x){if(x.isIntersecting){run(x.target);io.unobserve(x.target)}})},{threshold:.4});cs.forEach(function(e){e.textContent='0';io.observe(e)})}else{cs.forEach(function(e){e.textContent=e.getAttribute('data-count')})}}
 var root_=document.documentElement,raf_;
 function sc(y){cancelAnimationFrame(raf_);var from=window.pageYOffset,d=y-from;if(Math.abs(d)<2)return;
  if(matchMedia('(prefers-reduced-motion:reduce)').matches){window.scrollTo(0,y);return}
  var dur=Math.min(900,Math.max(450,Math.abs(d)*.3)),t0=null;root_.style.scrollBehavior='auto';
  function off(){window.removeEventListener('wheel',stop);window.removeEventListener('touchstart',stop);root_.style.scrollBehavior=''}
  function stop(){cancelAnimationFrame(raf_);off()}
  window.addEventListener('wheel',stop,{passive:true});window.addEventListener('touchstart',stop,{passive:true});
  function step(ts){if(!t0)t0=ts;var p=Math.min((ts-t0)/dur,1),e=p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2;window.scrollTo(0,from+d*e);if(p<1)raf_=requestAnimationFrame(step);else off()}
  raf_=requestAnimationFrame(step)}
 var bt=document.getElementById('back-top'),hd=document.getElementById('header'),tk_=false;
 function onScroll(){tk_=false;var y=window.pageYOffset;if(bt)bt.classList.toggle('show',y>400);if(hd)hd.classList.toggle('scrolled',y>8)}
 window.addEventListener('scroll',function(){if(!tk_){tk_=true;requestAnimationFrame(onScroll)}},{passive:true});onScroll();
 if(bt){var tt=0;
  bt.addEventListener('touchend',function(e){if(e.cancelable)e.preventDefault();tt=Date.now();sc(0)});
  bt.addEventListener('click',function(){if(Date.now()-tt<700)return;sc(0)})}
 function normp(p){return p.replace(/index\.html$/,'')}
 document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');
  if(!a||e.defaultPrevented||e.metaKey||e.ctrlKey||e.shiftKey||e.button>0||a.target==='_blank'||a.hasAttribute('download'))return;
  var u;try{u=new URL(a.href,location.href)}catch(x){return}
  if(u.origin!==location.origin||normp(u.pathname)!==normp(location.pathname))return;
  var nv=document.getElementById('main-nav');if(nv&&nv.contains(a)&&nv.classList.contains('open')){nv.classList.remove('open');var tb=document.querySelector('.menu-toggle');if(tb)tb.setAttribute('aria-expanded','false')}
  if(!u.hash||u.hash==='#'){e.preventDefault();sc(0);if(location.hash)history.replaceState(null,'',location.pathname+location.search);return}
  var el=document.getElementById(decodeURIComponent(u.hash.slice(1)));if(!el)return;
  e.preventDefault();sc(el.getBoundingClientRect().top+window.pageYOffset-(parseInt(getComputedStyle(el).scrollMarginTop)||0));history.pushState(null,'',u.hash)});
 if('IntersectionObserver'in window&&!matchMedia('(prefers-reduced-motion:reduce)').matches){
  var rv=[].slice.call(document.querySelectorAll('.cat-card,.pop-card,.why-card,.loc-card,.product-card,.section-hd')).filter(function(n){return n.getBoundingClientRect().top>window.innerHeight*.92});
  var ro=new IntersectionObserver(function(en){en.forEach(function(x){if(x.isIntersecting){var n=x.target;n.classList.add('in');ro.unobserve(n);setTimeout(function(){n.classList.remove('reveal','in');n.style.transitionDelay=''},950)}})},{rootMargin:'0px 0px -6% 0px'});
  rv.forEach(function(n,i){n.classList.add('reveal');n.style.transitionDelay=(i%4)*70+'ms';ro.observe(n)})}
 var tg=document.querySelector('.menu-toggle'),nav=document.getElementById('main-nav');
 if(!tg||!nav)return;
 function setOpen(o){nav.classList.toggle('open',o);tg.setAttribute('aria-expanded',o?'true':'false');}
 tg.addEventListener('click',function(){setOpen(!nav.classList.contains('open'));});
 nav.addEventListener('click',function(e){
  if(window.innerWidth>1200)return;
  var ch=e.target.closest('.nav-chevron');
  if(ch){e.preventDefault();ch.closest('.nav-item').classList.toggle('open');return;}
  if(e.target.closest('.dropdown a'))setOpen(false);
 });
 document.addEventListener('keydown',function(e){if(e.key==='Escape')setOpen(false);});
 document.addEventListener('click',function(e){if(nav.classList.contains('open')&&!nav.contains(e.target)&&!tg.contains(e.target))setOpen(false)});
 window.addEventListener('resize',function(){if(window.innerWidth>1200)setOpen(false);});
 var hs=document.querySelectorAll('.hero-slide');
 if(hs.length>1){var cur=0,tm=null,rm=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  function show(n){hs[cur].classList.remove('is-on');cur=n%hs.length;hs[cur].classList.add('is-on')}
  function next(){var n=(cur+1)%hs.length;hs[n].classList.add('ld');setTimeout(function(){show(n)},60)}
  function start(){if(!tm&&!rm)tm=setInterval(next,6500)}
  function stop(){clearInterval(tm);tm=null}
  function init(){for(var i=1;i<hs.length;i++)hs[i].classList.add('ld');start()}
  if(document.readyState==='complete')setTimeout(init,800);else window.addEventListener('load',function(){setTimeout(init,800)});
  document.addEventListener('visibilitychange',function(){document.hidden?stop():start()});
 }
})();
"""

def vhash(s): return hashlib.md5(s.encode()).hexdigest()[:8]
V_BASE, V_CAT, V_JS = vhash(BASE_CSS), vhash(CATALOG_CSS), vhash(SITE_JS)
import hashlib as _h
V_LOGO = _h.md5(open(ROOT + "assets/brand/logo.svg", "rb").read() + open(ROOT + "assets/brand/logo-white.svg", "rb").read() + open(ROOT + "favicon.svg", "rb").read()).hexdigest()[:8]

# ───────────────────────────── helpers ─────────────────────────────
TR = dict(zip("абвгдежзийклмнопрстуфхцчшщъьюя",
              ["a","b","v","g","d","e","zh","z","i","y","k","l","m","n","o","p","r","s","t","u","f","h","ts","ch","sh","sht","a","y","yu","ya"]))
def translit(s):
    s = "".join(TR.get(ch, ch) for ch in s.lower())
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "item"
def esc(s): return H.escape(s or "", quote=True)

# ───────────────────────────── data ─────────────────────────────
P = [p for p in json.load(open(CRAWL + "data/products.json", encoding="utf-8")) if p["name"]]
LABELS = {}
for p in P:
    segs = p["href"].strip("/").split("/")[:-1]; names = p["bc"][:-1]
    if len(segs) == len(names):
        for i in range(len(segs)): LABELS["/" + "/".join(segs[:i + 1])] = names[i]
LABELS.update({"/химия/химия-други/полиеретаново-лепило": "Полиуретаново лепило",   # fixes live-site typo
               "/изолации/топлоизолация/eps_стиропор": "EPS (стиропор)", "/основни": "Основни материали",
               "/химия": "Строителна химия", "/градина/стъпала": "Стъпала", "/градина/други": "Други"})

PAGES = OrderedDict([
    ("grub", dict(file="grub-stroej.html", nav="Груб строеж", tops=["/груб-строеж", "/основни"], title="Груб строеж", accent="Основата на всяка сграда", bg="linear-gradient(135deg,#1a1a1a,#2c2216)")),
    ("pokr", dict(file="pokrivni.html", nav="Покривни", tops=["/покривни"], title="Покривни материали", accent="Керемиди, фолио и аксесоари", bg="linear-gradient(135deg,#1a1e2c,#2c1a1a)")),
    ("izol", dict(file="izolacii.html", nav="Изолации", tops=["/изолации"], title="Изолации", accent="Топло-, хидро- и шумоизолация", bg="linear-gradient(135deg,#0a1a28,#1a2a1a)")),
    ("him",  dict(file="himiya.html", nav="Химия", tops=["/химия"], title="Строителна химия", accent="Мазилки, лепила и шпакловки", bg="linear-gradient(135deg,#1a1a2c,#2c1a1a)")),
    ("suho", dict(file="suho.html", nav="Сухо стр-во", tops=["/сухо-строителство"], title="Сухо строителство", accent="Гипскартон, профили и крепеж", bg="linear-gradient(135deg,#1e1e1e,#2a2a2a)")),
    ("grad", dict(file="gradina.html", nav="Градина", tops=["/градина"], title="Градина & Екстериор", accent="Павета, плочи, бордюри и ограда", bg="linear-gradient(135deg,#1a2a1a,#2c2a1a)")),
])

def classify(p):
    segs = p["href"].strip("/").split("/")[:-1]
    path = ["/" + "/".join(segs[:i + 1]) for i in range(len(segs))]
    key = next(k for k, d in PAGES.items() if path[0] in d["tops"])
    if len(path) == 1:   # only top-level on the live site (10 Semmelrock items)
        return key, ("/градина/стъпала" if "стъпал" in p["name"].lower() else "/градина/други"), None
    return key, path[1], (path[2] if len(path) > 2 else None)

tree = {k: OrderedDict() for k in PAGES}
for p in P:
    k, l2, l3 = classify(p)
    p["_page"], p["_l2"], p["_l3"] = k, l2, l3
    tree[k].setdefault(l2, OrderedDict()).setdefault(l3, []).append(p)
ORDER_L2 = {
    "grub": ["/груб-строеж/стена", "/груб-строеж/кофраж", "/груб-строеж/груб-строеж-други", "/основни/хоросан", "/основни/цимент", "/основни/разтвор-зидария"],
    "pokr": ["/покривни/керемиди", "/покривни/аксесоари-покрив", "/покривни/покрив-други"],
    "izol": ["/изолации/топлоизолация", "/изолации/хидроизолация", "/изолации/шумоизолация"],
    "him":  ["/химия/гипсови", "/химия/циментови", "/химия/бои", "/химия/химия-други"],
    "grad": ["/градина/настилки", "/градина/плочи", "/градина/бордюри", "/градина/ограда", "/градина/стъпала", "/градина/други"]}
for k in tree:
    od = tree[k]; o = ORDER_L2.get(k, [])
    tree[k] = OrderedDict((x, od[x]) for x in [x for x in o if x in od] + sorted(x for x in od if x not in o))
    for g in tree[k].values():
        for items in g.values(): items.sort(key=lambda p: p["name"].lower())

used = set()
for p in sorted(P, key=lambda x: x["id"]):
    base = translit(p["href"].strip("/").split("/")[-1]); name = base if base not in used else f"{base}-{p['id']}"
    used.add(name)
    p["_file"] = f"produkti/{name}.html"
    p["_img"] = f"produkti/img/{p['id']}.webp" if p["image"] else ""
    p["_thumb"] = f"produkti/img/t/{p['id']}.webp" if p["image"] else ""

def sec_id(l2): return translit(l2.split("/")[-1])
def grp_id(l2, l3): return translit(l3.split("/")[-1]) if l3 else sec_id(l2) + "-all"
def lab(path): return LABELS.get(path, path.split("/")[-1])

# ───────────────────────────── images → WebP ─────────────────────────────
def to_webp(src, dst, max_side, q):
    im = Image.open(src)
    im.load()
    if im.mode in ("P", "LA", "PA"): im = im.convert("RGBA")
    elif im.mode not in ("RGB", "RGBA"): im = im.convert("RGB")
    if max(im.size) > max_side:
        im.thumbnail((max_side, max_side), Image.LANCZOS)
    im.save(dst, "WEBP", quality=q, method=6)

def webp_size(path):
    with Image.open(path) as im: return im.size

IMGMETA = {}
def prep_images():
    os.makedirs(ROOT + "produkti/img/t", exist_ok=True)
    for p in P:
        if not p["image"]: continue
        main, th = ROOT + p["_img"], ROOT + p["_thumb"]
        if not os.path.exists(main): to_webp(CRAWL + p["image"], main, 600, 82)
        if not os.path.exists(th): to_webp(CRAWL + p["image"], th, 400, 80)
        IMGMETA[p["id"]] = (webp_size(main), webp_size(th))

_mp = ROOT + "_tools/data/desc_map.json"
DESC_DIR = ROOT + "_tools/data/desc_images"   # optional originals; WebP copies in produkti/img/desc are what the site uses
DESC_MAP = json.load(open(_mp, encoding="utf-8")) if os.path.exists(_mp) else {}
DESC_META = {}
def prep_desc_images():
    os.makedirs(ROOT + "produkti/img/desc", exist_ok=True)
    if os.path.isdir(DESC_DIR):
        for f in glob.glob(DESC_DIR + "/d*.*"):
            stem = os.path.splitext(os.path.basename(f))[0]
            dst = ROOT + f"produkti/img/desc/{stem}.webp"
            if not os.path.exists(dst): to_webp(f, dst, 1200, 88)
    for f in glob.glob(ROOT + "produkti/img/desc/*.webp"):
        DESC_META[os.path.splitext(os.path.basename(f))[0]] = webp_size(f)

# ───────────────────────────── shared page parts ─────────────────────────────
CHEV = '<svg class="nav-chevron" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="6 9 12 15 18 9"/></svg>'
PHONE = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07A19.5 19.5 0 013.4 10.5 19.79 19.79 0 01.34 1.84 2 2 0 012.32 0h3a2 2 0 012 1.72c.127.96.361 1.903.7 2.81a2 2 0 01-.45 2.11L6.91 7.91a16 16 0 006.16 6.16l1.27-1.27a2 2 0 012.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0122 16.92z"/></svg>'
PIN = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z"/><circle cx="12" cy="10" r="3"/></svg>'
MAIL = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 4h16a2 2 0 012 2v12a2 2 0 01-2 2H4a2 2 0 01-2-2V6a2 2 0 012-2z"/><polyline points="22,6 12,13 2,6"/></svg>'
BARS = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>'
CLOCK = '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>'
UP = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="18 15 12 9 6 15"/></svg>'

def nav_html(active, pre=""):
    out = []
    for k, d in PAGES.items():
        cls = "nav-link active" if d["nav"] == active else "nav-link"
        cur = ' aria-current="page"' if d["nav"] == active else ""
        link = f'<a href="{pre}{d["file"]}" class="{cls}"{cur}>{esc(d["nav"])}{CHEV}</a>'
        secs = tree[k]
        if not secs:
            out.append(f'<div class="nav-item">{link}</div>'); continue
        blocks = []
        for l2, groups in secs.items():
            items = [f'<div class="mega-heading">{esc(lab(l2))}</div>']
            named = [l3 for l3 in groups if l3]
            if named:
                for l3 in named: items.append(f'<a href="{pre}{d["file"]}#{grp_id(l2, l3)}">{esc(lab(l3))}</a>')
                if None in groups: items.append(f'<a href="{pre}{d["file"]}#{grp_id(l2, None)}">Други</a>')
            else:
                items.append(f'<a href="{pre}{d["file"]}#{sec_id(l2)}">Всички продукти</a>')
            blocks.append("\n".join(items))
        half = (len(blocks) + 1) // 2
        cols = ['<div>' + "\n".join(blocks[:half]) + '</div>'] + (['<div>' + "\n".join(blocks[half:]) + '</div>'] if blocks[half:] else [])
        out.append(f'<div class="nav-item">{link}<div class="dropdown{" dropdown-mega" if len(cols) > 1 else ""}">{"".join(cols)}</div></div>')
    act = " active" if active == "Информация" else ""
    cur = ' aria-current="page"' if active == "Информация" else ""
    out.append(f'<div class="nav-item"><a href="{pre}index.html#locations" class="nav-link{act}"{cur}>Информация{CHEV}</a><div class="dropdown">'
               f'<a href="{pre}index.html#locations">Обекти &amp; контакти</a><a href="{pre}dostavka.html">Доставка</a><a href="{pre}poveritelnost.html">Политика за поверителност</a></div></div>')
    out.append(f'<form class="nav-search" role="search" data-root="{pre}" data-assets="{pre}" onsubmit="return false"><label><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.5" y2="16.5"/></svg><input type="search" placeholder=" " autocomplete="off" aria-label="Търсене на продукт"/></label><div class="search-results" hidden></div></form>')
    out.append(f'<a href="tel:+359884556690" class="nav-call">{PHONE}Обади се</a>')
    return "\n".join(out)

def header_html(active, pre):
    return f"""<a class="skip-link" href="#main">Към съдържанието</a>
<button id="back-top" type="button" aria-label="Към началото на страницата">{UP}</button>
<div class="topbar"><div class="topbar-inner">
  <div class="topbar-group">
    <div class="topbar-item">{PHONE.replace('width="14" height="14"','width="12" height="12"')}<a href="tel:+359884556690" class="topbar-phone">+359 884 55 6690</a></div>
    <div class="topbar-item hide-sm">{PIN.replace('width="13" height="13"','width="12" height="12"')}<span>Пловдив — два обекта</span></div>
  </div>
  <div class="topbar-group"><div class="topbar-item hide-sm">{CLOCK}<span>Пон–Пет: 08:00–17:30 &nbsp;·&nbsp; Съб: 08:00–13:00</span></div></div>
</div></div>
<header id="header"><div class="header-inner">
  <a href="{pre}index.html" class="logo" aria-label="Босстор — начална страница"><img src="{pre}assets/brand/logo.svg?v={V_LOGO}" alt="Босстор — строителни материали" width="175" height="54"/></a>
  <a class="lang-switch" href="#" hreflang="en" lang="en" title="English" aria-label="English version"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 014 10 15.3 15.3 0 01-4 10 15.3 15.3 0 01-4-10 15.3 15.3 0 014-10z"/></svg><span>EN</span></a>
  <button class="menu-toggle" type="button" aria-label="Меню" aria-expanded="false" aria-controls="main-nav">{BARS}</button>
  <nav class="main-nav" id="main-nav" aria-label="Основна навигация">
{nav_html(active, pre)}
  </nav>
</div></header>"""

COMPANY = {"name": "БОССТОР ООД", "eik": "115627060", "vat": "BG115627060",
           "seat": "гр. Пловдив 4013, ул. „Димитър Талев“ 19", "email": "sales@bosstore.bg", "phone": "+359 884 55 6690"}

def footer_html(pre):
    return f"""<div class="cta-strip"><div class="cta-strip-inner">
  <div><div class="cta-strip-title">Нужна ви е консултация?</div><div class="cta-strip-sub">Обадете се и ще ви насочим към правилния продукт.</div></div>
  <a href="tel:+359884556690" class="btn btn-white">{PHONE.replace('width="14" height="14"','width="15" height="15"')}+359 884 55 6690</a>
</div></div>
<footer>
  <div class="footer-top">
    <div><img class="foot-logo" src="{pre}assets/brand/logo-white.svg?v={V_LOGO}" alt="Босстор" width="156" height="48" loading="lazy"/><div class="foot-tagline">Строителни материали в Пловдив. Доставка до обект в Пловдив и околността.</div></div>
    <div><div class="foot-heading">Категории</div><div class="foot-links">
      <a href="{pre}grub-stroej.html">Груб строеж</a><a href="{pre}pokrivni.html">Покривни</a><a href="{pre}izolacii.html">Изолации</a>
      <a href="{pre}himiya.html">Строителна химия</a><a href="{pre}suho.html">Сухо строителство</a><a href="{pre}gradina.html">Градина</a></div></div>
    <div><div class="foot-heading">Информация</div><div class="foot-links one">
      <a href="{pre}index.html#locations">Обекти &amp; контакти</a><a href="{pre}dostavka.html">Доставка</a><a href="{pre}poveritelnost.html">Политика за поверителност</a></div></div>
    <div><div class="foot-heading">Контакти</div><div class="foot-contact">
      <div>
        <div class="foot-contact-row">{PHONE.replace('width="14" height="14"','width="13" height="13"')}<strong><a href="tel:+359884556690">+359 884 55 6690</a></strong></div>
        <div class="foot-contact-row">{MAIL}<a href="mailto:sales@bosstore.bg">sales@bosstore.bg</a></div>
        <div class="foot-contact-row">{CLOCK}<span class="nowrap">Пон–Пет 08:00–17:30 · Съб 08:00–13:00<br>Неделя — почивен ден</span></div>
      </div>
      <div>
        <div class="foot-contact-row">{PIN}<span>Трация, бул. „Освобождение“ (срещу Мебелна къща), 4000 Пловдив</span></div>
        <div class="foot-contact-row">{PIN}<span>Пазарджишко шосе (кръговото с околовръстното), 4205 Пловдив</span></div>
      </div>
    </div></div>
  </div>
  <div class="footer-bottom"><div class="footer-copy">&copy; {datetime.date.today().year} БОССТОР ООД</div></div>
</footer>"""

OG_LOGO = (f'<meta property="og:image" content="{SITE}/assets/brand/og-image.png"/><meta property="og:image:type" content="image/png"/>'
           '<meta property="og:image:width" content="1200"/><meta property="og:image:height" content="630"/><meta property="og:image:alt" content="BO\'store logo"/>')
def head_html(title, desc, pre, canon, og_image=None, jsonld=None, extra_css=True):
    ogi = (f'<meta property="og:image" content="{SITE}/{og_image}"/>' if og_image else OG_LOGO) + '<meta name="twitter:card" content="summary_large_image"/>'
    ld = f'<script type="application/ld+json">{jsonld}</script>' if jsonld else ""
    return f"""<!DOCTYPE html>
<html lang="bg">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}"/>
<link rel="canonical" href="{SITE}/{canon}"/>
<link rel="icon" href="{pre}favicon.svg?v={V_LOGO}" type="image/svg+xml"/><link rel="icon" href="{pre}favicon.ico?v={V_LOGO}" sizes="48x48"/><link rel="apple-touch-icon" href="{pre}apple-touch-icon.png?v={V_LOGO}"/><meta name="theme-color" content="#C8181E"/>
<meta property="og:type" content="website"/><meta property="og:locale" content="bg_BG"/><meta property="og:site_name" content="Босстор"/>
<meta property="og:title" content="{esc(title)}"/><meta property="og:description" content="{esc(desc)}"/><meta property="og:url" content="{SITE}/{canon}"/>{ogi}
<link rel="preload" href="{pre}assets/fonts/inter-cyrillic-wght-normal.woff2" as="font" type="font/woff2" crossorigin/>
<link rel="preload" href="{pre}assets/fonts/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin/>
<link rel="stylesheet" href="{pre}assets/base.css?v={V_BASE}"/>
<link rel="stylesheet" href="{pre}assets/catalog.css?v={V_CAT}"/>
<script src="{pre}assets/site.js?v={V_JS}" defer></script>
{ld}
</head>
<body>
"""

# ───────────────────────────── cards ─────────────────────────────
def card(p, inside=False):
    rel = (lambda s: s.replace("produkti/", "", 1)) if inside else (lambda s: s)
    if p["_thumb"]:
        (w, h), (tw, th) = IMGMETA[p["id"]]
        img = f'<div class="product-thumb"><img src="{rel(p["_thumb"])}" width="{tw}" height="{th}" alt="{esc(p["name"])}" loading="lazy" decoding="async"></div>'
    else:
        img = '<div class="product-thumb"></div>'
    brand = f'<span class="product-brand">{esc(p["mfr"])}</span>' if p["mfr"] else ""
    code = f'<div class="product-code">Код: {esc(p["code"])}</div>' if p["code"] else ""
    return f'<a class="product-card" href="{rel(p["_file"])}">{img}<div class="product-card-top">{brand}<div class="product-name">{esc(p["name"])}</div>{code}</div></a>'

# ───────────────────────────── catalog pages ─────────────────────────────
def build_catalog(k):
    d = PAGES[k]; secs = tree[k]
    n = sum(len(v) for g in secs.values() for v in g.values())
    sub = "".join(f'<a href="#{sec_id(l2)}">{esc(lab(l2))}</a>' for l2 in secs)
    hero_desc = ("Категории: " + ", ".join(lab(l2) for l2 in secs) + ".") if secs else "В момента в тази категория няма публикувани продукти."
    desc = f"{d['title']} — {n} продукта в каталога на Босстор, Пловдив." if n else f"{d['title']} — каталог на Босстор, Пловдив."
    hero = f"""<main id="main">
<div class="cat-hero" style="background:{d['bg']}">
  <div class="cat-hero-grid"></div><div class="cat-hero-accent"></div>
  <div class="cat-hero-inner">
    <nav class="breadcrumb" aria-label="Пътека"><a href="index.html">Начало</a><span class="breadcrumb-sep">›</span><span>{esc(d['title'])}</span></nav>
    <h1 class="cat-hero-title">{esc(d['title'])}<br><span>{esc(d['accent'])}</span></h1>
    <p class="cat-hero-desc">{esc(hero_desc)}{f' Общо {n} продукта.' if n else ''}</p>
  </div>
  {f'<div class="subnav-wrap"><nav class="subnav" aria-label="Подкатегории">{sub}</nav></div>' if sub else ''}
</div>
<div class="catalog-body">"""
    body = []
    if not secs:
        body.append('<div class="cat-section"><div class="empty-note">В момента в тази категория няма публикувани продукти. '
                    'Обадете се на <a href="tel:+359884556690" style="color:var(--red);font-weight:700">+359 884 55 6690</a> за наличности.</div></div>')
    for l2, groups in secs.items():
        cnt = sum(len(v) for v in groups.values()); inner = []
        for l3, items in groups.items():
            if l3 or len(groups) > 1:
                inner.append(f'<h3 class="group-title" id="{grp_id(l2, l3)}">{esc(lab(l3) if l3 else "Други")}<span class="group-count">{len(items)}</span></h3>')
            else:
                inner.append(f'<span id="{grp_id(l2, l3)}"></span>')
            inner.append('<div class="product-grid">' + "".join(card(p) for p in items) + '</div>')
        body.append(f'<section class="cat-section" id="{sec_id(l2)}"><div class="cat-section-header"><div class="section-label">{esc(d["title"])}</div>'
                    f'<h2 class="section-title">{esc(lab(l2))}</h2><p class="section-desc">{cnt} {"продукт" if cnt == 1 else "продукта"}</p></div>{"".join(inner)}</section>')
    page = (head_html(f"{d['title']} | Босстор Пловдив", desc, "", d["file"]) + header_html(d["nav"], "") + hero + "".join(body) + "</div></main>\n" + footer_html("")
            + "\n</body>\n</html>\n")
    open(ROOT + d["file"], "w", encoding="utf-8").write(page)
    return n

# ───────────────────────────── descriptions ─────────────────────────────
ALLOWED = {"img", "p", "br", "ul", "ol", "li", "strong", "b", "em", "i", "u", "h3", "h4", "table", "thead", "tbody", "tr", "th", "td", "sup", "sub"}
UNWRAP = {"span", "font", "div", "section", "article", "a", "blockquote", "o:p", "dl", "dd", "dt", "small", "big", "center"}
def clean(html_in, pid=None):
    if not html_in: return ""
    s = BeautifulSoup(html_in, "html.parser")
    imap = DESC_MAP.get(pid, {}) if pid else {}
    for im in s.find_all("img"):
        src = (im.get("src") or "").strip()
        if src in imap:   # bosstore-hosted description image, stored locally as WebP
            stem = os.path.splitext(os.path.basename(imap[src]))[0]
            a = {"src": f"img/desc/{stem}.webp", "alt": "", "loading": "lazy", "decoding": "async"}
            if stem in DESC_META: a["width"], a["height"] = str(DESC_META[stem][0]), str(DESC_META[stem][1])
            im.attrs = a
        else: im.decompose()
    for t in s.find_all(["script", "style", "iframe", "svg", "video", "audio", "object", "form", "input", "button"]): t.decompose()
    # scraped-page leftovers: some live descriptions contain the old site's inline JS and footer as text — cut from the first such node on
    _nodes = [n for n in s.find_all(string=True)]
    for _i, _n in enumerate(_nodes):
        if "$('#button-cart')" in _n or ("<script" in _n and "function" in _n):
            for _m in _nodes[_i:]: _m.extract()
            break
    for t in s.find_all(["h1", "h2", "h5", "h6"]): t.name = "h3"
    for t in list(s.find_all(True)):
        if t.name in UNWRAP: t.unwrap()
    for t in list(s.find_all(True)):
        if t.name not in ALLOWED: t.unwrap()
        else:
            t.attrs = {a: v for a, v in t.attrs.items() if (t.name in ("td", "th") and a in ("colspan", "rowspan")) or (t.name == "img")}
    for t in s.find_all(["p", "li", "h3", "h4", "strong", "b", "em", "i", "u"]):
        if not t.get_text(strip=True).replace("\xa0", "") and not t.find(["table", "ul", "ol", "img"]): t.decompose()
    for t in s.find_all(["ul", "ol"]):
        if not t.get_text(strip=True) and not t.find(["table", "img"]): t.decompose()
    for t in s.find_all("table"):
        t.wrap(s.new_tag("div", attrs={"class": "table-wrap"}))
    out = re.sub(r"(<br\s*/?>\s*){2,}", "<br/>", str(s)).replace("\xa0", " ")
    return out.strip()

def spec_html(spec):
    rows = []
    for r in spec:
        if len(r) == 1:
            if r[0].strip().lower() == "характеристика" and not rows: continue
            rows.append(f'<tr><th colspan="2">{esc(r[0])}</th></tr>')
        elif len(r) >= 2:
            rows.append(f'<tr><td>{esc(r[0])}</td><td>{esc(" ".join(r[1:]))}</td></tr>')
    return ('<div class="pd-spec table-wrap"><table>' + "".join(rows) + '</table></div>') if rows else ""

def build_product(p, siblings):
    k, l2, l3 = p["_page"], p["_l2"], p["_l3"]; d = PAGES[k]; pre = "../"
    desc = clean(p["descHtml"], p["id"]); spec = spec_html(p["spec"])
    plain = BeautifulSoup(desc, "html.parser").get_text(" ", strip=True)
    meta_desc = (plain[:155].rsplit(" ", 1)[0] + "…") if len(plain) > 155 else (plain or f"{p['name']} — Босстор, Пловдив.")
    crumbs = [f'<a href="{pre}index.html">Начало</a>', f'<a href="{pre}{d["file"]}">{esc(d["title"])}</a>', f'<a href="{pre}{d["file"]}#{sec_id(l2)}">{esc(lab(l2))}</a>']
    if l3: crumbs.append(f'<a href="{pre}{d["file"]}#{grp_id(l2, l3)}">{esc(lab(l3))}</a>')
    crumbs.append(f'<span aria-current="page">{esc(p["name"])}</span>')
    meta = []
    if p["mfr"]: meta.append(f'<div><span>Производител</span><span>{esc(p["mfr"])}</span></div>')
    if p["code"]: meta.append(f'<div><span>Код на продукта</span><span>{esc(p["code"])}</span></div>')
    meta.append(f'<div><span>Категория</span><span>{esc(lab(l3) if l3 else lab(l2))}</span></div>')
    if p["_img"]:
        (w, h), _ = IMGMETA[p["id"]]
        img = f'<img src="{p["_img"].replace("produkti/", "", 1)}" width="{w}" height="{h}" alt="{esc(p["name"])}" fetchpriority="high">'
    else: img = ""
    rel = [x for x in siblings if x["id"] != p["id"]][:4]
    related = ('<section class="pd-section"><h2>Още от категорията</h2><div class="related-grid">' + "".join(card(x, inside=True) for x in rel) + '</div></section>') if rel else ""
    ld = {"@context": "https://schema.org", "@type": "Product", "name": p["name"], "description": meta_desc,
          "url": f"{SITE}/{p['_file']}"}
    if p["_img"]: ld["image"] = f"{SITE}/{p['_img']}"
    if p["code"]: ld["sku"] = p["code"]
    if p["mfr"]: ld["brand"] = {"@type": "Brand", "name": p["mfr"]}
    jsonld = json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")
    body = f"""<main id="main" class="pd-wrap">
  <nav class="pd-crumb" aria-label="Пътека">{'<span aria-hidden="true">›</span>'.join(crumbs)}</nav>
  <div class="pd-top">
    <div class="pd-img">{img}</div>
    <div>
      {f'<span class="pd-brand">{esc(p["mfr"])}</span>' if p["mfr"] else ''}
      <h1 class="pd-title">{esc(p["name"])}</h1>
      <div class="pd-meta">{"".join(meta)}</div>
      <a class="pd-back" href="{pre}{d["file"]}#{grp_id(l2, l3)}">← Обратно към категорията</a>
    </div>
  </div>
  {f'<section class="pd-section"><h2>Описание</h2><div class="pd-desc">{desc}</div></section>' if desc else ''}
  {f'<section class="pd-section"><h2>Спецификация</h2>{spec}</section>' if spec else ''}
  {related}
</main>
"""
    page = (head_html((p["name"] if len(p["name"])<=62 else p["name"][:62].rsplit(" ",1)[0] + "…") + " | Босстор", meta_desc, pre, p["_file"], p["_img"], jsonld) + header_html(d["nav"], pre) + body + footer_html(pre) + "\n</body>\n</html>\n")
    open(ROOT + p["_file"], "w", encoding="utf-8").write(page)

# ───────────────────────────── index nav + sitemap ─────────────────────────────
def sync_index_nav():
    f = ROOT + "index.html"
    t = open(f, encoding="utf-8").read()
    new = re.sub(r'<nav class="main-nav"[^>]*>.*?</nav>',
                 lambda m: '<nav class="main-nav" id="main-nav" aria-label="Основна навигация">\n' + nav_html("", "") + '\n  </nav>', t, count=1, flags=re.S)
    if new != t: open(f, "w", encoding="utf-8").write(new)

def write_sitemap():
    urls = [("", "1.0")] + [(d["file"], "0.8") for d in PAGES.values()] + [("dostavka.html", "0.4"), ("poveritelnost.html", "0.3")] + [(p["_file"], "0.6") for p in P]
    x = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for u, pr in urls:
        bgu, enu = f"{SITE}/{u}", f"{SITE}/en/{u}"
        alt = (f'<xhtml:link rel="alternate" hreflang="bg" href="{bgu}"/><xhtml:link rel="alternate" hreflang="en" href="{enu}"/>'
               f'<xhtml:link rel="alternate" hreflang="x-default" href="{bgu}"/>')
        for loc in (bgu, enu):
            x.append(f"<url><loc>{loc}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority>{alt}</url>")
    x.append("</urlset>")
    open(ROOT + "sitemap.xml", "w", encoding="utf-8").write("\n".join(x) + "\n")
    open(ROOT + "robots.txt", "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")

# ───────────────────────────── legal pages ─────────────────────────────
LEGAL_DATE = "10.12.2026"
def legal_page(fname, title, desc, body):
    c = COMPANY
    page = (head_html(f"{title} | Босстор", desc, "", fname) + header_html("Информация", "")
            + f'''<main id="main" class="legal"><nav class="legal-crumb" aria-label="Пътека"><a href="index.html">Начало</a> › {title}</nav>
<h1>{title}</h1><div class="legal-date">Последна актуализация: {LEGAL_DATE}</div>{body}</main>\n'''
            + footer_html("") + "\n</body>\n</html>\n")
    open(ROOT + fname, "w", encoding="utf-8").write(page)

def build_legal():
    c = COMPANY
    tel = f'<a href="tel:+359884556690">{c["phone"]}</a>'; mail = f'<a href="mailto:{c["email"]}">{c["email"]}</a>'
    privacy = f"""
<h2>1. Администратор</h2>
<p>{c["name"]}, ЕИК {c["eik"]}, ДДС № {c["vat"]}, седалище и адрес на управление: {c["seat"]}. Тел.: {tel}, имейл: {mail}.</p>
<h2>2. Какви данни обработваме и защо</h2>
<ul>
<li><strong>Технически данни при посещение</strong> (IP адрес, дата и час, заявена страница, браузър) — записват се автоматично от уеб сървъра, за да работи и да е защитен сайтът. Основание: легитимен интерес (чл. 6, пар. 1, б. „е“ от Регламент (ЕС) 2016/679 — „GDPR“).</li>
<li><strong>Данни, които ни предоставите при контакт</strong> по телефон или имейл (имена, телефон, имейл, съдържание на запитването) — за да отговорим на запитването ви, включително за доставка. Основание: чл. 6, пар. 1, б. „б“ (стъпки по ваше искане преди сключване на договор) или б. „е“ GDPR.</li>
</ul>
<p>Сайтът е информационен каталог: няма формуляри, профили или онлайн поръчки. Не вземаме автоматизирани решения и не извършваме профилиране.</p>
<h2>3. Срок на съхранение</h2>
<p>Само за времето, необходимо за съответната цел, и за срока, изискван от закон.</p>
<h2>4. Бисквитки и външни услуги</h2>
<p>Сайтът не използва собствени бисквитки, анализ на посещаемостта или реклама. Шрифтовете се зареждат от нашия сървър. Страница „Начало“ съдържа вградени карти от Google Maps (по-долу на страницата). При зареждането им Google получава вашия IP адрес и може да постави бисквитки (<a href="https://policies.google.com/privacy" rel="noopener">политика на Google</a>).</p>
<h2>5. Получатели</h2>
<p>Не продаваме данни и не ги използваме за маркетинг. Те могат да бъдат достъпни за доставчика на хостинг на сайта и за публични органи, когато закон го изисква. Не предаваме данни извън ЕС/ЕИП, освен при зареждане на вградените карти на Google Maps.</p>
<h2>6. Вашите права</h2>
<p>Имате право на достъп, коригиране, изтриване, ограничаване на обработването, преносимост и възражение (чл. 15–21 GDPR). Пишете ни на {mail} или на адреса по-горе; отговаряме в срок до един месец. Имате право на жалба до Комисията за защита на личните данни: гр. София 1592, бул. „Проф. Цветан Лазаров“ № 2, <a href="https://www.cpdp.bg" rel="noopener">www.cpdp.bg</a>.</p>"""
    delivery = f"""
<p>{c["name"]} доставя до обект в гр. Пловдив и околността с различни категории моторни превозни средства — от бусове до камиони с кран.</p>
<p>За цена, срок и подходящ транспорт се свържете с нас: тел. {tel}, имейл {mail}.</p>
<h2>Забележка</h2>
<p>Сайтът е информационен каталог и не приема онлайн поръчки. Описанията, техническите данни и снимките на продуктите са с информативен характер и не представляват обвързваща оферта.</p>"""
    legal_page("poveritelnost.html", "Политика за поверителност", "Как БОССТОР ООД обработва лични данни — администратор, цели, срокове и права по GDPR.", privacy)
    legal_page("dostavka.html", "Доставка", "Доставка на строителни материали до обект в Пловдив и околността — БОССТОР ООД.", delivery)

def sync_index_assets():
    f = ROOT + "index.html"
    s = open(f, encoding="utf-8").read()
    n = re.sub(r"assets/base\.css\?v=[0-9a-f]+", f"assets/base.css?v={V_BASE}", s)
    n = re.sub(r"assets/site\.js\?v=[0-9a-f]+", f"assets/site.js?v={V_JS}", n)
    n = re.sub(r"(assets/brand/logo(?:-white)?\.svg|favicon\.svg|favicon\.ico|apple-touch-icon\.png)(?:\?v=[0-9a-f]+)?(?=[\"\s])", lambda m: m.group(1) + f"?v={V_LOGO}", n)
    if n != s: open(f, "w", encoding="utf-8").write(n)

def sync_index_footer():
    f = ROOT + "index.html"
    t = open(f, encoding="utf-8").read()
    foot = re.search(r"<footer>.*</footer>", footer_html(""), re.S).group(0)
    new = re.sub(r"<footer>.*?</footer>", lambda m: foot, t, count=1, flags=re.S)
    if new != t: open(f, "w", encoding="utf-8").write(new)

def main():
    os.makedirs(ROOT + "assets", exist_ok=True)
    open(ROOT + "assets/base.css", "w", encoding="utf-8").write(BASE_CSS.strip() + "\n")
    open(ROOT + "assets/catalog.css", "w", encoding="utf-8").write(CATALOG_CSS.strip() + "\n")
    open(ROOT + "assets/site.js", "w", encoding="utf-8").write(SITE_JS)
    open(ROOT+"assets/search.js","w",encoding="utf-8").write("window.BOSS_SEARCH="+json.dumps([[p["name"],p.get("mfr") or "",p.get("code") or "",p["_file"],"|".join((p.get("bc") or [])[:-1])] for p in P],ensure_ascii=False,separators=(",",":"))+";")
    prep_images(); prep_desc_images()
    counts = {k: build_catalog(k) for k in PAGES}
    for k, secs in tree.items():
        for g in secs.values():
            for items in g.values():
                for p in items: build_product(p, items)
    build_legal(); sync_index_nav(); sync_index_footer(); sync_index_assets(); write_sitemap()
    import i18n
    tr = i18n.build_all()
    i18n.write_search_en(tr)
    if tr.missing: print("EN: untranslated units:", len(tr.missing), "(run: python3 _tools/i18n.py)")
    print("catalog pages:", counts); print("product pages:", len(P))

if __name__ == "__main__":
    main()
