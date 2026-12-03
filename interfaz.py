#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import io
import json
import os
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from PIL import Image

import emociones_cnn as ec

PAGINA = r"""<!DOCTYPE html>
<html lang="es" data-tema="oceano"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MiTienda.online</title>
<style>
 :root{--c1:#0369a1;--c2:#0d9488;--pri:#0e7490;--bg:#e6f4f7;--borde:#bfe0e8;--panel:#fff;--tx:#1f2937;--gr:#6b7280;--acc:#f97316;--hov:#f1f5f9}
 [data-tema=morado]{--c1:#6d28d9;--c2:#db2777;--pri:#6d28d9;--bg:#efe7fb;--borde:#e3d8f6}
 [data-tema=bosque]{--c1:#166534;--c2:#65a30d;--pri:#15803d;--bg:#ecf6e8;--borde:#cfe5c6}
 [data-tema=atardecer]{--c1:#ea580c;--c2:#e11d48;--pri:#c2410c;--bg:#fff1e6;--borde:#f6d4bd}
 [data-tema=oscuro]{--c1:#1e1b4b;--c2:#4c1d95;--pri:#a78bfa;--bg:#0f172a;--borde:#334155;--panel:#1e293b;--tx:#e5e7eb;--gr:#94a3b8;--hov:#273449}
 *{box-sizing:border-box} body{margin:0;font-family:Segoe UI,Arial,sans-serif;background:var(--bg);color:var(--tx);min-height:100vh;display:flex;flex-direction:column}
 header{background:linear-gradient(90deg,var(--c1),var(--c2));color:#fff;display:flex;align-items:center;gap:18px;padding:12px 26px}
 .logo{font-weight:800;font-size:22px;display:flex;align-items:center;gap:8px;white-space:nowrap;cursor:pointer}
 #q{flex:1;max-width:440px;border:0;border-radius:20px;padding:9px 16px;font-size:13px;outline:none;background:#fff;color:#1f2937}
 .carro{margin-left:auto;font-weight:700;display:flex;align-items:center;gap:8px;white-space:nowrap}
 .carro span{background:#fff;color:var(--c1);border-radius:12px;padding:1px 9px;font-size:13px}
 nav{background:var(--panel);padding:0 26px;display:flex;gap:6px;font-size:14px;border-bottom:1px solid var(--borde);overflow-x:auto}
 nav a{padding:11px 12px;color:var(--tx);cursor:pointer;border-bottom:3px solid transparent;white-space:nowrap} nav a:hover{background:var(--hov)}
 nav a.on{color:var(--pri);border-bottom-color:var(--pri);font-weight:700} nav a.of{color:#e11d48;font-weight:700}
 main{flex:1;max-width:1260px;width:100%;margin:16px auto;padding:0 16px;display:grid;grid-template-columns:196px 1fr 270px;gap:14px;align-items:start}
 @media(max-width:1000px){main{grid-template-columns:1fr}}
 .panel{background:var(--panel);border-radius:14px;padding:14px;border:1px solid var(--borde);margin-bottom:12px}
 .panel h3{margin:0 0 10px;font-size:13px;color:var(--pri)}
 .esc{display:flex;align-items:center;gap:8px;margin:7px 0;font-size:12.5px;line-height:1.15} .esc small{display:block;color:var(--gr);font-size:11px}
 .temas{display:flex;gap:8px;flex-wrap:wrap} .temas button{width:26px;height:26px;border-radius:50%;border:2px solid var(--panel);box-shadow:0 0 0 1px var(--borde);cursor:pointer;padding:0}
 .temas button.on{box-shadow:0 0 0 3px var(--pri)}
 .hero{background:linear-gradient(100deg,var(--c1),var(--c2));color:#fff;border-radius:14px;padding:20px 24px;margin-bottom:12px;display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap}
 .hero h2{margin:0 0 4px;font-size:22px}.hero p{margin:0;font-size:13.5px;opacity:.92;max-width:520px}
 .btn{border:0;border-radius:22px;padding:10px 20px;font-size:14px;font-weight:700;color:#fff;cursor:pointer;background:linear-gradient(90deg,#f97316,#ef4444);white-space:nowrap}
 .btn.ver{background:linear-gradient(90deg,#16a34a,#22c55e)} .btn.sec{background:var(--panel);color:var(--pri);border:2px solid var(--pri)} .btn.peq{padding:6px 12px;font-size:12.5px}
 .btn[disabled]{opacity:.5;cursor:default}
 .barra{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:12px}
 .barra h2{margin:0 12px 0 0;font-size:20px;color:var(--pri)}
 select,.chip{border:1px solid var(--borde);background:var(--panel);color:var(--tx);border-radius:18px;padding:6px 12px;font-size:13px;cursor:pointer}
 .chip.on{background:var(--pri);color:#fff;border-color:var(--pri)}
 .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(176px,1fr));gap:12px}
 .card{background:var(--panel);border:1px solid var(--borde);border-radius:14px;padding:12px 10px 12px;text-align:center;position:relative;font-size:13px}
 .card svg.p{width:78%;height:96px;margin-top:8px} .card .n{font-weight:700;margin-top:6px} .card .pr{font-weight:800;color:#b45309} .card .pr s{color:var(--gr);font-weight:400;margin-right:6px;font-size:12px}
 .card .cat{font-size:11px;color:var(--gr)} .card .acc{display:flex;gap:6px;justify-content:center;margin-top:8px}
 .corazon{position:absolute;right:10px;top:8px;background:none;border:0;font-size:20px;cursor:pointer;color:#9ca3af;padding:0} .corazon.on{color:#e11d48}
 .badge{position:absolute;left:8px;top:8px;background:#ef4444;color:#fff;font-size:10.5px;font-weight:700;padding:2px 8px;border-radius:9px}
 .est{color:#f59e0b;letter-spacing:2px;font-size:14px;display:block;min-height:19px} .est u{text-decoration:none;color:#d1d5db}
 .tag{display:inline-block;border-radius:8px;padding:2px 9px;font-size:11px;font-weight:700;color:#fff} .tag.pos{background:#16a34a}.tag.posi{background:#f59e0b}.tag.sin{background:#ef4444}
 .vacio{text-align:center;color:var(--gr);padding:40px 10px}
 .prod{text-align:center;padding:18px 18px 24px;position:relative;min-height:380px}
 .prod .oferta{position:absolute;left:14px;top:14px;background:#ef4444;color:#fff;font-size:11px;font-weight:700;padding:3px 10px;border-radius:10px}
 .prod .envio{position:absolute;right:14px;top:14px;background:#dcfce7;color:#166534;font-size:11px;padding:3px 10px;border-radius:10px}
 .prod svg.p{width:min(300px,80%);height:auto;margin-top:28px} .prod h2{margin:6px 0 8px;font-size:26px}
 .precio{display:inline-block;border:2px solid #f59e0b;color:#b45309;font-weight:800;border-radius:16px;padding:3px 18px;background:#fffbeb}
 .burbuja{position:absolute;right:20px;top:46px;background:var(--panel);border:1px solid var(--borde);border-radius:14px;padding:9px 14px;font-size:14px;box-shadow:0 4px 14px rgba(0,0,0,.12)}
 .cam-tag{font-size:10.5px;letter-spacing:.05em;font-weight:700;margin-bottom:6px;text-align:center;color:var(--gr)} .cam-tag.on{color:#dc2626} .cam-tag i{display:inline-block;width:8px;height:8px;border-radius:50%;background:currentColor;margin-right:5px}
 #camBox{width:150px;height:112px;margin:0 auto 10px;border-radius:10px;overflow:hidden;background:#111827;display:flex;align-items:center;justify-content:center;color:#9ca3af;font-size:12px;text-align:center}
 #cam{width:100%;height:100%;object-fit:cover;transform:scaleX(-1)}
 .centrado{text-align:center} .row{display:flex;gap:6px;justify-content:center;flex-wrap:wrap}
 .paso{display:inline-block;background:var(--pri);color:#fff;border-radius:10px;padding:5px 16px;font-size:13px;font-weight:600;margin:4px 0}
 .pts{display:flex;justify-content:center;gap:5px;margin-bottom:10px} .pts b{width:9px;height:9px;border-radius:50%;background:#d1d5db} .pts b.on{background:var(--pri)}
 .reac{border:3px dashed var(--pri);border-radius:14px;padding:10px 6px;font-size:13px;color:var(--gr);text-align:center}
 .reac.ok{border:3px solid #16a34a;background:rgba(34,197,94,.12);color:var(--tx)} .reac.mal{border:3px solid #ef4444;background:rgba(239,68,68,.12)}
 .reac b{display:block;font-size:17px;color:var(--tx)} .reac small{display:block;color:var(--gr)}
 .mapa{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px}
 .fav{position:absolute;left:6px;top:-9px;background:#e11d48;color:#fff;font-size:10.5px;font-weight:700;padding:2px 9px;border-radius:9px}
 .msg{margin-top:14px;padding:12px 16px;border-radius:12px;font-size:14px;background:#fff7ed;color:#9a3412;border:1px solid #fed7aa} .msg.ok{background:#f0fdf4;color:#166534;border-color:#bbf7d0}
 .item{display:grid;grid-template-columns:1fr auto;gap:2px 8px;font-size:12.5px;padding:8px 0;border-bottom:1px solid var(--borde)}
 .qty{display:flex;align-items:center;gap:6px;margin-top:3px} .qty button{width:22px;height:22px;border-radius:50%;border:1px solid var(--borde);background:var(--panel);color:var(--tx);cursor:pointer;line-height:1;padding:0}
 .x{background:none;border:0;color:#ef4444;cursor:pointer;font-size:12px;padding:0}
 .lin{display:flex;justify-content:space-between;font-size:13px;margin:5px 0} .lin.t{font-weight:800;font-size:15px;border-top:1px solid var(--borde);padding-top:8px;margin-top:8px}
 .cup{display:flex;gap:6px;margin:10px 0} .cup input{flex:1;min-width:0;border:1px solid var(--borde);border-radius:14px;padding:6px 10px;font-size:12.5px;background:var(--panel);color:var(--tx)}
 .envio-b{height:7px;background:var(--hov);border-radius:5px;overflow:hidden;margin:4px 0 2px} .envio-b i{display:block;height:100%;background:#16a34a}
 .nota{font-size:11.5px;color:var(--gr);margin-top:10px;line-height:1.45}
 #toast{position:fixed;left:50%;bottom:64px;transform:translateX(-50%);background:#111827;color:#fff;padding:10px 20px;border-radius:22px;font-size:14px;opacity:0;pointer-events:none;transition:opacity .25s;z-index:30}
 #toast.on{opacity:1}
 #modal{position:fixed;inset:0;background:rgba(0,0,0,.5);display:none;align-items:center;justify-content:center;z-index:40}
 #modal.on{display:flex} #modal>div{background:var(--panel);border-radius:16px;padding:26px;max-width:380px;width:90%}
 footer{background:#111827;color:#e5e7eb;text-align:center;font-size:12.5px;padding:13px}
</style></head><body>
<header><div class="logo" id="logo"><svg width="26" height="26" viewBox="0 0 24 24"><path d="M6 8h12l1 12H5z" fill="#fff"/><path d="M9 8a3 3 0 0 1 6 0" fill="none" stroke="#fff" stroke-width="2"/></svg>MiTienda.online</div>
<input id="q" placeholder="Buscar tenis, gorras..." autocomplete="off">
<div class="carro">Carrito <span id="nCarro">0</span></div></header>
<nav id="nav"></nav>
<main>
 <aside><div class="panel"><h3>Escala de interés</h3><div id="escala"></div></div>
  <div class="panel"><h3>Color de la tienda</h3><div class="temas" id="temas"></div></div></aside>
 <section id="centro"></section>
 <aside id="lateral"></aside>
</main>
<footer>Envío gratis desde $999 · Devoluciones 30 días · Pago seguro (simulado)</footer>
<video id="cam" autoplay muted playsinline style="display:none"></video>
<input id="foto" type="file" accept="image/*" hidden>
<div id="toast"></div><div id="modal"><div id="modalc"></div></div>
<script>
const NIVEL_MIN_CARRITO=4, MUESTRAS=3, PAUSA_MUESTRAS=500, ENVIO_GRATIS=999, COSTO_ENVIO=99;
const CUPONES={UTP10:0.10,EMOCION15:0.15};
const COL={Feliz:"#22c55e",Sorprendido:"#a3e635",Neutral:"#facc15",Triste:"#fb923c",Enojado:"#ef4444"};
const NIV={5:["Feliz","Mucho interés"],4:["Sorprendido","Interés"],3:["Neutral","Posible interés"],2:["Triste","Bajo interés"],1:["Enojado","Nada de interés"]};
const TXT={Feliz:"Mucho interés",Sorprendido:"Interés",Neutral:"Posible interés",Triste:"Bajo interés",Enojado:"Nada de interés"};
const CATS=["Inicio","Calzado","Playeras","Gorras","Pantalones","Accesorios","Ofertas"];
const TEMAS={oceano:["#0369a1","#0d9488"],morado:["#6d28d9","#db2777"],bosque:["#166534","#65a30d"],atardecer:["#ea580c","#e11d48"],oscuro:["#1e1b4b","#4c1d95"]};
const S=(v,x)=>`<svg class="p" viewBox="${v}">${x}</svg>`;
const PRODUCTOS=[
 {id:"tenis",nombre:"Tenis",cat:"Calzado",precio:1299,antes:1599,dest:1,svg:S("0 0 200 150",`<path d="M18 108V68q0-10 12-12l30-6q14 30 50 32 40 2 65 18 10 5 8 18v10H18z" fill="#f97316" stroke="#374151" stroke-width="3" stroke-linejoin="round"/><rect x="16" y="112" width="170" height="18" rx="9" fill="#fff" stroke="#374151" stroke-width="3"/><path d="M62 52l10 8M76 58l9 8M91 64l8 7" stroke="#fff" stroke-width="4" stroke-linecap="round"/>`)},
 {id:"botas",nombre:"Botas",cat:"Calzado",precio:1499,svg:S("0 0 200 150",`<path d="M70 12h46v58q0 10 14 16l40 16q10 5 10 16v10H56V12z" fill="#92400e" stroke="#451a03" stroke-width="3" stroke-linejoin="round"/><rect x="52" y="116" width="134" height="16" rx="7" fill="#1f2937"/><path d="M70 30h46M70 44h46M70 58h46" stroke="#fde68a" stroke-width="4" stroke-linecap="round"/>`)},
 {id:"sandalias",nombre:"Sandalias",cat:"Calzado",precio:399,svg:S("0 0 200 150",`<path d="M30 105q0-22 30-26l90-8q34-2 36 20 0 18-30 22l-90 10q-36 2-36-18z" fill="#d97706" stroke="#78350f" stroke-width="3"/><path d="M70 84q30-30 60-10" stroke="#7c2d12" stroke-width="10" fill="none" stroke-linecap="round"/><path d="M60 100q36-26 78-4" stroke="#7c2d12" stroke-width="10" fill="none" stroke-linecap="round"/>`)},
 {id:"playera",nombre:"Playera",cat:"Playeras",precio:299,antes:399,dest:1,svg:S("0 0 200 160",`<path d="M62 14l24-8q14 20 28 0l24 8 40 32-20 26-18-12v84H60V60L42 72 22 46z" fill="#14b8a6" stroke="#0f766e" stroke-width="3" stroke-linejoin="round"/><path d="M100 62l7 15 16 2-12 11 3 16-14-8-14 8 3-16-12-11 16-2z" fill="#facc15" stroke="#a16207" stroke-width="2"/>`)},
 {id:"sudadera",nombre:"Sudadera",cat:"Playeras",precio:699,svg:S("0 0 200 160",`<path d="M72 14q28 22 56 0l44 24 8 82-26 6-4-46v68H74V80l-4 46-26-6 8-82z" fill="#7c3aed" stroke="#4c1d95" stroke-width="3" stroke-linejoin="round"/><path d="M80 16q20 32 40 0" fill="none" stroke="#4c1d95" stroke-width="3"/><path d="M94 38v26M106 38v26" stroke="#ddd6fe" stroke-width="4" stroke-linecap="round"/><path d="M80 118h40l-6-22H86z" fill="#6d28d9" stroke="#4c1d95" stroke-width="2.5" stroke-linejoin="round"/>`)},
 {id:"camisa",nombre:"Camisa",cat:"Playeras",precio:449,svg:S("0 0 200 160",`<path d="M64 14l24-6 12 18 12-18 24 6 38 26-16 26-18-10v86H60V56L42 66 24 40z" fill="#60a5fa" stroke="#1d4ed8" stroke-width="3" stroke-linejoin="round"/><path d="M88 8l12 40 12-40" fill="#dbeafe" stroke="#1d4ed8" stroke-width="3" stroke-linejoin="round"/><circle cx="100" cy="68" r="2.5" fill="#1d4ed8"/><circle cx="100" cy="88" r="2.5" fill="#1d4ed8"/><circle cx="100" cy="108" r="2.5" fill="#1d4ed8"/>`)},
 {id:"gorra",nombre:"Gorra",cat:"Gorras",precio:349,dest:1,svg:S("0 0 200 150",`<path d="M40 100q0-62 60-62t60 62z" fill="#ef4444" stroke="#7f1d1d" stroke-width="3"/><path d="M28 100q70-12 164 12 0 14-92 8-52-4-72-20z" fill="#b91c1c" stroke="#7f1d1d" stroke-width="3" stroke-linejoin="round"/><circle cx="100" cy="38" r="6" fill="#b91c1c"/>`)},
 {id:"gorro",nombre:"Gorro",cat:"Gorras",precio:199,antes:249,svg:S("0 0 200 150",`<path d="M42 104q0-70 58-70t58 70z" fill="#f43f5e" stroke="#9f1239" stroke-width="3"/><rect x="36" y="100" width="128" height="26" rx="8" fill="#be123c" stroke="#9f1239" stroke-width="3"/><circle cx="100" cy="30" r="13" fill="#fecdd3" stroke="#9f1239" stroke-width="3"/><path d="M62 100q4-40 20-56M100 100V40M138 100q-4-40-20-56" stroke="#9f1239" stroke-width="2" fill="none" opacity=".5"/>`)},
 {id:"pantalon",nombre:"Pantalón",cat:"Pantalones",precio:799,dest:1,svg:S("0 0 200 160",`<path d="M58 10h84l10 142h-44l-8-82-8 82H48z" fill="#2563eb" stroke="#1e3a8a" stroke-width="3" stroke-linejoin="round"/><path d="M58 24h84M100 24v46" stroke="#facc15" stroke-width="3" stroke-dasharray="5 4"/>`)},
 {id:"shorts",nombre:"Shorts",cat:"Pantalones",precio:349,antes:449,svg:S("0 0 200 150",`<path d="M52 24h96l14 84h-52l-10-40-10 40H38z" fill="#0ea5e9" stroke="#075985" stroke-width="3" stroke-linejoin="round"/><path d="M52 38h96" stroke="#e0f2fe" stroke-width="4"/><path d="M100 24v28" stroke="#e0f2fe" stroke-width="3" stroke-dasharray="4 3"/>`)},
 {id:"mochila",nombre:"Mochila",cat:"Accesorios",precio:599,antes:799,svg:S("0 0 200 160",`<path d="M80 22q0-14 20-14t20 14" fill="none" stroke="#7f1d1d" stroke-width="6"/><rect x="48" y="24" width="104" height="124" rx="34" fill="#ef4444" stroke="#7f1d1d" stroke-width="3"/><rect x="66" y="88" width="68" height="46" rx="12" fill="#dc2626" stroke="#7f1d1d" stroke-width="3"/><path d="M78 100h44" stroke="#fecaca" stroke-width="4" stroke-linecap="round"/><path d="M62 52q38 16 76 0" fill="none" stroke="#7f1d1d" stroke-width="3"/>`)},
 {id:"lentes",nombre:"Lentes",cat:"Accesorios",precio:249,svg:S("0 0 200 120",`<circle cx="56" cy="64" r="34" fill="#1f2937" stroke="#111827" stroke-width="5"/><circle cx="144" cy="64" r="34" fill="#1f2937" stroke="#111827" stroke-width="5"/><path d="M90 60q10-10 20 0" stroke="#111827" stroke-width="5" fill="none"/><path d="M22 58L6 40M178 58l16-18" stroke="#111827" stroke-width="5" stroke-linecap="round"/><path d="M40 50q10-10 22-6M128 50q10-10 22-6" stroke="#9ca3af" stroke-width="4" fill="none" stroke-linecap="round"/>`)}];
const PID=Object.fromEntries(PRODUCTOS.map(p=>[p.id,p]));
function cara(e,t=34){const c=COL[e]||"#ddd";let o="",m="";
 if(e=="Feliz"){o='<path d="M13 17q3-4 6 0M29 17q3-4 6 0" stroke="#374151" stroke-width="2.5" fill="none" stroke-linecap="round"/>';m='<path d="M13 27q11 12 22 0z" fill="#fff" stroke="#374151" stroke-width="2"/>'}
 else if(e=="Sorprendido"){o='<circle cx="16" cy="18" r="4" fill="#fff" stroke="#374151" stroke-width="2"/><circle cx="32" cy="18" r="4" fill="#fff" stroke="#374151" stroke-width="2"/><circle cx="16" cy="18" r="1.6" fill="#374151"/><circle cx="32" cy="18" r="1.6" fill="#374151"/>';m='<ellipse cx="24" cy="34" rx="4" ry="5.5" fill="#374151"/>'}
 else if(e=="Neutral"){o='<circle cx="16" cy="19" r="2.6" fill="#374151"/><circle cx="32" cy="19" r="2.6" fill="#374151"/>';m='<path d="M16 32h16" stroke="#374151" stroke-width="2.5" stroke-linecap="round"/>'}
 else if(e=="Triste"){o='<circle cx="16" cy="19" r="2.6" fill="#374151"/><circle cx="32" cy="19" r="2.6" fill="#374151"/><path d="M13 13l7 2M35 13l-7 2" stroke="#374151" stroke-width="2" stroke-linecap="round"/><path d="M33 24q2 5 0 6q-2-1 0-6z" fill="#60a5fa"/>';m='<path d="M16 35q8-7 16 0" stroke="#374151" stroke-width="2.5" fill="none" stroke-linecap="round"/>'}
 else{o='<circle cx="16" cy="20" r="2.6" fill="#374151"/><circle cx="32" cy="20" r="2.6" fill="#374151"/><path d="M11 12l9 4M37 12l-9 4" stroke="#374151" stroke-width="3" stroke-linecap="round"/>';m='<path d="M16 35q8-6 16 0" stroke="#374151" stroke-width="2.5" fill="none" stroke-linecap="round"/>'}
 return `<svg width="${t}" height="${t}" viewBox="0 0 48 48"><circle cx="24" cy="24" r="22" fill="${c}" stroke="#374151" stroke-width="2"/>${o}${m}</svg>`}
const estrellas=n=>n?`<span class="est">${"★".repeat(n)}<u>${"★".repeat(5-n)}</u></span>`:`<span class="est"></span>`;
const $=id=>document.getElementById(id), $c=$("centro"), $l=$("lateral"), $cam=$("cam");
const dinero=n=>"$"+Math.round(n).toLocaleString("es-MX")+" MXN";
const dormir=ms=>new Promise(r=>setTimeout(r,ms));
// ---- estado (se guarda lo importante en el navegador)
const st={cat:"Inicio",q:"",orden:"rel",soloInteres:false,soloFav:false,vista:"catalogo",modo:null,
 interes:{},fav:[],carrito:{},cupon:null,tema:"oceano",reac:null,actual:null,paso:0,total:0,ultima:[]};
let blobFoto=null, esperaFoto=null, stream=null, corriendo=false;
function guardar(){try{localStorage.setItem("mitienda",JSON.stringify({interes:st.interes,fav:st.fav,carrito:st.carrito,cupon:st.cupon,tema:st.tema}))}catch(e){}}
function cargar(){try{const d=JSON.parse(localStorage.getItem("mitienda")||"{}");Object.assign(st,{interes:d.interes||{},fav:d.fav||[],carrito:d.carrito||{},cupon:d.cupon||null,tema:d.tema||"oceano"})}catch(e){}}
function toast(t){const e=$("toast");e.textContent=t;e.className="on";clearTimeout(toast.h);toast.h=setTimeout(()=>e.className="",2300)}
// ---- escala y temas
$("escala").innerHTML=[5,4,3,2,1].map(n=>`<div class="esc">${cara(NIV[n][0],30)}<div>${n} · ${NIV[n][0]}<small>${NIV[n][1]}</small></div></div>`).join("");
function pintarTemas(){document.documentElement.dataset.tema=st.tema;
 $("temas").innerHTML=Object.entries(TEMAS).map(([k,[a,b]])=>`<button title="${k}" data-tema="${k}" class="${k==st.tema?"on":""}" style="background:linear-gradient(135deg,${a},${b})"></button>`).join("")}
$("temas").onclick=e=>{const b=e.target.closest("[data-tema]");if(b){st.tema=b.dataset.tema;guardar();pintarTemas()}};
// ---- navegación
function pintarNav(){$("nav").innerHTML=CATS.map(c=>`<a data-cat="${c}" class="${c==st.cat?"on":""} ${c=="Ofertas"?"of":""}">${c}</a>`).join("")}
$("nav").onclick=e=>{const a=e.target.closest("[data-cat]");if(a&&!corriendo){st.cat=a.dataset.cat;st.vista="catalogo";pintarNav();render()}};
$("logo").onclick=()=>{if(!corriendo){st.cat="Inicio";st.q="";$("q").value="";st.vista="catalogo";pintarNav();render()}};
$("q").oninput=e=>{if(corriendo)return;st.q=e.target.value;st.vista="catalogo";render()};
// ---- catálogo
function visibles(){
 let l=PRODUCTOS.filter(p=>st.cat=="Inicio"||(st.cat=="Ofertas"?!!p.antes:p.cat==st.cat));
 const q=st.q.trim().toLowerCase(); if(q)l=PRODUCTOS.filter(p=>(p.nombre+" "+p.cat).toLowerCase().includes(q));
 if(st.soloInteres)l=l.filter(p=>(st.interes[p.id]||0)>=NIVEL_MIN_CARRITO);
 if(st.soloFav)l=l.filter(p=>st.fav.includes(p.id));
 const o=st.orden; if(o=="menor")l=[...l].sort((a,b)=>a.precio-b.precio); if(o=="mayor")l=[...l].sort((a,b)=>b.precio-a.precio);
 if(o=="interes")l=[...l].sort((a,b)=>(st.interes[b.id]||0)-(st.interes[a.id]||0));
 return l}
function listaAnalisis(){return st.cat=="Inicio"?PRODUCTOS.filter(p=>p.dest):(st.cat=="Ofertas"?PRODUCTOS.filter(p=>p.antes):PRODUCTOS.filter(p=>p.cat==st.cat))}
function tarjeta(p){const n=st.interes[p.id];
 return `<div class="card">${p.antes?'<span class="badge">OFERTA</span>':""}<button class="corazon ${st.fav.includes(p.id)?"on":""}" data-a="fav" data-id="${p.id}" title="Favorito">${st.fav.includes(p.id)?"♥":"♡"}</button>
 ${p.svg}<div class="n">${p.nombre}</div><div class="cat">${p.cat}</div><div class="pr">${p.antes?`<s>${dinero(p.antes)}</s>`:""}${dinero(p.precio)}</div>${estrellas(n)}
 <div class="acc"><button class="btn sec peq" data-a="analizar" data-id="${p.id}">Analizar</button><button class="btn peq" data-a="agregar" data-id="${p.id}">Agregar</button></div></div>`}
function catalogo(){
 const l=visibles(), lista=listaAnalisis(), titulo=st.q?`Resultados para «${st.q}»`:(st.cat=="Inicio"?"Todos los productos":st.cat);
 const hero=st.cat=="Inicio"&&!st.q?`<div class="hero"><div><h2>Descubre qué productos te gustan</h2><p>La cámara estima tu reacción con una red neuronal convolucional y la convierte en un nivel de interés del 1 al 5. Después puedes enviar al carrito lo que más te gustó.</p></div><button class="btn" data-a="categoria">Analizar productos destacados (${lista.length})</button></div>`:"";
 $c.innerHTML=hero+`<div class="barra"><h2>${titulo}</h2>
  ${st.cat!="Inicio"&&!st.q?`<button class="btn peq" data-a="categoria">Analizar ${st.cat} (${lista.length})</button>`:""}
  <span style="margin-left:auto"></span>
  <button class="chip ${st.soloInteres?"on":""}" data-a="fInteres">★ Interés alto</button><button class="chip ${st.soloFav?"on":""}" data-a="fFav">♥ Favoritos</button>
  <select id="orden"><option value="rel">Ordenar: relevancia</option><option value="menor">Menor precio</option><option value="mayor">Mayor precio</option><option value="interes">Mayor interés</option></select></div>
  ${l.length?`<div class="grid">${l.map(tarjeta).join("")}</div>`:'<div class="vacio panel">No hay productos con esos filtros.</div>'}`;
 $("orden").value=st.orden}
// ---- lateral: cámara + reacción + carrito
function pintarCamara(){
 const modo=st.modo;
 let cont;

 if(!modo){
  cont=`
   <div class="cam-tag">
    <i></i>CÁMARA APAGADA
   </div>
   <div id="camBox">
    Activa la cámara o usa una foto
   </div>
   <div class="row">
    <button class="btn peq" data-a="activar">
     Activar cámara
    </button>
    <button class="btn sec peq" data-a="usarfoto">
     Usar foto
    </button>
   </div>`;
 }

 else if(modo=="camara"){
  cont=`
   <div class="cam-tag on">
    <i></i>CÁMARA ACTIVA
   </div>

   <select id="selCamara"
    style="width:100%;margin-bottom:10px">
    <option value="">Seleccionar cámara...</option>
   </select>

   <div id="camBox"></div>

   <div class="row">
    <button class="btn sec peq" data-a="apagar">
     Apagar
    </button>
   </div>`;
 }

 else{
  cont=`
   <div class="cam-tag">MODO FOTO</div>

   <div id="camBox">
    ${blobFoto?
     `<img style="width:100%;height:100%;object-fit:cover"
      src="${blobFoto.url}">`
     :"Sin foto"}
   </div>

   <div class="row">
    <button class="btn peq" data-a="elegirfoto">
     ${blobFoto?"Cambiar foto":"Elegir foto"}
    </button>
    <button class="btn sec peq" data-a="apagar">
     Salir
    </button>
   </div>`;
 }

 let extra="";

 if(st.vista=="analisis"){
  const pts=Array.from(
   {length:st.total},
   (_,i)=>`<b class="${i<=st.paso?"on":""}"></b>`
  ).join("");

  const r=st.reac;

  let rc=!r||r.estado?
   `<div class="reac">
    <b>Analizando…</b>
    ${r?r.estado:"Mira el producto"}
   </div>`:
   `<div class="reac ${
    r.nivel>=NIVEL_MIN_CARRITO?"ok":
    (r.nivel<=2?"mal":"")
   }">
    ${cara(r.etiqueta,46)}
    <b>${r.etiqueta}</b>
    <small>${TXT[r.etiqueta]}</small>
    ${estrellas(r.nivel)}
   </div>`;

  extra=`
   <div class="centrado">
    <div class="paso">
     Producto ${st.paso+1} de ${st.total}
    </div>
   </div>
   <div class="pts">${pts}</div>
   ${rc}`;
 }

 return `<div class="panel">${cont}${extra}</div>`;
}

function totales(){const items=Object.entries(st.carrito).filter(([id,q])=>q>0&&PID[id]);
 const sub=items.reduce((a,[id,q])=>a+PID[id].precio*q,0), pct=st.cupon?CUPONES[st.cupon]||0:0, desc=sub*pct;
 const envio=!items.length?0:(sub-desc>=ENVIO_GRATIS?0:COSTO_ENVIO); return {items,sub,desc,envio,total:sub-desc+envio,n:items.reduce((a,[,q])=>a+q,0)}}
function pintarCarrito(){const t=totales(); $("nCarro").textContent=t.n;
 const falta=Math.max(0,ENVIO_GRATIS-(t.sub-t.desc));
 const lista=t.items.length?t.items.map(([id,q])=>{const p=PID[id];return `<div class="item"><div><b>${p.nombre}</b><div class="qty"><button data-a="menos" data-id="${id}">−</button>${q}<button data-a="mas" data-id="${id}">+</button></div></div><div style="text-align:right">${dinero(p.precio*q)}<br><button class="x" data-a="quitar" data-id="${id}">Quitar</button></div></div>`}).join(""):'<p class="nota">Tu carrito está vacío.</p>';
 const resumen=t.items.length?`<div class="envio-b"><i style="width:${Math.min(100,(t.sub-t.desc)/ENVIO_GRATIS*100)}%"></i></div><div class="nota" style="margin:2px 0 8px">${falta?`Te faltan ${dinero(falta)} para envío gratis`:"¡Tienes envío gratis!"}</div>
  <div class="cup"><input id="cup" placeholder="Cupón (UTP10)" value="${st.cupon||""}"><button class="btn sec peq" data-a="cupon">Aplicar</button></div>
  <div class="lin"><span>Subtotal</span><span>${dinero(t.sub)}</span></div>${t.desc?`<div class="lin"><span>Descuento (${st.cupon})</span><span>−${dinero(t.desc)}</span></div>`:""}
  <div class="lin"><span>Envío</span><span>${t.envio?dinero(t.envio):"Gratis"}</span></div><div class="lin t"><span>Total</span><span>${dinero(t.total)}</span></div>
  <div class="row" style="margin-top:10px"><button class="btn ver" data-a="comprar">Finalizar compra</button><button class="btn sec peq" data-a="vaciar">Vaciar</button></div>`:"";
 return `<div class="panel"><h3>🛒 Tu carrito</h3>${lista}${resumen}</div>`}
function lateral(){$l.innerHTML=pintarCamara()+pintarCarrito()+`<p class="nota">Resultado orientativo: el modelo se entrenó con pocas imágenes y puede equivocarse.</p>`;
 const box=$("camBox"); if(box&&st.modo=="camara"){$cam.style.display="block";box.appendChild($cam)}}
// ---- pantallas de análisis y mapa
function pantallaAnalisis(){const p=st.actual,r=st.reac;
 $c.innerHTML=`<div class="panel prod"><span class="oferta">${p.antes?"OFERTA":p.cat.toUpperCase()}</span><span class="envio">Envío gratis</span>
 ${r&&!r.estado?`<div class="burbuja">Emoción: ${r.etiqueta} | Interés: ${r.nivel} de 5</div>`:""}${p.svg}<h2>${p.nombre}</h2><div class="precio">${dinero(p.precio)}</div></div>`}
function mapa(){const l=st.ultima, mejor=Math.max(...l.map(p=>st.interes[p.id])), fav=l.find(p=>st.interes[p.id]==mejor).id;
 const tag=n=>n>=NIVEL_MIN_CARRITO?'<span class="tag pos">✓ Positivo</span>':(n==3?'<span class="tag posi">Posible</span>':'<span class="tag sin">Sin interés</span>');
 $c.innerHTML=`<div class="barra"><h2>Tu mapa de interés</h2><span class="nota" style="margin:0">Positivo = ${NIVEL_MIN_CARRITO} o 5 estrellas</span></div>
 <div class="mapa">${l.map(p=>`<div class="card">${p.id==fav?'<span class="fav">★ Tu favorito</span>':""}${p.svg}<div class="n">${p.nombre}</div><div class="pr">${dinero(p.precio)}</div>${estrellas(st.interes[p.id])}<div>${tag(st.interes[p.id])}</div></div>`).join("")}</div>
 <div class="row" style="justify-content:flex-start;margin-top:16px"><button class="btn" data-a="enviar">🛒 Enviar al carrito lo que te gustó</button><button class="btn sec" data-a="repetir">Repetir análisis</button><button class="btn sec" data-a="volver">Volver a la tienda</button></div><div id="aviso"></div>`}
function render(){ if(st.vista=="catalogo")catalogo(); else if(st.vista=="mapa")mapa(); else pantallaAnalisis(); lateral()}
// ---- cámara / foto
async function activarCamara(deviceId=null){

 try{

  // Consultar las cámaras disponibles
  let dispositivos =
   await navigator.mediaDevices.enumerateDevices();

  let camaras = dispositivos.filter(
   d => d.kind === "videoinput"
  );

  // Solicitar permiso para mostrar los nombres
  if(!camaras.length || !camaras.some(d => d.label)){

   const permiso =
    await navigator.mediaDevices.getUserMedia({
     video:true
    });

   permiso.getTracks().forEach(t => t.stop());

   dispositivos =
    await navigator.mediaDevices.enumerateDevices();

   camaras = dispositivos.filter(
    d => d.kind === "videoinput"
   );
  }

  if(!camaras.length){
   toast("No se encontraron cámaras.");
   return;
  }

  // Seleccionar la cámara
  let seleccion = deviceId;

  if(!seleccion){

   // Buscar primero la cámara integrada
   const integrada = camaras.find(d =>
    /integrated|webcam|hd camera/i.test(d.label) &&
    !/redmi|virtual|phone/i.test(d.label)
   );

   if(integrada){
    seleccion = integrada.deviceId;
   }
   else{
    // Si no se identifica una integrada,
    // utilizar la primera cámara disponible
    seleccion = camaras[0].deviceId;
   }
  }

  // Cerrar la cámara anterior
  if(stream){
   stream.getTracks().forEach(t => t.stop());
   stream = null;
  }

  // Abrir la cámara seleccionada
  stream = await navigator.mediaDevices.getUserMedia({

   video:{
    deviceId:{exact:seleccion},
    width:{ideal:640},
    height:{ideal:480}
   }

  });

  $cam.srcObject = stream;

  await $cam.play();

  st.modo = "camara";

  // Actualizar la interfaz
  lateral();

  // Mostrar las cámaras en el selector
  const selector = $("selCamara");

  if(selector){

   selector.innerHTML = camaras.map((d,i)=>{

    const nombre = d.label || "Cámara " + (i+1);

    return `
     <option value="${d.deviceId}">
      ${nombre}
     </option>
    `;

   }).join("");

   selector.value = seleccion;

   // Cambiar de cámara cuando el usuario seleccione otra
   selector.onchange = function(){

    activarCamara(this.value);

   };
  }

  toast("Cámara seleccionada correctamente.");

 }catch(e){

  console.log("Error de cámara:",e);

  toast("No se pudo abrir la cámara. Revisa los permisos.");

 }

}
function apagar(){if(stream)stream.getTracks().forEach(t=>t.stop());stream=null;$cam.style.display="none";document.body.appendChild($cam);st.modo=null;blobFoto=null;lateral()}
$("foto").onchange=e=>{const f=e.target.files[0];if(!f)return;blobFoto={blob:f,url:URL.createObjectURL(f)};$("foto").value="";st.modo="foto";lateral();if(esperaFoto){esperaFoto();esperaFoto=null}};
function capturar(){return new Promise(res=>{
 if(st.modo=="foto"){res(blobFoto?blobFoto.blob:null);return}
 if(!$cam.videoWidth){res(null);return}
 const c=document.createElement("canvas");c.width=$cam.videoWidth;c.height=$cam.videoHeight;c.getContext("2d").drawImage($cam,0,0);c.toBlob(res,"image/jpeg",.85)})}
async function clasificar(blob){try{const r=await fetch("/predecir",{method:"POST",body:blob});const j=await r.json();return j.error?null:j}catch(e){return null}}
async function analizarUno(p){
 st.actual=p;st.reac=null;pantallaAnalisis();lateral();
 if(st.modo=="foto"&&!blobFoto){st.reac={estado:"Elige una foto con el botón"};lateral();await new Promise(ok=>esperaFoto=ok)}
 if(st.modo=="camara")await dormir(1300);
 st.reac={estado:"Leyendo expresión"};lateral();
// Guardar las predicciones
const predicciones = [];

for(let i=0;i<MUESTRAS;i++){

 const b = await capturar();

 const j = b ? await clasificar(b) : null;

 if(j && j.etiqueta){
  predicciones.push(j);
 }

 await dormir(PAUSA_MUESTRAS);
}

// Contar las emociones detectadas
const conteo = {};
const confianzaTotal = {};

predicciones.forEach(j=>{

 const emocion = j.etiqueta;

 if(!conteo[emocion]){
  conteo[emocion] = 0;
  confianzaTotal[emocion] = 0;
 }

 conteo[emocion]++;

 confianzaTotal[emocion] +=
  Number(j.confianza) || 0;

});

// Determinar la emoción más frecuente
let etiqueta = "Neutral";
let mayor = -1;
let mayorConfianza = -1;

Object.keys(conteo).forEach(emocion=>{

 const cantidad = conteo[emocion];
 const confianza = confianzaTotal[emocion];

 if(
  cantidad > mayor ||
  (cantidad == mayor && confianza > mayorConfianza)
 ){

  mayor = cantidad;
  mayorConfianza = confianza;
  etiqueta = emocion;

 }

});

// Convertir la emoción a nivel de interés
const nivelesEmocion = {
 Feliz:5,
 Sorprendido:4,
 Neutral:3,
 Triste:2,
 Enojado:1
};

const nivel = nivelesEmocion[etiqueta] || 3;

// Guardar resultado
st.interes[p.id] = nivel;

guardar();

st.reac = {
 etiqueta:etiqueta,
 nivel:nivel
};
 st.interes[p.id]=nivel;guardar();st.reac={etiqueta:NIV[nivel][0],nivel};pantallaAnalisis();lateral();await dormir(2200)}
async function correr(lista){
 if(corriendo)return; if(!st.modo){toast("Primero activa la cámara o elige «Usar foto»");return}
 corriendo=true;st.vista="analisis";st.total=lista.length;
 for(let i=0;i<lista.length;i++){st.paso=i;await analizarUno(lista[i])}
 corriendo=false;st.reac=null;st.ultima=lista;
 if(lista.length==1){st.vista="catalogo";render();toast(`${lista[0].nombre}: interés ${st.interes[lista[0].id]} de 5`)}else{st.vista="mapa";render()}}
// ---- carrito
function agregar(id,n=1){st.carrito[id]=(st.carrito[id]||0)+n;if(st.carrito[id]<=0)delete st.carrito[id];guardar()}
function compra(){const t=totales(); if(!t.items.length)return;
 const num="MT-"+Math.floor(100000+Math.random()*900000);
 $("modalc").innerHTML=`<h2 style="margin:0 0 6px;color:var(--pri)">¡Pedido confirmado!</h2><p class="nota" style="margin:0 0 10px">Pedido ${num} (simulación: no se realizó ningún cobro).</p>
 ${t.items.map(([id,q])=>`<div class="lin"><span>${q} × ${PID[id].nombre}</span><span>${dinero(PID[id].precio*q)}</span></div>`).join("")}<div class="lin t"><span>Total</span><span>${dinero(t.total)}</span></div>
 <div class="row" style="margin-top:14px"><button class="btn" id="cerrar">Seguir comprando</button></div>`;
 $("modal").className="on";$("cerrar").onclick=()=>{$("modal").className="";st.carrito={};st.cupon=null;guardar();render()}}
// ---- eventos
document.addEventListener("click",e=>{const b=e.target.closest("[data-a]");if(!b)return;const a=b.dataset.a,id=b.dataset.id;
 if(corriendo&&!["activar","usarfoto","elegirfoto","apagar"].includes(a))return;
 if(a=="fav"){st.fav=st.fav.includes(id)?st.fav.filter(x=>x!=id):[...st.fav,id];guardar();render()}
 else if(a=="agregar"){agregar(id);toast(PID[id].nombre+" agregado al carrito");lateral()}
 else if(a=="analizar")correr([PID[id]]); else if(a=="categoria")correr(listaAnalisis());
 else if(a=="fInteres"){st.soloInteres=!st.soloInteres;render()} else if(a=="fFav"){st.soloFav=!st.soloFav;render()}
 else if(a=="activar")activarCamara(); else if(a=="usarfoto"||a=="elegirfoto")$("foto").click(); else if(a=="apagar")apagar();
 else if(a=="mas"){agregar(id);lateral()} else if(a=="menos"){agregar(id,-1);lateral()} else if(a=="quitar"){delete st.carrito[id];guardar();lateral()}
 else if(a=="vaciar"){st.carrito={};st.cupon=null;guardar();lateral()}
 else if(a=="cupon"){const c=($("cup").value||"").trim().toUpperCase();if(CUPONES[c]){st.cupon=c;toast("Cupón "+c+" aplicado");}else{st.cupon=null;toast("Cupón no válido")}guardar();lateral()}
 else if(a=="comprar")compra();
 else if(a=="enviar"){const ok=st.ultima.filter(p=>st.interes[p.id]>=NIVEL_MIN_CARRITO);ok.forEach(p=>{if(!st.carrito[p.id])agregar(p.id)});lateral();
  $("aviso").innerHTML=ok.length?`<div class="msg ok">¡Productos enviados al carrito! Se agregaron los que alcanzaron interés ${NIVEL_MIN_CARRITO} o más.</div>`:`<div class="msg">Ningún producto alcanzó el interés mínimo (${NIVEL_MIN_CARRITO}), así que no se agregó nada.</div>`}
 else if(a=="repetir")correr(st.ultima); else if(a=="volver"){st.vista="catalogo";render()}});
document.addEventListener("change",e=>{if(e.target.id=="orden"){st.orden=e.target.value;render()}});
cargar();pintarTemas();pintarNav();render();
</script></body></html>
"""


