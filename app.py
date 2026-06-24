# app.py — Flask app untuk Blockendance (sistem pencatatan kehadiran berbasis blockchain)
#
# Menjalankan:
#   pip install -r requirements.txt
#   python app.py

from flask import Flask, render_template, request, redirect, url_for, jsonify

from blockchain import AttendanceBlockchain

app = Flask(__name__)
chain = AttendanceBlockchain()

# Data contoh agar antarmuka tidak kosong saat pertama dijalankan
_SEED = [
    ("2206000001", "Andi Saputra", "Matematika Diskrit", "Hadir"),
    ("2206000002", "Budi Santoso", "Matematika Diskrit", "Hadir"),
    ("2206000001", "Andi Saputra", "Matematika Diskrit", "Hadir"),
    ("2206000002", "Budi Santoso", "Matematika Diskrit", "Alpha"),
]
for nim, nama, mk, status in _SEED:
    chain.add_attendance(nim, nama, mk, status)


@app.route("/")
def index():
    return render_template("index.html", total_record=len(chain.chain) - 1, valid=chain.is_chain_valid())


@app.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        nim = request.form["nim"]
        nama = request.form["nama"]
        mata_kuliah = request.form["mata_kuliah"]
        status = request.form.get("status", "Hadir")
        chain.add_attendance(nim, nama, mata_kuliah, status)
        return redirect(url_for("view_attendance"))
    return render_template("add_student.html")


@app.route("/attendance")
def view_attendance():
    records = [b.to_dict() for b in chain.chain[1:]]   # lewati genesis block
    return render_template("view_attendance.html", records=records, valid=chain.is_chain_valid())


@app.route("/api/search/<nim>")
def api_search(nim):
    """MODIFIKASI (C1): Pencarian kehadiran berdasarkan NIM."""
    return jsonify(chain.search_by_nim(nim))


@app.route("/api/rekap/<mata_kuliah>")
def api_rekap(mata_kuliah):
    """MODIFIKASI (C2): Rekap kehadiran per mata kuliah."""
    return jsonify(chain.rekap_kehadiran(mata_kuliah))


@app.route("/api/persentase/<nim>")
def api_persentase(nim):
    """MODIFIKASI (C3): Persentase kehadiran mahasiswa."""
    mata_kuliah = request.args.get("mata_kuliah")
    return jsonify(chain.get_persentase_kehadiran(nim, mata_kuliah))


@app.route("/api/valid")
def api_valid():
    return jsonify({"valid": chain.is_chain_valid()})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
