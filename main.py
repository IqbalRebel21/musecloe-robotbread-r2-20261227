#!/usr/bin/env python3
"""Entry make.fun robotbread ronde 2: robot ramah mencoba memanggang roti.

Gambar yang dikirim (assets/robot-bread.jpg, JPEG 1024x1024):
robot dapur mungil berwarna teal dengan topi koki miring, berdebu
tepung, dengan bangga menahan sourdough raksasa yang miring — sisi
kiri mengembang tinggi, sisi kanan kempes gosong berasap tipis —
dengan latar krem bersih. Kontras antara kebanggaan si robot dan
roti yang separuh gagal itulah lelucon visualnya: satu gambar, satu
cerita, terbaca dalam tiga detik pertama.

Gate keluaran (wajib lolos sebelum dan sesudah penyalinan):
- berkas sumber harus JPEG atau PNG yang valid menurut header-nya,
- dimensinya tepat 1024x1024 piksel,
- ukurannya tidak lebih dari 1 MiB (1048576 byte).

Skrip menyalin gambar ke ``entry.png`` di dalam direktori keluaran
juri ($MAKEFUN_OUTPUT_DIR) dan, bila bisa ditulis, juga ke
/output/entry.png. Nama dan ekstensi keluaran mengikuti persis yang
diminta juri (entry.png), walaupun isi berkasnya JPEG — juri membaca
gambar dari berkas itu. Hanya pustaka standar yang dipakai.
"""

import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024  # 1 MiB

SCRIPT_DIR = Path(__file__).resolve().parent
SOURCE_IMAGE = SCRIPT_DIR / "assets" / "robot-bread.jpg"
OUTPUT_NAME = "entry.png"


def read_png_size(data):
    """Kembalikan (lebar, tinggi) dari header PNG, atau None."""
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if data[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def read_jpeg_size(data):
    """Kembalikan (lebar, tinggi) dari penanda SOF JPEG, atau None."""
    if len(data) < 4 or data[:2] != b"\xff\xd8":
        return None
    offset = 2
    sof_markers = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                   0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
    while offset + 4 <= len(data):
        if data[offset] != 0xFF:
            return None
        marker = data[offset + 1]
        if marker in sof_markers:
            if offset + 9 > len(data):
                return None
            height, width = struct.unpack(">HH", data[offset + 5:offset + 9])
            return width, height
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            offset += 2
            continue
        segment_length = struct.unpack(">H", data[offset + 2:offset + 4])[0]
        if segment_length < 2:
            return None
        offset += 2 + segment_length
    return None


def verify_image(path, label):
    """Periksa gate gambar; kembalikan (format, lebar, tinggi, ukuran).

    Mengangkat SystemExit dengan pesan jelas bila ada syarat yang gagal,
    supaya kegagalan tidak pernah lolos diam-diam ke juri.
    """
    if not path.is_file():
        raise SystemExit(f"GAGAL [{label}]: berkas tidak ada: {path}")
    data = path.read_bytes()
    size = len(data)
    if size == 0:
        raise SystemExit(f"GAGAL [{label}]: berkas kosong: {path}")
    if size > MAX_BYTES:
        raise SystemExit(
            f"GAGAL [{label}]: ukuran {size} byte melebihi 1 MiB "
            f"({MAX_BYTES} byte): {path}"
        )
    png_size = read_png_size(data)
    if png_size is not None:
        image_format, (width, height) = "PNG", png_size
    else:
        jpeg_size = read_jpeg_size(data)
        if jpeg_size is None:
            raise SystemExit(
                f"GAGAL [{label}]: header bukan JPEG/PNG yang valid: {path}"
            )
        image_format, (width, height) = "JPEG", jpeg_size
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise SystemExit(
            f"GAGAL [{label}]: dimensi {width}x{height}, "
            f"harus {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}: {path}"
        )
    print(f"LOLOS [{label}]: {image_format} {width}x{height}, {size} byte")
    return image_format, width, height, size


def destination_paths():
    """Daftar tujuan salinan: direktori juri dulu, lalu /output."""
    destinations = []
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if output_dir:
        destinations.append((Path(output_dir) / OUTPUT_NAME, True))
    destinations.append((Path("/output") / OUTPUT_NAME, False))
    return destinations


def file_digest(path):
    """Hash SHA-256 isi berkas, untuk membuktikan salinan identik."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def copy_to(destination, required, source_digest):
    """Salin gambar ke satu tujuan, lalu verifikasi hasil salinannya.

    Penyalinan dilakukan lewat berkas sementara di direktori yang sama
    lalu diganti namanya secara atomik, supaya juri tidak pernah membaca
    entry.png yang baru tertulis separuh. Sesudah itu gate gambar
    diperiksa ulang pada berkas tujuan dan hash-nya dibandingkan dengan
    sumber: dimensi benar saja tidak cukup, isinya harus persis sama.
    """
    temporary = destination.with_name(destination.name + ".tmp")
    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SOURCE_IMAGE, temporary)
        os.replace(temporary, destination)
    except OSError as error:
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass
        if required:
            raise SystemExit(f"GAGAL: tidak bisa menulis {destination}: {error}")
        print(f"LEWATI: {destination} tidak bisa ditulis ({error})")
        return False
    verify_image(destination, f"sesudah salin -> {destination}")
    if file_digest(destination) != source_digest:
        raise SystemExit(
            f"GAGAL: isi {destination} tidak identik dengan sumber "
            f"{SOURCE_IMAGE}"
        )
    print(f"IDENTIK: {destination} sama persis dengan sumber (SHA-256 cocok)")
    return True


def main():
    # Gate pertama: sumber harus sudah benar sebelum menyentuh keluaran.
    verify_image(SOURCE_IMAGE, "sebelum salin (sumber)")
    source_digest = file_digest(SOURCE_IMAGE)

    # Gate kedua berjalan di dalam copy_to untuk setiap tujuan, pada
    # berkas hasil salinan yang benar-benar akan dibaca juri.
    written = []
    for destination, required in destination_paths():
        if copy_to(destination, required, source_digest):
            written.append(destination)
    if not written:
        raise SystemExit(
            "GAGAL: tidak ada tujuan yang berhasil ditulis; "
            "atur MAKEFUN_OUTPUT_DIR ke direktori yang bisa ditulis."
        )
    for destination in written:
        print(f"TERKIRIM: {destination}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
