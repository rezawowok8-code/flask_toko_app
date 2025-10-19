from flask import Flask, request, jsonify, render_template_string
import pandas as pd

app = Flask(__name__)

# === LINK SPREADSHEET ===
SPREADSHEET_URL = "https://docs.google.com/spreadsheets/d/1xo21cEcD6Ka9FhTgL_bd5UJA-s42tGWTsQC0OBpVuCk/export?format=csv"

# === FUNGSI UNTUK MEMUAT DATA DARI GOOGLE SHEET ===
def load_data():
    try:
        df = pd.read_csv(SPREADSHEET_URL)
        return df
    except Exception as e:
        print("Gagal memuat data:", e)
        return pd.DataFrame()

# === HALAMAN UTAMA ===
@app.route('/')
def index():
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Pencarian Nama Toko</title>
        <style>
            body { font-family: Arial, sans-serif; background: #f6f6f6; margin: 0; padding: 40px; }
            .container { max-width: 600px; margin: auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            input { width: 100%; padding: 10px; margin-top: 10px; font-size: 16px; border: 1px solid #aaa; border-radius: 6px; }
            .result { background: #fff8e1; padding: 10px; margin-top: 15px; border-radius: 8px; }
            .notfound { color: gray; margin-top: 10px; }
        </style>
        <script>
            async function cariToko() {
                let q = document.getElementById("query").value;
                if (q.trim() === "") {
                    document.getElementById("hasil").innerHTML = "";
                    return;
                }
                let res = await fetch(`/search?q=${encodeURIComponent(q)}`);
                let data = await res.json();

                if (data.length === 0) {
                    document.getElementById("hasil").innerHTML = '<p class="notfound">Tidak ditemukan</p>';
                    return;
                }

                let html = "";
                data.forEach(item => {
                    html += `<div class='result'>
                        <b>${item["Nama Toko"]}</b><br>
                        Alamat: ${item["Alamat"]}<br>
                        No HP: ${item["No HP"]}<br>
                        Tanggal Tera: ${item["Tanggal Tera"]}<br>
                        Kadaluarsa: ${item["Kadaluarsa"]}
                    </div>`;
                });
                document.getElementById("hasil").innerHTML = html;
            }
        </script>
    </head>
    <body>
        <div class="container">
            <h2>Pencarian Nama Toko</h2>
            <p>Data otomatis dari Google Spreadsheet. Ketik nama toko lalu pilih hasilnya.</p>
            <input id="query" type="text" placeholder="Cari nama toko..." onkeyup="cariToko()">
            <div id="hasil"></div>
        </div>
    </body>
    </html>
    """)

# === API UNTUK PENCARIAN ===
@app.route('/search')
def search():
    query = request.args.get('q', '').strip().lower()
    df = load_data()

    if query and not df.empty and "Nama Toko" in df.columns:
        hasil = df[df["Nama Toko"].str.lower().str.contains(query, na=False)]
    else:
        hasil = pd.DataFrame()

    return jsonify(hasil.to_dict(orient='records'))

if __name__ == '__main__':
    app.run(debug=True)
