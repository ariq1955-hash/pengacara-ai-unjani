import sys, subprocess
def _ensure(n, p=None):
    try:
        __import__(n)
    except ModuleNotFoundError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", p or n])
_ensure("openai")
_ensure("dotenv", "python-dotenv")
_ensure("fastapi")
_ensure("pydantic")
_ensure("uvicorn")
import sys, subprocess
def _ensure(import_name, pip_name=None):
    try:
        __import__(import_name)
    except ModuleNotFoundError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", pip_name or import_name])

_ensure("openai")
_ensure("dotenv", "python-dotenv")
_ensure("fastapi")
_ensure("pydantic")
_ensure("uvicorn")

import os
import json
import random
import string
from datetime import datetime
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from openai import OpenAI
from fastapi.responses import FileResponse, HTMLResponse

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

app = FastAPI(title="Pengacara-AI FH Unjani")

# ===== KUNCI ADMIN - GANTI DI .env! =====
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "FHUnjani123")

def cek_admin(x_admin_key: str = Header(None, alias="X-Admin-Key")):
    if x_admin_key != ADMIN_PASSWORD:
        raise HTTPException(status_code=401, detail="Bukan admin!")

# ===== MODEL =====
class ChatRequest(BaseModel):
    pertanyaan: str

class KontrakRequest(BaseModel):
    jenis: str
    nama_usaha: str
    nama_pemilik: str
    alamat_usaha: str
    nama_pihak2: str
    jabatan: str
    gaji: str
    tanggal_mulai: str
    lama_kontrak: str
    tambahan: str = ""

class OrderRequest(BaseModel):
    jenis: str
    nama_usaha: str

# ===== DB BAYAR =====
DB_FILE = "orders.json"
try:
    DB_BAYAR = json.load(open(DB_FILE))
except:
    DB_BAYAR = {}

def save_db():
    try:
        json.dump(DB_BAYAR, open(DB_FILE, "w"), indent=2)
    except Exception as e:
        print("Gagal save DB:", e)

@app.get("/")
def home():
    return {"status": "Pengacara-AI jalan, boss!"}

@app.get("/app")
def web():
    return FileResponse("index.html")

# ===== 1. CHAT HUKUM =====
@app.post("/chat")
def chat(data: ChatRequest):
    try:
        response = client.chat.completions.create(
            model="qwen/qwen3.8-27b",
            max_tokens=800,
            temperature=0.7,
            messages=[
                {"role": "system", "content": "Kamu adalah Pengacara-AI untuk Fakultas Hukum Unjani. Jawab dengan bahasa Indonesia yang sopan, formal tapi mudah dimengerti. Jawab SINGKAT, padat, maksimal 5 paragraf. Selalu sebutkan dasar hukumnya (UU / Pasal) kalau ada. Kalau tidak yakin, bilang tidak yakin, jangan mengarang pasal."},
                {"role": "user", "content": data.pertanyaan}
            ]
        )
        msg = response.choices[0].message
        jawaban = msg.content or getattr(msg, "reasoning_content", "") or "Kosong dari model"
        return {"jawaban": jawaban}
    except Exception as e:
        return {"jawaban": f"ERROR dari Groq: {str(e)}"}

