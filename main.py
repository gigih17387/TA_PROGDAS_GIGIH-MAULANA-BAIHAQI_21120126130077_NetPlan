import tkinter as tk
from tkinter import messagebox
from subnet_calculator import IPv4Calculator, IPv6Calculator, hitung_kebutuhan_host

# ---------- Warna (coklat tua & krem) ----------
COKLAT_TUA = "#3B2416"     # judul, tombol utama
COKLAT_SEDANG = "#8A6A52"  # tulisan pelengkap (label kecil)
KRIM = "#F5EBDC"           # latar jendela
PUTIH_KRIM = "#FFFCF6"     # kolom input & area hasil
GARIS = "#E3D4BA"          # garis tipis
TEKS = "#2B1A10"           # warna tulisan

FONT = ("Segoe UI", 10)
FONT_KECIL = ("Segoe UI", 9)
FONT_TEBAL = ("Segoe UI", 10, "bold")
FONT_KODE = ("Consolas", 10)


# ---------- Fungsi bantu tampilan ----------

def isi_hasil(teks, ada_judul=False):
    # Tulis teks ke area hasil. Kalau berbentuk tabel, baris pertama dibuat tebal.
    text_hasil.config(state="normal")
    text_hasil.delete("1.0", tk.END)
    text_hasil.insert("1.0", teks)
    if ada_judul:
        text_hasil.tag_add("judul", "1.0", "1.end")
    text_hasil.config(state="disabled")


def tampilkan_hasil(baris):
    # Hasil berbentuk "Keterangan : Nilai", satu baris untuk tiap data
    teks = ""
    for b in baris:
        teks = teks + f"{b[0]:<26}: {b[1]}\n"
    isi_hasil(teks)


def tampilkan_tabel_subnet(baris):
    # Hasil bagi subnet berbentuk tabel 7 kolom
    teks = f"{'No':<5}{'Network':<17}{'Prefix':<8}{'Host Pertama':<17}{'Host Terakhir':<17}{'Broadcast':<17}{'Jumlah Host'}\n"
    for b in baris:
        teks = teks + f"{b[0]:<5}{b[1]:<17}{b[2]:<8}{b[3]:<17}{b[4]:<17}{b[5]:<17}{b[6]}\n"
    isi_hasil(teks, True)


def buat_label(induk, teks):
    # Label kecil di atas kolom input
    return tk.Label(induk, text=teks, font=FONT_KECIL, bg=KRIM, fg=COKLAT_SEDANG)


def buat_entry(induk, lebar):
    # Kolom input datar, garis tepi tipis yang menjadi coklat saat diklik
    return tk.Entry(induk, width=lebar, font=FONT, bg=PUTIH_KRIM, fg=TEKS, relief="flat",
                    insertbackground=TEKS, highlightthickness=1,
                    highlightbackground=GARIS, highlightcolor=COKLAT_TUA)


def buat_tombol(induk, teks, perintah, utama=True):
    # utama=True: tombol coklat penuh. utama=False: tombol polos (untuk Reset)
    if utama:
        warna, tulisan, hover, tulisan_hover = COKLAT_TUA, KRIM, "#5A3A26", KRIM
    else:
        warna, tulisan, hover, tulisan_hover = KRIM, COKLAT_SEDANG, GARIS, COKLAT_TUA
    tombol = tk.Button(induk, text=teks, command=perintah, font=FONT_TEBAL, bg=warna, fg=tulisan,
                       activebackground=hover, activeforeground=tulisan_hover,
                       relief="flat", bd=0, padx=18, pady=8, cursor="hand2")
    # Warna berubah saat mouse masuk / keluar dari tombol
    tombol.bind("<Enter>", lambda e: tombol.config(bg=hover, fg=tulisan_hover))
    tombol.bind("<Leave>", lambda e: tombol.config(bg=warna, fg=tulisan))
    return tombol


# ---------- Fungsi perhitungan ----------

def ambil_angka(isi, nama):
    # Ambil angka bulat dari isi kolom input. Jika bukan angka, tampilkan error.
    isi = isi.strip()
    if not isi.isdigit():
        messagebox.showerror("Error", nama + " harus berupa angka bulat positif")
        return None
    return int(isi)


def hitung_ip():
    teks_ip = entry_ip.get().strip()
    prefix = ambil_angka(entry_prefix.get().replace("/", ""), "Prefix")
    if teks_ip == "":
        messagebox.showerror("Error", "Alamat IP harus diisi")
        return
    if prefix is None:
        return

    try:
        if ":" in teks_ip:               # ada titik dua = IPv6
            ip = IPv6Calculator(teks_ip, prefix)
        else:
            ip = IPv4Calculator(teks_ip, prefix)
    except ValueError as pesan:
        messagebox.showerror("Error", str(pesan))
        return

    tampilkan_hasil(ip.hasil_tabel())
    label_info.config(text="Hasil IP Calculator")


