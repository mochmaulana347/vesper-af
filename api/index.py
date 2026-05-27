import os
import json
import uuid
import base64
import requests
from flask import Flask, request, jsonify, redirect as flask_redirect

app = Flask(__name__)

# ─── Config ───
IMGBB_KEY = os.environ.get("IMGBB_KEY", "4926d1f11c87db62e477e3c2b75c4b6e")
BLOB_TOKEN = os.environ.get("BLOB_READ_WRITE_TOKEN", "")
BLOB_API = "https://blob.vercel-storage.com"

# ─── Storage ───
def save_data(key, data):
    """Save entry to Vercel Blob or fallback to in-memory."""
    if BLOB_TOKEN:
        try:
            path = f"vesper-af/{key}.json"
            url = f"{BLOB_API}/{path}"
            headers = {
                "Authorization": f"Bearer {BLOB_TOKEN}",
                "Content-Type": "application/json",
                "x-vercel-blob-cache-control": "public, max-age=31536000"
            }
            r = requests.put(url, data=json.dumps(data), headers=headers)
            return r.status_code == 200
        except Exception as e:
            print(f"Blob save error: {e}")
    # Fallback: in-memory (lost on cold start)
    return False

def load_data(key):
    """Read entry from Vercel Blob or fallback in-memory."""
    if BLOB_TOKEN:
        try:
            path = f"vesper-af/{key}.json"
            url = f"{BLOB_API}/{path}"
            headers = {"Authorization": f"Bearer {BLOB_TOKEN}"}
            r = requests.get(url, headers=headers)
            if r.status_code == 200:
                return r.json()
        except Exception as e:
            print(f"Blob load error: {e}")
    return None

# ─── HTML Admin Page ───
ADMIN_HTML = """<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>VESPER Affiliate Generator</title>
<script src="https://cdn.tailwindcss.com"></script>
<script>tailwind.config={theme:{extend:{colors:{vesper:{50:'#fdf2f8',600:'#e60073',700:'#cc0066',800:'#b30059'}}}}}</script>
</head>
<body class="bg-slate-50 p-4 font-sans">
<div class="max-w-xl mx-auto space-y-4">
  <div class="bg-white rounded-2xl shadow-lg p-6 text-center">
    <h1 class="text-2xl font-bold text-vesper-600">VESPER ✦ AF</h1>
    <p class="text-slate-400 text-xs mt-1">Clickbait Affiliate Link Generator</p>
  </div>

  <div class="bg-white rounded-2xl shadow-lg p-6">
    <div class="text-center mb-6">
      <div id="previewBox" class="bg-slate-100 rounded-xl overflow-hidden max-w-sm mx-auto shadow-md">
        <div id="previewImg" class="aspect-[1.91/1] bg-slate-200 flex items-center justify-center text-slate-300 text-sm">Preview</div>
        <div class="p-3 text-left">
          <p id="previewDesc" class="text-[10px] font-bold text-slate-400 uppercase">FACEBOOK.COM</p>
          <p id="previewTitle" class="text-sm font-bold text-slate-800 mt-0.5">Judul Produk VESPER</p>
        </div>
      </div>
    </div>

    <form id="form" class="space-y-4" enctype="multipart/form-data">
      <div>
        <label class="block text-xs font-semibold text-slate-400 uppercase mb-1">Link Shopee</label>
        <input type="url" name="shopee_link" id="shopee_link" required
          class="w-full px-4 py-3 bg-slate-50 border rounded-xl text-sm focus:ring-2 focus:ring-vesper-600 focus:border-transparent"
          placeholder="https://shopee.co.id/...">
      </div>
      <div class="grid grid-cols-2 gap-3">
        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase mb-1">Judul Clickbait</label>
          <input type="text" name="title" id="title" required
            class="w-full px-4 py-3 bg-slate-50 border rounded-xl text-sm"
            placeholder="Gila! Ini murah banget...">
        </div>
        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase mb-1">Deskripsi</label>
          <input type="text" name="description" id="description" value="Facebook.com"
            class="w-full px-4 py-3 bg-slate-50 border rounded-xl text-sm">
        </div>
      </div>
      <div>
        <label class="block text-xs font-semibold text-slate-400 uppercase mb-1">Gambar Clickbait</label>
        <input type="file" name="image" id="image" accept="image/*" required
          class="w-full text-sm text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-xl file:border-0 file:bg-vesper-600 file:text-white file:font-bold file:cursor-pointer hover:file:bg-vesper-700">
      </div>
      <button type="submit" id="submitBtn"
        class="w-full bg-vesper-600 hover:bg-vesper-700 active:scale-[0.98] text-white font-bold py-3.5 rounded-xl transition-all text-sm">
        ✦ Generate Link Affiliate
      </button>
    </form>

    <div id="result" class="hidden mt-6 p-5 bg-emerald-50 rounded-2xl border border-emerald-100">
      <p class="text-xs font-bold text-emerald-800 uppercase mb-2">✅ Link Siap!</p>
      <div class="flex gap-2">
        <input type="text" id="resultLink" readonly
          class="w-full p-2 bg-white border border-emerald-200 rounded-lg text-sm text-emerald-700 font-mono">
        <button onclick="copyLink()"
          class="bg-emerald-600 active:scale-95 text-white px-4 rounded-lg text-sm font-bold shrink-0 transition-all">Copy</button>
      </div>
      <p class="text-xs text-slate-400 mt-2">Share link ini ke FB/IG/WA. Preview palsu muncul, pas diklik → ke Shopee.</p>
    </div>
  </div>
</div>

<script>
document.getElementById('image').onchange = function(e) {
  const file = e.target.files[0];
  if (file) {
    const reader = new FileReader();
    reader.onload = function(ev) {
      document.getElementById('previewImg').innerHTML = '<img src="'+ev.target.result+'" class="w-full h-full object-cover">';
      document.getElementById('previewImg').classList.remove('bg-slate-200');
    };
    reader.readAsDataURL(file);
  }
};

document.getElementById('title').oninput = function() {
  document.getElementById('previewTitle').textContent = this.value || 'Judul Produk VESPER';
};

document.getElementById('description').oninput = function() {
  document.getElementById('previewDesc').textContent = (this.value || 'Facebook.com').toUpperCase();
};

document.getElementById('form').onsubmit = async function(e) {
  e.preventDefault();
  const btn = document.getElementById('submitBtn');
  btn.disabled = true;
  btn.innerHTML = '⏳ Processing...';

  const fd = new FormData(e.target);
  try {
    const res = await fetch('/create', { method: 'POST', body: fd });
    const data = await res.json();
    if (data.url) {
      document.getElementById('resultLink').value = data.url;
      document.getElementById('result').classList.remove('hidden');
      document.getElementById('result').scrollIntoView({ behavior: 'smooth' });
    }
  } catch(err) {
    alert('Error: ' + err.message);
  }

  btn.disabled = false;
  btn.innerHTML = '✦ Generate Link Affiliate';
};

function copyLink() {
  const inp = document.getElementById('resultLink');
  inp.select();
  navigator.clipboard.writeText(inp.value);
  alert('Link disalin!');
}
</script>
</body>
</html>"""

