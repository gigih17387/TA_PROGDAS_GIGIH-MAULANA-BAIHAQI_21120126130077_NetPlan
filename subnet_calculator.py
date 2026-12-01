def baca_ipv4(teks):
    # Ubah "192.168.1.10" menjadi angka.
    bagian = teks.strip().split(".")
    if len(bagian) != 4:
        raise ValueError("IPv4 harus terdiri dari 4 bagian, contoh 192.168.1.10")
    angka = 0
    for b in bagian:
        if not b.isdigit() or int(b) > 255:
            raise ValueError("Setiap bagian IPv4 harus angka 0 - 255")
        angka = angka * 256 + int(b)
    return angka


def ipv4_ke_teks(angka):
    # Ubah angka menjadi "a.b.c.d"
    bagian = []
    for i in range(4):
        bagian.append(str(angka % 256))
        angka = angka // 256
    bagian.reverse()
    return ".".join(bagian)


def baca_ipv6(teks):
    # Ubah "2001:db8::1" menjadi angka.
    teks = teks.strip()
    if teks.count("::") > 1:
        raise ValueError("IPv6 hanya boleh memakai '::' satu kali")

    if "::" in teks:
        kiri, kanan = teks.split("::")
        bagian_kiri = kiri.split(":") if kiri != "" else []
        bagian_kanan = kanan.split(":") if kanan != "" else []
        jumlah_nol = 8 - len(bagian_kiri) - len(bagian_kanan)
        if jumlah_nol < 1:
            raise ValueError("Format IPv6 salah (terlalu banyak bagian)")
        bagian = bagian_kiri + ["0"] * jumlah_nol + bagian_kanan
    else:
        bagian = teks.split(":")

    if len(bagian) != 8:
        raise ValueError("IPv6 harus terdiri dari 8 bagian, contoh 2001:db8::1")

    angka = 0
    for b in bagian:
        if b == "" or len(b) > 4:
            raise ValueError("Setiap bagian IPv6 maksimal 4 karakter hex")
        for huruf in b:
            if huruf not in "0123456789abcdefABCDEF":
                raise ValueError("IPv6 hanya boleh berisi angka 0-9 dan huruf a-f")
        angka = angka * 65536 + int(b, 16)
    return angka


def ipv6_ke_teks(angka):
    # Ubah angka menjadi 8 bagian hex (bentuk lengkap)
    bagian = []
    for i in range(8):
        bagian.append(format(angka % 65536, "04x"))
        angka = angka // 65536
    bagian.reverse()
    return ":".join(bagian)

# ---------- Class ----------