# ===== 2. BUAT KONTRAK =====
TEMPLATE_KONTRAK = {
    "PKWT": {
        "judul": "PERJANJIAN KERJA WAKTU TERTENTU (PKWT)",
        "dasar": "UU No.6 Tahun 2023 tentang Cipta Kerja, UU No.13 Tahun 2003 tentang Ketenagakerjaan, PP No.35 Tahun 2021",
        "instruksi": "Fokus ke: Jabatan, Gaji, Jam Kerja (max 40 jam/minggu), Cuti, Jaminan Sosial BPJS, Masa Percobaan TIDAK BOLEH ada di PKWT, dan Pemutusan / Kompensasi.",
        "format": "### PERJANJIAN KERJA WAKTU TERTENTU (PKWT)\nNomor: ...\n### Pasal 1 - Maksud dan Tujuan\n### Pasal 2 - Jabatan dan Penempatan\n### Pasal 3 - Gaji dan Tunjangan\n### Pasal 4 - Jam Kerja dan Cuti\n### Pasal 5 - Jangka Waktu\n### Pasal 6 - Pemutusan dan Kompensasi\nPenutup, Tanda Tangan Pihak 1, Pihak 2, Materai 10.000."
    },
    "SEWA": {
        "judul": "SURAT PERJANJIAN SEWA MENYEWA RUKO / KIOS",
        "dasar": "KUHPerdata Pasal 1548-1580 tentang Sewa Menyewa, KUHPerdata Pasal 1320 tentang Syarat Sah Perjanjian",
        "instruksi": "Fokus ke: Objek Sewa (Luas & Fasilitas), Harga Sewa, DEPOSIT dan pengembaliannya, Perawatan Ruko, Denda Telat Bayar, LARANGAN mengalihkan/menyewakan lagi tanpa izin tertulis, dan Pemutusan jika menunggak 2 bulan.",
        "format": "### SURAT PERJANJIAN SEWA MENYEWA RUKO\nNomor: ...\n### Pasal 1 - Objek Sewa\n### Pasal 2 - Harga Sewa dan Cara Pembayaran\n### Pasal 3 - Deposit / Uang Jaminan\n### Pasal 4 - Hak dan Kewajiban Penyewa\n### Pasal 5 - Larangan dan Denda\n### Pasal 6 - Jangka Waktu dan Pemutusan\nPenutup, Tanda Tangan Pemilik, Penyewa, Saksi, Materai 10.000."
    },
    "NDA": {
        "judul": "PERJANJIAN KERAHASIAAN (NON-DISCLOSURE AGREEMENT)",
        "dasar": "UU No.30 Tahun 2000 tentang Rahasia Dagang, KUHPerdata Pasal 1320",
        "instruksi": "Fokus ke: Definisi Info Rahasia (Resep, Harga Supplier, Data Pelanggan), Larangan Membocorkan / Memotret / Merekam, Pengecualian, DENDA jika bocor, dan Masa Berlaku bahkan setelah kerjasama berakhir.",
        "format": "### PERJANJIAN KERAHASIAAN (NDA)\nNomor: ...\n### Pasal 1 - Definisi Informasi Rahasia\n### Pasal 2 - Kewajiban Menjaga Kerahasiaan\n### Pasal 3 - Larangan dan Pengecualian\n### Pasal 4 - Denda dan Ganti Rugi Jika Bocor\n### Pasal 5 - Masa Berlaku\nPenutup, Tanda Tangan Pihak 1, Pihak 2, Materai 10.000."
    },
    "KERJASAMA": {
        "judul": "PERJANJIAN KERJASAMA USAHA UMKM",
        "dasar": "KUHPerdata Pasal 1313, 1320 tentang Perjanjian, UU No.20 Tahun 2008 tentang UMKM",
        "instruksi": "Fokus ke: Bentuk Kerjasama (Titip Jual / Bagi Hasil / Reseller), Modal Masing-masing Pihak, PEMBAGIAN HASIL yang jelas (persentase), Tugas Masing-masing Pihak, Laporan Keuangan, dan Penyelesaian Sengketa secara musyawarah.",
        "format": "### PERJANJIAN KERJASAMA USAHA\nNomor: ...\n### Pasal 1 - Maksud dan Tujuan Kerjasama\n### Pasal 2 - Modal dan Kontribusi\n### Pasal 3 - Pembagian Hasil / Keuntungan\n### Pasal 4 - Hak dan Kewajiban Para Pihak\n### Pasal 5 - Jangka Waktu dan Pengakhiran\n### Pasal 6 - Penyelesaian Sengketa\nPenutup, Tanda Tangan Pihak 1, Pihak 2, Saksi, Materai 10.000."
    },
    "SOMASI": {
        "judul": "SURAT SOMASI / TEGURAN HUKUM",
        "dasar": "KUHPerdata Pasal 1238 tentang Somasi, Pasal 1243 tentang Ganti Rugi Wanprestasi",
        "instruksi": "INI SURAT TEGURAN, BUKAN PERJANJIAN. JANGAN pakai istilah Pihak Pertama / Pihak Kedua. Pakai PENGIRIM dan PENERIMA. DILARANG KERAS mengarang jabatan seperti Direksi, Manager, HRD. DILARANG mengarang alamat seperti Kantor, Gedung, Cabang. Pakai NAMA dan ALAMAT persis seperti di DATA.",
        "format": "Nomor: ...\nHal: SOMASI / TEGURAN HUKUM\nKepada Yth: [Nama Yang Disomasi PERSIS dari DATA]\nDi: [Alamat Yang Disomasi PERSIS dari DATA]\n\nDengan hormat,\nSaya yang bertanda tangan di bawah ini, [Nama Pengirim PERSIS], beralamat di [Alamat Pengirim PERSIS]...\n\n### Kronologi / Pokok Masalah\n### Tuntutan\n### Tenggat Waktu\n\nDemikian somasi ini disampaikan. Apabila tidak dipenuhi, kami akan menempuh jalur hukum.\n\nHormat kami,\n[Nama Pengirim]"
    }
}