# ─── Routes ───

@app.route('/')
def index():
    return ADMIN_HTML

@app.route('/create', methods=['POST'])
def create():
    try:
        title = request.form.get('title', '').strip()
        description = request.form.get('description', 'Facebook.com').strip()
        shopee_link = request.form.get('shopee_link', '').strip()
        img_file = request.files.get('image')

        if not title:
            return jsonify({"error": "Judul wajib diisi"}), 400
        if not shopee_link:
            return jsonify({"error": "Link Shopee wajib diisi"}), 400
        if not img_file:
            return jsonify({"error": "Gambar wajib diupload"}), 400

        entry_id = uuid.uuid4().hex[:8]

        # Upload image ke imgbb
        img_b64 = base64.b64encode(img_file.read()).decode()
        img_resp = requests.post(
            f"https://api.imgbb.com/1/upload?key={IMGBB_KEY}",
            data={"image": img_b64},
            timeout=30
        )

        if img_resp.status_code != 200:
            return jsonify({"error": "Gagal upload gambar ke imgbb"}), 502

        img_url = img_resp.json()["data"]["url"]

        # Simpan data
        entry = {
            "id": entry_id,
            "title": title,
            "description": description,
            "img": img_url,
            "dest": shopee_link
        }

        saved = save_data(entry_id, entry)
        if not saved:
            # Fallback in-memory via app config
            app.config.setdefault('_redirects', {})[entry_id] = entry

        base_url = request.host_url.rstrip('/')
        redirect_url = f"{base_url}go/{entry_id}"

        return jsonify({"url": redirect_url, "id": entry_id})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/go/<entry_id>')
def go(entry_id):
    entry = load_data(entry_id)
    if not entry:
        entry = app.config.get('_redirects', {}).get(entry_id)
    if not entry:
        return "❌ Link tidak ditemukan atau sudah kadaluarsa.", 404

    ua = request.headers.get('User-Agent', '')

    # Deteksi klik dari FB in-app browser → redirect langsung
    if 'FBAN' in ua or 'FBAV' in ua or 'FB_IAB' in ua:
        return flask_redirect(entry['dest'], code=302)

    # Selain itu: tampilkan OG preview + redirect 1.5 detik
    title = entry['title']
    desc = entry['description']
    img = entry['img']
    dest = entry['dest']

    html = f'''<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="referrer" content="no-referrer">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta http-equiv="refresh" content="2;url={dest}">
<script>setTimeout(function(){{window.location.replace("{dest}");}},2000);</script>
<title>{title}</title>
</head>
<body style="background:#f0f2f5;margin:0;display:flex;justify-content:center;align-items:center;height:100vh;font-family:sans-serif">
<div style="text-align:center;max-width:400px;padding:20px">
<img src="{img}" style="width:100%;border-radius:12px;box-shadow:0 4px 20px rgba(0,0,0,0.1)">
<p style="color:#666;margin-top:16px;font-size:14px">Memuat konten...</p>
</div>
</body>
</html>'''
    return html

@app.route('/list')
def list_entries():
    """Helper: show stored entry IDs (for debugging)."""
    entries = list((app.config.get('_redirects') or {}).keys())
    return jsonify({"entries": entries, "storage": "blob" if BLOB_TOKEN else "memory"})

# ─── Vercel entry point ───
# Vercel Python runtime auto-detects Flask 'app' variable

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
