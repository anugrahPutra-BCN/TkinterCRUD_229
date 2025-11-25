import sqlite3
import tkinter as tk
import tkinter.messagebox as msg
from tkinter import ttk


# --- Database Helper ---
def koneksi():
    return sqlite3.connect("nilai_siswa.db")

def create_table():
    con = koneksi()
    cur = con.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS nilai_siswa (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama_siswa TEXT,
            biologi INTEGER,
            fisika INTEGER,
            inggris INTEGER,
            prediksi_fakultas TEXT
        )
    """)
    con.commit()
    con.close()

create_table()


# --- GUI ---
class AplikasiPrediksi(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("Prediksi Prodi Pilihan - CRUD Version")
        self.geometry("750x550")
        self.configure(bg="#E8F0FE")

        tk.Label(self, text="Aplikasi Prediksi Fakultas", font=("Arial Black", 16),
                 bg="#E8F0FE", fg="#0B3C7A").pack(pady=10)

        # Frame Input
        frm = tk.Frame(self, bg="white", padx=12, pady=12, relief="solid", bd=1)
        frm.pack(fill="x", padx=15, pady=10)

        # Entry Fields
        self.add_input(frm, "Nama Siswa:", "nama", 0)
        self.add_input(frm, "Nilai Biologi:", "biologi", 1)
        self.add_input(frm, "Nilai Fisika:", "fisika", 2)
        self.add_input(frm, "Nilai Inggris:", "inggris", 3)

        # Prediksi Label
        tk.Label(frm, text="Prediksi Fakultas:", bg="white").grid(row=4, column=0, sticky="w")
        self.lbl_prediksi = tk.Label(frm, text="-", width=30, bg="#D6EAF8", relief="groove")
        self.lbl_prediksi.grid(row=4, column=1, sticky="w", padx=5, pady=6)

        # Buttons
        btn_frame = tk.Frame(frm, bg="white")
        btn_frame.grid(row=5, column=0, columnspan=2, pady=10)

        tk.Button(btn_frame, text="Submit", command=self.submit_data, bg="#000000", fg="white",
                  width=12).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Update", command=self.update_data, bg="#030303", fg="white",
                  width=12).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Delete", command=self.delete_data, bg="#070707", fg="white",
                  width=12).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Clear", command=self.clear_input, width=10).pack(side="left", padx=5)

        # Table
        columns = ("id", "nama", "bio", "fis", "ing", "prediksi")
        self.table = ttk.Treeview(self, columns=columns, show="headings", height=12)

        for col in columns:
            self.table.heading(col, text=col.upper())
            self.table.column(col, width=110, anchor="center")

        self.table.column("id", width=40)
        self.table.pack(fill="both", expand=True, padx=15)

        self.table.bind("<ButtonRelease-1>", self.row_selected)

        self.load_data()

    # Utility untuk input
    def add_input(self, frame, text, key, row):
        tk.Label(frame, text=text, bg="white").grid(row=row, column=0, sticky="w")
        entry = tk.Entry(frame, width=35)
        entry.grid(row=row, column=1, sticky="w", padx=8, pady=4)
        setattr(self, f"ent_{key}", entry)

    # Ambil nilai input
    def get_inputs(self):
        try:
            nama = self.ent_nama.get()
            bio = int(self.ent_biologi.get())
            fis = int(self.ent_fisika.get())
            ing = int(self.ent_inggris.get())
            return nama, bio, fis, ing
        except:
            msg.showerror("Error", "Nilai harus angka!")
            return None

    # Logika Prediksi
    def prediksi(self, b, f, i):
        maks = max(b, f, i)
        if b == maks: return "Kedokteran"
        if f == maks: return "Teknik"
        return "Bahasa"

    # Tambah data
    def submit_data(self):
        data = self.get_inputs()
        if not data: return
        nama, b, f, i = data
        prodi = self.prediksi(b, f, i)

        con = koneksi()
        cur = con.cursor()
        cur.execute("INSERT INTO nilai_siswa(nama_siswa,biologi,fisika,inggris,prediksi_fakultas) VALUES (?,?,?,?,?)",
                    (nama, b, f, i, prodi))
        con.commit()
        con.close()

        msg.showinfo("Sukses", "Data berhasil ditambahkan!")
        self.load_data()
        self.clear_input()

    # Klik baris -> tampil di input
    def row_selected(self, event):
        selected = self.table.focus()
        if not selected: return
        data = self.table.item(selected)["values"]
        self.selected_id = data[0]
        self.ent_nama.delete(0, tk.END); self.ent_nama.insert(0, data[1])
        self.ent_biologi.delete(0, tk.END); self.ent_biologi.insert(0, data[2])
        self.ent_fisika.delete(0, tk.END); self.ent_fisika.insert(0, data[3])
        self.ent_inggris.delete(0, tk.END); self.ent_inggris.insert(0, data[4])
        self.lbl_prediksi.config(text=data[5])

    # Update Data
    def update_data(self):
        if not hasattr(self, "selected_id"):
            msg.showwarning("Pilih Data", "Klik data yang ingin diupdate di tabel!")
            return

        data = self.get_inputs()
        if not data: return

        nama, b, f, i = data
        prodi = self.prediksi(b, f, i)

        con = koneksi()
        cur = con.cursor()
        cur.execute("""
            UPDATE nilai_siswa SET nama_siswa=?, biologi=?, fisika=?, inggris=?, prediksi_fakultas=?
            WHERE id=?""",
            (nama, b, f, i, prodi, self.selected_id))
        con.commit()
        con.close()

        msg.showinfo("Update", "Data berhasil diupdate!")
        self.load_data()

    # Delete
    def delete_data(self):
        if not hasattr(self, "selected_id"):
            msg.showwarning("Pilih Data", "Klik data yang ingin dihapus di tabel!")
            return

        con = koneksi()
        cur = con.cursor()
        cur.execute("DELETE FROM nilai_siswa WHERE id=?", (self.selected_id,))
        con.commit()
        con.close()

        msg.showinfo("Hapus", "Data berhasil dihapus!")
        self.load_data()
        self.clear_input()
        self.selected_id = None

    # Load data tabel
    def load_data(self):
        for i in self.table.get_children():
            self.table.delete(i)

        con = koneksi()
        cur = con.cursor()
        cur.execute("SELECT * FROM nilai_siswa")
        rows = cur.fetchall()
        con.close()
        for r in rows:
            self.table.insert("", tk.END, values=r)

    # Clear input
    def clear_input(self):
        fields = ["ent_nama", "ent_biologi", "ent_fisika", "ent_inggris"]
        for f in fields:
            getattr(self, f).delete(0, tk.END)
        self.lbl_prediksi.config(text="-")


if __name__ == "__main__":
    app = AplikasiPrediksi()
    app.mainloop()