@app.post("/buat-kontrak")
def buat_kontrak(data: KontrakRequest):
    try:
        tpl = TEMPLATE_KONTRAK.get(data.jenis, TEMPLATE_KONTRAK["PKWT"])
        if data.jenis == "SOMASI":
            data_text = f"""
            DATA SOMASI (PAKAI PERSIS, JANGAN DIUBAH / DITAMBAH):
            - Nama Pengirim: {data.nama_usaha}
            - Alamat Pengirim: {data.nama_pemilik}
            - Nama Yang Disomasi: {data.nama_pihak2}
            - Alamat Yang Disomasi: {data.alamat_usaha}
            - Pokok Masalah: {data.jabatan}
            - Nominal Tagihan: Rp {data.gaji}
            - Tanggal Surat: {data.tanggal_mulai}
            - Tenggat Bayar: {data.lama_kontrak}
            - Catatan Tambahan: {data.tambahan}
            """
        else:
            data_text = f"""
            DATA:
            Pihak 1: {data.nama_pemilik} / Usaha {data.nama_usaha}, alamat {data.alamat_usaha}
            Pihak 2: {data.nama_pihak2}
            Detail Utama: {data.jabatan}
            Nilai: Rp {data.gaji}
            Mulai / Tanggal Surat: {data.tanggal_mulai}
            Lama / Tenggat / Masa Berlaku: {data.lama_kontrak}
            Catatan Tambahan: {data.tambahan}
            """
        prompt = f"""
        Kamu adalah Pengacara. Buatkan dokumen {tpl['judul']} yang SAH secara hukum Indonesia.
        DASAR HUKUM: {tpl['dasar']}
        {data_text}
        INSTRUKSI KHUSUS: {tpl['instruksi']}
        FORMAT WAJIB:
        {tpl['format']}
        ATURAN ANTI NGARANG:
        - Pakai NAMA dan ALAMAT persis dari DATA. Jangan tambah kata Direksi, Kantor, Gedung, PT, CV kalau tidak ada di DATA.
        - Jangan mengarang pasal, nomor KTP, tanggal lahir, atau alamat baru.
        - Bahasa formal hukum Indonesia. Singkat, padat, jangan bertele-tele.
        """
        response = client.chat.completions.create(
            model="qwen/qwen3.8-27b",
            max_tokens=1500,
            temperature=0.3,
            messages=[{"role": "user", "content": prompt}]
        )
        return {"kontrak": response.choices[0].message.content}
    except Exception as e:
        return {"kontrak": f"ERROR: {str(e)}"}

# ===== 3. SISTEM BAYAR =====
@app.post("/buat-order")
def buat_order(data: OrderRequest):
    kode = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    DB_BAYAR[kode] = {
        "status": "pending",
        "jenis": data.jenis,
        "usaha": data.nama_usaha,
        "waktu": datetime.now().strftime("%d/%m/%Y %H:%M")
    }
    save_db()
    return {"kode": kode, "harga": 25000, "rekening": "BCA 5150321735 a.n. Farhan Ariq Fauzan A"}