def crear_manejador(modelo):
    class Manejador(BaseHTTPRequestHandler):
        def _enviar(self, codigo, tipo, datos):
            self.send_response(codigo)
            self.send_header('Content-Type', tipo)
            self.send_header('Content-Length', str(len(datos)))
            self.end_headers()
            self.wfile.write(datos)

        def do_GET(self):
            if self.path in ('/', '/index.html'):
                self._enviar(200, 'text/html; charset=utf-8', PAGINA.encode('utf-8'))
            else:
                self._enviar(404, 'text/plain', b'No encontrado')

        def do_POST(self):
            if self.path != '/predecir':
                return self._enviar(404, 'text/plain', b'No encontrado')
            try:
                n = int(self.headers.get('Content-Length', 0))
                img = Image.open(io.BytesIO(self.rfile.read(n)))
                etiqueta, conf, p = ec.clasificar(modelo, img)
                datos = {'etiqueta': etiqueta, 'confianza': conf,
                         'probabilidades': [float(v) for v in p],
                         'interes': ec.INTERES[etiqueta],
                         'negativo': etiqueta in ('Triste', 'Enojado')}
                self._enviar(200, 'application/json', json.dumps(datos).encode())
            except Exception as e:
                self._enviar(400, 'application/json', json.dumps({'error': str(e)}).encode())

        def log_message(self, *a):   # sin ruido en la terminal
            pass
    return Manejador


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--modelo', default=os.path.join('resultados', ec.MODELO))
    ap.add_argument('--puerto', type=int, default=8000)
    ap.add_argument('--sin-navegador', action='store_true')
    a = ap.parse_args()
    if not os.path.exists(a.modelo):
        raise SystemExit('No se encontró %s. Primero ejecuta: python emociones_cnn.py entrenar --zip ...' % a.modelo)
    modelo = ec.CNN.cargar(a.modelo)
    srv = ThreadingHTTPServer(('127.0.0.1', a.puerto), crear_manejador(modelo))
    url = 'http://localhost:%d' % a.puerto
    print('Interfaz lista en %s  (Ctrl + C para cerrar)' % url)
    if not a.sin_navegador:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print('\nCerrado.')


if __name__ == '__main__':
    main()