def bagi_subnet():
    teks_ip = entry_ip.get().strip()
    prefix = ambil_angka(entry_prefix.get().replace("/", ""), "Prefix")
    jumlah = ambil_angka(entry_subnet.get(), "Jumlah subnet")
    if teks_ip == "":
        messagebox.showerror("Error", "Alamat IP harus diisi")
        return
    if prefix is None or jumlah is None:
        return
    if ":" in teks_ip:
        messagebox.showerror("Error", "Pembagian subnet hanya untuk IPv4")
        return

    try:
        ip = IPv4Calculator(teks_ip, prefix)
        baris = ip.bagi_subnet(jumlah)
    except ValueError as pesan:
        messagebox.showerror("Error", str(pesan))
        return

    tampilkan_tabel_subnet(baris)
    prefix_baru = baris[0][2]            # kolom ke-3 = prefix subnet hasil pembagian
    label_info.config(text="Dibagi menjadi " + str(len(baris)) + " subnet (prefix " + prefix_baru + ")")


def cari_prefix():
    jumlah_host = ambil_angka(entry_host.get(), "Jumlah host")
    if jumlah_host is None:
        return

    try:
        baris = hitung_kebutuhan_host(jumlah_host)
    except ValueError as pesan:
        messagebox.showerror("Error", str(pesan))
        return

    tampilkan_hasil(baris)
    label_info.config(text="Prefix berdasarkan kebutuhan host")


def reset():
    entry_ip.delete(0, tk.END)
    entry_prefix.delete(0, tk.END)
    entry_subnet.delete(0, tk.END)
    entry_host.delete(0, tk.END)
    isi_hasil("")
    label_info.config(text="")


# ---------- Tampilan ----------
window = tk.Tk()
window.title("NetPlan")
window.geometry("900x540")
window.minsize(860, 460)
window.config(bg=KRIM)

# Judul
tk.Label(window, text="NetPlan", font=("Segoe UI", 22, "bold"), bg=KRIM, fg=COKLAT_TUA).pack(anchor="w", padx=40, pady=(28, 0))
tk.Label(window, text="Kalkulator IPv4 / IPv6, pembagi subnet, dan pencari prefix", font=FONT_KECIL,
         bg=KRIM, fg=COKLAT_SEDANG).pack(anchor="w", padx=40, pady=(0, 18))

# Input: label di atas, kolom di bawahnya, semua dalam satu baris
frame_input = tk.Frame(window, bg=KRIM)
frame_input.pack(anchor="w", padx=40)

buat_label(frame_input, "Alamat IP (IPv4/IPv6)").grid(row=0, column=0, sticky="w")
entry_ip = buat_entry(frame_input, 32)
entry_ip.grid(row=1, column=0, ipady=5, padx=(0, 20))

buat_label(frame_input, "Prefix").grid(row=0, column=1, sticky="w")
entry_prefix = buat_entry(frame_input, 8)
entry_prefix.grid(row=1, column=1, ipady=5, padx=(0, 20))

buat_label(frame_input, "Jumlah Subnet").grid(row=0, column=2, sticky="w")
entry_subnet = buat_entry(frame_input, 12)
entry_subnet.grid(row=1, column=2, ipady=5, padx=(0, 20))

buat_label(frame_input, "Jumlah Host").grid(row=0, column=3, sticky="w")
entry_host = buat_entry(frame_input, 12)
entry_host.grid(row=1, column=3, ipady=5)

# Tombol
frame_tombol = tk.Frame(window, bg=KRIM)
frame_tombol.pack(anchor="w", padx=40, pady=20)

buat_tombol(frame_tombol, "Hitung IP", hitung_ip).grid(row=0, column=0, padx=(0, 10))
buat_tombol(frame_tombol, "Bagi Subnet", bagi_subnet).grid(row=0, column=1, padx=(0, 10))
buat_tombol(frame_tombol, "Cari Prefix (Host)", cari_prefix).grid(row=0, column=2, padx=(0, 10))
buat_tombol(frame_tombol, "Reset", reset, False).grid(row=0, column=3)

# Info hasil
label_info = tk.Label(window, text="", font=FONT_TEBAL, bg=KRIM, fg=COKLAT_TUA)
label_info.pack(anchor="w", padx=40)

# Area hasil (huruf Consolas supaya kolom rata)
text_hasil = tk.Text(window, font=FONT_KODE, bg=PUTIH_KRIM, fg=TEKS, relief="flat", wrap="none",
                     state="disabled", cursor="arrow", padx=16, pady=14,
                     highlightthickness=1, highlightbackground=GARIS)
text_hasil.pack(fill="both", expand=True, padx=40, pady=(8, 32))
text_hasil.tag_config("judul", font=("Consolas", 10, "bold"), foreground=COKLAT_TUA, underline=True)

window.mainloop()