@app.post("/cek-bayar/{kode}")
def cek_bayar(kode: str):
    if kode in DB_BAYAR:
        return {"status": DB_BAYAR[kode]["status"]}
    return {"status": "tidak_ditemukan"}

# ===== SEMUA ENDPOINT ADMIN DIKUNCI! =====
@app.post("/acc-bayar/{kode}")
def acc_bayar(kode: str, x_admin_key: str = Header(None, alias="X-Admin-Key")):
    cek_admin(x_admin_key)
    if kode in DB_BAYAR:
        DB_BAYAR[kode]["status"] = "lunas"
        DB_BAYAR[kode]["acc_pada"] = datetime.now().strftime("%d/%m/%Y %H:%M")
        save_db()
        return {"ok": True}
    return {"ok": False}

@app.post("/tolak-bayar/{kode}")
def tolak_bayar(kode: str, x_admin_key: str = Header(None, alias="X-Admin-Key")):
    cek_admin(x_admin_key)
    if kode in DB_BAYAR:
        DB_BAYAR[kode]["status"] = "ditolak"
        save_db()
        return {"ok": True}
    return {"ok": False}

# ===== 4. DASHBOARD ADMIN + LOGIN =====
@app.get("/api/orders")
def list_orders(x_admin_key: str = Header(None, alias="X-Admin-Key")):
    cek_admin(x_admin_key)
    return DB_BAYAR

