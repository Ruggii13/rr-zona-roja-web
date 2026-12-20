"""Descarga la vista pública del canal (t.me/s/RRZonaRoja) a pronosticos/canal.json + imágenes.

Uso: python scripts/tg_canal.py [canal]
Solo biblioteca estándar. Guarda cada post: id, fecha (ISO), texto y fotos (rutas locales).
"""
import hashlib, html, json, os, re, sys, time, urllib.request

CANAL = sys.argv[1] if len(sys.argv) > 1 else "RRZonaRoja"
OUT = "pronosticos"
IMG = os.path.join(OUT, "img")
os.makedirs(IMG, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (rr-zona-roja-web)"}

def get(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return r.read()
        except Exception as e:
            print("reintento", url, e); time.sleep(2 + 3 * i)
    raise SystemExit("no se pudo descargar " + url)

def texto(frag):
    frag = re.sub(r"<br\s*/?>", "\n", frag)
    frag = re.sub(r"<[^>]+>", "", frag)
    return html.unescape(frag).strip()

ruta = os.path.join(OUT, "canal.json")
previo = {p["id"]: p for p in json.load(open(ruta, encoding="utf-8"))} if os.path.exists(ruta) else {}
hashes = {}
for p in previo.values():
    for f in p.get("fotos", []):
        if os.path.exists(f):
            hashes[hashlib.sha1(open(f, "rb").read()).hexdigest()] = f

posts = dict(previo)
before = None
while True:
    url = f"https://t.me/s/{CANAL}" + (f"?before={before}" if before else "")
    page = get(url).decode("utf-8", "replace")
    ids = []
    for t in re.split(r'(?=<div class="tgme_widget_message_wrap)', page):
        m = re.search(r'data-post="[^"/]+/(\d+)"', t)
        if not m:
            continue
        pid = int(m.group(1)); ids.append(pid)
        if pid in previo:
            continue
        fecha = re.search(r'<time datetime="([^"]+)"', t)
        tx = re.search(r'<div class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>', t, re.S)
        fotos = []
        for k, u in enumerate(re.findall(r"tgme_widget_message_photo_wrap[^>]*background-image:url\('([^']+)'\)", t)):
            data = get(u)
            h = hashlib.sha1(data).hexdigest()
            if h not in hashes:
                f = os.path.join(IMG, f"{pid}-{k}.jpg")
                open(f, "wb").write(data); hashes[h] = f
            fotos.append(hashes[h])
        posts[pid] = {"id": pid, "fecha": fecha.group(1) if fecha else "",
                      "texto": texto(tx.group(1)) if tx else "", "fotos": fotos}
    print(url, "->", len(ids), "posts")
    if not ids or min(ids) <= 1 or (before is not None and min(ids) >= before):
        break
    before = min(ids)
    time.sleep(1)

json.dump(sorted(posts.values(), key=lambda p: p["id"]), open(ruta, "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(len(posts), "posts guardados")