class SubnetCalculator:
    # Class induk: berisi hal yang sama untuk IPv4 dan IPv6.
    def __init__(self, angka, prefix, panjang_bit):
        self.__angka = angka              # atribut private
        self.__panjang_bit = panjang_bit  # 32 untuk IPv4, 128 untuk IPv6
        self.__prefix = 0
        self.set_prefix(prefix)           # lewat setter supaya prefix divalidasi

    # Getter
    def get_angka(self):
        return self.__angka

    def get_prefix(self):
        return self.__prefix

    # Setter (ada validasi)
    def set_prefix(self, prefix):
        if prefix < 0 or prefix > self.__panjang_bit:
            raise ValueError("Prefix harus 0 sampai " + str(self.__panjang_bit))
        self.__prefix = prefix

    def jumlah_alamat(self):
        # Banyak alamat dalam satu jaringan = 2 pangkat (bit host)
        return 2 ** (self.__panjang_bit - self.__prefix)

    def alamat_network(self):
        # Bulatkan ke bawah sesuai ukuran jaringan
        ukuran = self.jumlah_alamat()
        return (self.__angka // ukuran) * ukuran


class IPv4Calculator(SubnetCalculator):
    # Anak dari SubnetCalculator, khusus IPv4
    def __init__(self, teks, prefix):
        super().__init__(baca_ipv4(teks), prefix, 32)

    def hasil_tabel(self):
        # Hasil IP Calculator IPv4 dalam bentuk baris tabel
        total = self.jumlah_alamat()
        network = self.alamat_network()
        broadcast = network + total - 1
        mask = 2 ** 32 - total

        if self.get_prefix() >= 31:      # /31 dan /32 tidak punya network & broadcast terpisah
            host_pertama = network
            host_terakhir = broadcast
            jumlah_host = total
        else:
            host_pertama = network + 1
            host_terakhir = broadcast - 1
            jumlah_host = total - 2

        return [
            ["Alamat IP", ipv4_ke_teks(self.get_angka())],
            ["Prefix", "/" + str(self.get_prefix())],
            ["Subnet Mask", ipv4_ke_teks(mask)],
            ["Network Address", ipv4_ke_teks(network)],
            ["Broadcast Address", ipv4_ke_teks(broadcast)],
            ["Host Pertama", ipv4_ke_teks(host_pertama)],
            ["Host Terakhir", ipv4_ke_teks(host_terakhir)],
            ["Jumlah Host", str(jumlah_host)],
        ]

    def bagi_subnet(self, jumlah):
        # Bagi jaringan menjadi beberapa subnet berukuran sama
        if jumlah < 2 or jumlah > 16:
            raise ValueError("Jumlah subnet harus 2 sampai 16")

        # Cari berapa bit tambahan agar 2^bit >= jumlah subnet
        bit_tambahan = 0
        while 2 ** bit_tambahan < jumlah:
            bit_tambahan += 1

        prefix_baru = self.get_prefix() + bit_tambahan
        if prefix_baru > 30:
            raise ValueError("Jumlah subnet terlalu banyak, prefix baru melebihi /30")

        ukuran = 2 ** (32 - prefix_baru)
        network = self.alamat_network()
        baris = []
        for i in range(jumlah):
            awal = network + i * ukuran
            akhir = awal + ukuran - 1
            baris.append([
                i + 1,
                ipv4_ke_teks(awal),
                "/" + str(prefix_baru),
                ipv4_ke_teks(awal + 1),
                ipv4_ke_teks(akhir - 1),
                ipv4_ke_teks(akhir),
                ukuran - 2,
            ])
        return baris


class IPv6Calculator(SubnetCalculator):
    # Anak dari SubnetCalculator, khusus IPv6
    def __init__(self, teks, prefix):
        super().__init__(baca_ipv6(teks), prefix, 128)

    def hasil_tabel(self):
        network = self.alamat_network()
        terakhir = network + self.jumlah_alamat() - 1
        return [
            ["Alamat IP", ipv6_ke_teks(self.get_angka())],
            ["Prefix", "/" + str(self.get_prefix())],
            ["Network (Alamat Pertama)", ipv6_ke_teks(network)],
            ["Alamat Terakhir", ipv6_ke_teks(terakhir)],
            ["Jumlah Alamat", str(self.jumlah_alamat())],
        ]


# ---------- Kebutuhan host ----------

def hitung_kebutuhan_host(jumlah_host):
    # Cari prefix terkecil yang cukup untuk jumlah host yang dibutuhkan
    if jumlah_host < 1 or jumlah_host > 4294967294:
        raise ValueError("Jumlah host harus 1 sampai 4294967294")

    bit_host = 2
    while 2 ** bit_host - 2 < jumlah_host:   # dikurangi 2 (network & broadcast)
        bit_host += 1

    ukuran = 2 ** bit_host
    return [
        ["Host Dibutuhkan", str(jumlah_host)],
        ["Bit Host", str(bit_host)],
        ["Prefix", "/" + str(32 - bit_host)],
        ["Subnet Mask", ipv4_ke_teks(2 ** 32 - ukuran)],
        ["Jumlah Alamat", str(ukuran)],
        ["Host Tersedia", str(ukuran - 2)],
    ]