@app.get("/admin", response_class=HTMLResponse)
def admin():
    return """
<!DOCTYPE html>
<html lang="id"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Admin - Pengacara AI</title>
<style>
*{box-sizing:border-box}body{background:#0f0f0f;color:#fff;font-family:Arial;padding:20px;max-width:900px;margin:auto}
h1{color:#FFD700;margin-bottom:4px} p{color:#aaa;font-size:13px}
.stat{display:flex;gap:10px;flex-wrap:wrap;margin:16px 0}
.stat div{background:#171717;border:1px solid #FFD700;border-radius:12px;padding:14px 20px;flex:1;min-width:140px}
.stat b{color:#FFD700;font-size:22px;display:block}
.card{background:#171717;border:1px solid #333;border-radius:14px;padding:16px;margin:12px 0;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px}
.badge{padding:4px 10px;border-radius:20px;font-size:12px;font-weight:700}
.pending{background:#FFD700;color:#000}.lunas{background:#22c55e;color:#000}.ditolak{background:#ef4444;color:#fff}
button{border:none;padding:10px 18px;border-radius:10px;font-weight:800;cursor:pointer}
.btn-acc{background:#22c55e;color:#000}.btn-tolak{background:#ef4444;color:#fff}.btn-refresh{background:#FFD700;color:#000}
.btn-logout{background:#222;color:#fff;border:1px solid #444}
small{color:#888}
input{width:100%;background:#222;border:1px solid #444;color:#fff;padding:14px;border-radius:10px;font-size:16px;margin:10px 0}
#login-box{max-width:380px;margin:80px auto;text-align:center;background:#171717;border:1px solid #FFD700;border-radius:16px;padding:28px}
#dashboard{display:none}
</style></head>
<body>
<div id="login-box">
  <div style="font-size:48px">🔒</div>
  <h1>Admin Login</h1>
  <p>Pengacara-AI FH Unjani<br>Hanya admin yang boleh masuk.</p>
  <input id="pw" type="password" placeholder="Masukkan Password Admin" onkeypress="if(event.key==='Enter')login()">
  <button class="btn-refresh" style="width:100%;padding:14px" onclick="login()">🔓 MASUK</button>
  <p id="login-error" style="color:#ef4444;display:none;margin-top:10px">❌ Password salah!</p>
  <p style="margin-top:12px"><a href="/app" style="color:#FFD700">← Balik ke Aplikasi</a></p>
</div>
<div id="dashboard">
  <div style="display:flex;justify-content:space-between;align-items:center">
    <h1>📊 Dashboard Admin</h1>
    <button class="btn-logout" onclick="logout()">🚪 Logout</button>
  </div>
  <p>Cek mutasi BCA <b style="color:#fff">5150321735</b> dulu sebelum ACC! • Auto-refresh 5 detik</p>
  <div class="stat">
    <div><span>Total Order</span><b id="total">0</b></div>
    <div><span>Pending</span><b id="pending">0</b></div>
    <div><span>Lunas</span><b id="lunas">0</b></div>
    <div><span>Omzet</span><b id="omzet">Rp 0</b></div>
  </div>
  <button class="btn-refresh" onclick="load()">🔄 Refresh Sekarang</button>
  <a href="/app" style="color:#FFD700;margin-left:10px">← Balik ke Aplikasi</a>
  <div id="list"></div>
</div>
<script>
let ADMIN_KEY = localStorage.getItem('admin_key') || '';
let timer = null;
async function login(){
  const pw = document.getElementById('pw').value;
  if(!pw) return;
  const r = await fetch('/api/orders', {headers:{'X-Admin-Key': pw}});
  if(r.status === 401){
    document.getElementById('login-error').style.display='block';
    return;
  }
  ADMIN_KEY = pw;
  localStorage.setItem('admin_key', pw);
  document.getElementById('login-box').style.display='none';
  document.getElementById('dashboard').style.display='block';
  load();
  timer = setInterval(load, 5000);
}
function logout(){
  localStorage.removeItem('admin_key');
  ADMIN_KEY = '';
  clearInterval(timer);
  location.reload();
}
async function load(){
  const r = await fetch('/api/orders', {headers:{'X-Admin-Key': ADMIN_KEY}});
  if(r.status===401){ logout(); return; }
  const data = await r.json();
  const keys = Object.keys(data).reverse();
  let p=0,l=0;
  document.getElementById('total').innerText = keys.length;
  document.getElementById('list').innerHTML = keys.map(k=>{
    const o=data[k]; if(o.status==='lunas') l++; else if(o.status==='pending') p++;
    const btn = o.status==='pending'
      ? `<div style="display:flex;gap:8px"><button class="btn-acc" onclick="acc('${k}')">✅ ACC</button><button class="btn-tolak" onclick="tolak('${k}')">❌ Tolak</button></div>`
      : `<span>${o.status==='lunas'?'✅ Sudah Lunas':'❌ Ditolak'}</span>`;
    return `<div class="card"><div><b style="font-size:22px;color:#FFD700">${k}</b><br>${o.jenis} - ${o.usaha}<br><small>${o.waktu||''} ${o.acc_pada?('• ACC: '+o.acc_pada):''}</small><br><span class="badge ${o.status}">${o.status.toUpperCase()}</span></div>${btn}</div>`;
  }).join('') || '<p>Belum ada order.</p>';
  document.getElementById('pending').innerText=p;
  document.getElementById('lunas').innerText=l;
  document.getElementById('omzet').innerText='Rp '+(l*25000).toLocaleString('id-ID');
}
async function acc(kode){
  if(!confirm('Yakin '+kode+' udah transfer 25rb? Cek mutasi BCA dulu!')) return;
  await fetch('/acc-bayar/'+kode,{method:'POST', headers:{'X-Admin-Key': ADMIN_KEY}});
  load();
}
async function tolak(kode){
  if(!confirm('Tolak '+kode+'?')) return;
  await fetch('/tolak-bayar/'+kode,{method:'POST', headers:{'X-Admin-Key': ADMIN_KEY}});
  load();
}
if(ADMIN_KEY){
  fetch('/api/orders', {headers:{'X-Admin-Key': ADMIN_KEY}}).then(r=>{
    if(r.ok){
      document.getElementById('login-box').style.display='none';
      document.getElementById('dashboard').style.display='block';
      load(); timer = setInterval(load, 5000);
    }
  });
}
</script></body></html>
    """

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port)
