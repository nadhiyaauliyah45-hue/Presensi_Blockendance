# blockchain.py — adeen-s/Blockendance
# Direkonstruksi dengan anotasi MATDIS + modifikasi (lihat Laporan Bab V)
#
# Modifikasi yang digabungkan ke versi asli:
#   C1 - Pencarian Kehadiran berdasarkan NIM (search_by_nim)
#   C2 - Rekap Kehadiran per Mata Kuliah (rekap_kehadiran)
#   C3 - Persentase Kehadiran Mahasiswa (get_persentase_kehadiran)

import hashlib
import json
import time


class Block:
    """
    Representasi satu blok pencatatan kehadiran.

    Konsep Matematika Diskrit:
    - Relasi: previous_hash membentuk relasi urutan total antar record kehadiran
    - Fungsi Matematika: calculate_hash() adalah fungsi injektif
    """

    def __init__(self, index, data, previous_hash):
        self.index = index
        self.timestamp = time.time()
        # data: dict berisi {nim, nama, mata_kuliah, status}
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        """MATDIS: Hash Function — SHA-256, deterministik dan collision-resistant."""
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()

    def to_dict(self):
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "hash": self.hash,
        }


class AttendanceBlockchain:
    """
    MATDIS: Tree — genesis block sebagai root struktur rantai kehadiran.
    """

    def __init__(self):
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        return Block(0, {"info": "genesis"}, "0" * 64)

    def get_latest_block(self):
        return self.chain[-1]

    def add_attendance(self, nim, nama, mata_kuliah, status="Hadir"):
        """
        Menambahkan satu record kehadiran sebagai blok baru.
        MATDIS: Rekurensi — H(Bn) bergantung pada H(B_{n-1}).
        """
        data = {"nim": nim, "nama": nama, "mata_kuliah": mata_kuliah, "status": status}
        previous_block = self.get_latest_block()
        new_block = Block(len(self.chain), data, previous_block.hash)
        self.chain.append(new_block)
        return new_block

    def is_chain_valid(self):
        """
        MATDIS: Logika Boolean — konjungsi predikat validitas.
        MATDIS: Kompleksitas Algoritma O(n).
        """
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]
            if current.hash != current.calculate_hash():
                return False
            if current.previous_hash != previous.hash:
                return False
        return True

    # ------------------------------------------------------------------
    # MODIFIKASI (C1): Pencarian Kehadiran berdasarkan NIM
    # MATDIS: Relasi — relasi "tercatat_pada" antara NIM dan blok
    # MATDIS: Kompleksitas Algoritma O(n)
    # ------------------------------------------------------------------
    def search_by_nim(self, nim):
        hasil = []
        for block in self.chain[1:]:           # O(n) — lewati genesis block
            if block.data.get("nim") == nim:
                hasil.append(block.to_dict())
        return hasil

    # ------------------------------------------------------------------
    # MODIFIKASI (C2): Rekap Kehadiran per Mata Kuliah
    # MATDIS: Fungsi Matematika — agregasi sebagai fungsi pemetaan
    # MATDIS: Kompleksitas Algoritma O(n)
    # ------------------------------------------------------------------
    def rekap_kehadiran(self, mata_kuliah):
        rekap = {}
        for block in self.chain[1:]:
            d = block.data
            if d.get("mata_kuliah") == mata_kuliah:
                nim = d.get("nim")
                rekap.setdefault(nim, {"nama": d.get("nama"), "hadir": 0, "total": 0})
                rekap[nim]["total"] += 1
                if d.get("status") == "Hadir":
                    rekap[nim]["hadir"] += 1
        return rekap

    # ------------------------------------------------------------------
    # MODIFIKASI (C3): Persentase Kehadiran Mahasiswa
    # MATDIS: Fungsi Matematika — persentase = (hadir / total) * 100
    # MATDIS: Kompleksitas Algoritma O(n)
    # ------------------------------------------------------------------
    def get_persentase_kehadiran(self, nim, mata_kuliah=None):
        total, hadir = 0, 0
        for block in self.chain[1:]:
            d = block.data
            if d.get("nim") != nim:
                continue
            if mata_kuliah and d.get("mata_kuliah") != mata_kuliah:
                continue
            total += 1
            if d.get("status") == "Hadir":
                hadir += 1
        persentase = (hadir / total * 100) if total > 0 else 0.0
        return {"nim": nim, "total_pertemuan": total, "hadir": hadir, "persentase": round(persentase, 2)}
