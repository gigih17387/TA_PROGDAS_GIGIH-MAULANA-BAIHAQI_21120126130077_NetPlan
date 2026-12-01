import tkinter as tk
from tkinter import messagebox
from subnet_calculator import IPv4Calculator, IPv6Calculator, hitung_kebutuhan_host


def tampilkan_hasil(baris):
    # Hasil berbentuk "Keterangan : Nilai", satu baris untuk tiap data
    teks = ""
    for b in baris:
        teks = teks + f"{b[0]:<26}: {b[1]}\n"
    label_hasil.config(text=teks)


def tampilkan_tabel_subnet(baris):
    # Hasil bagi subnet berbentuk tabel 7 kolom
    teks = f"{'No':<5}{'Network':<17}{'Prefix':<8}{'Host Pertama':<17}{'Host Terakhir':<17}{'Broadcast':<17}{'Jumlah Host'}\n"
    for b in baris:
        teks = teks + f"{b[0]:<5}{b[1]:<17}{b[2]:<8}{b[3]:<17}{b[4]:<17}{b[5]:<17}{b[6]}\n"
    label_hasil.config(text=teks)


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
    label_hasil.config(text="")
    label_info.config(text="")


# ---------- Tampilan ----------
window = tk.Tk()
window.title("NetPlan")
window.geometry("850x520")

# Bagian input
frame_input = tk.Frame(window)
frame_input.pack(pady=10)

tk.Label(frame_input, text="Alamat IP (IPv4/IPv6)").grid(row=0, column=0, padx=5, pady=3, sticky="w")
entry_ip = tk.Entry(frame_input, width=35)
entry_ip.grid(row=0, column=1, padx=5)

tk.Label(frame_input, text="Prefix").grid(row=1, column=0, padx=5, pady=3, sticky="w")
entry_prefix = tk.Entry(frame_input, width=10)
entry_prefix.grid(row=1, column=1, padx=5, sticky="w")

tk.Label(frame_input, text="Jumlah Subnet").grid(row=0, column=2, padx=15, sticky="w")
entry_subnet = tk.Entry(frame_input, width=10)
entry_subnet.grid(row=0, column=3, padx=5)

tk.Label(frame_input, text="Jumlah Host").grid(row=1, column=2, padx=15, sticky="w")
entry_host = tk.Entry(frame_input, width=10)
entry_host.grid(row=1, column=3, padx=5)

# Bagian tombol
frame_tombol = tk.Frame(window)
frame_tombol.pack(pady=5)

tk.Button(frame_tombol, text="Hitung IP", width=15, command=hitung_ip).grid(row=0, column=0, padx=5)
tk.Button(frame_tombol, text="Bagi Subnet", width=15, command=bagi_subnet).grid(row=0, column=1, padx=5)
tk.Button(frame_tombol, text="Cari Prefix (Host)", width=15, command=cari_prefix).grid(row=0, column=2, padx=5)
tk.Button(frame_tombol, text="Reset", width=15, command=reset).grid(row=0, column=3, padx=5)

label_info = tk.Label(window, text="")
label_info.pack(pady=5)

# Bagian hasil (huruf Courier supaya kolom rata)
label_hasil = tk.Label(window, text="", font=("Courier", 10), justify="left", anchor="nw")
label_hasil.pack(fill="both", expand=True, padx=10, pady=5)

window.mainloop()