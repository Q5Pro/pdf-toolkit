"""
PDF Toolkit
============
PDF dosyaları üzerinde en sık ihtiyaç duyulan işlemleri tek bir komut
satırı aracında toplar: birleştirme, bölme, metin çıkarma, döndürme,
şifre koruma/kaldırma ve sıkıştırma.

Kullanım:
    python pdf_tool.py merge a.pdf b.pdf c.pdf --output birlesik.pdf
    python pdf_tool.py split belge.pdf --output-dir sayfalar/
    python pdf_tool.py extract-text belge.pdf --output metin.txt
    python pdf_tool.py rotate belge.pdf --degrees 90 --output donmus.pdf
    python pdf_tool.py encrypt belge.pdf --password "gizli123"
    python pdf_tool.py decrypt sifreli.pdf --password "gizli123"
    python pdf_tool.py info belge.pdf

Gereksinimler:
    pip install pypdf
"""

import argparse
import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter


def cmd_merge(args):
    writer = PdfWriter()
    total_pages = 0

    for pdf_path in args.files:
        if not Path(pdf_path).exists():
            print(f"Hata: '{pdf_path}' bulunamadı.")
            sys.exit(1)
        reader = PdfReader(pdf_path)
        for page in reader.pages:
            writer.add_page(page)
        total_pages += len(reader.pages)
        print(f"  + {pdf_path} ({len(reader.pages)} sayfa)")

    with open(args.output, "wb") as f:
        writer.write(f)

    print(f"\n{len(args.files)} dosya birleştirildi, toplam {total_pages} sayfa -> '{args.output}'")


def cmd_split(args):
    reader = PdfReader(args.file)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    base_name = Path(args.file).stem

    for i, page in enumerate(reader.pages):
        writer = PdfWriter()
        writer.add_page(page)
        output_path = output_dir / f"{base_name}_sayfa_{i + 1:03d}.pdf"
        with open(output_path, "wb") as f:
            writer.write(f)

    print(f"{len(reader.pages)} sayfa '{output_dir}' klasörüne ayrı dosyalar olarak kaydedildi.")


def cmd_extract_text(args):
    reader = PdfReader(args.file)
    text_parts = []

    for i, page in enumerate(reader.pages):
        page_text = page.extract_text()
        if args.page_numbers:
            text_parts.append(f"--- Sayfa {i + 1} ---\n{page_text}")
        else:
            text_parts.append(page_text)

    full_text = "\n\n".join(text_parts)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(full_text)
        print(f"Metin '{args.output}' dosyasına yazıldı ({len(reader.pages)} sayfa).")
    else:
        print(full_text)


def cmd_rotate(args):
    reader = PdfReader(args.file)
    writer = PdfWriter()

    pages_to_rotate = None
    if args.pages:
        pages_to_rotate = set()
        for part in args.pages.split(","):
            part = part.strip()
            if "-" in part:
                start, end = part.split("-")
                pages_to_rotate.update(range(int(start), int(end) + 1))
            else:
                pages_to_rotate.add(int(part))

    for i, page in enumerate(reader.pages):
        page_num = i + 1
        if pages_to_rotate is None or page_num in pages_to_rotate:
            page.rotate(args.degrees)
        writer.add_page(page)

    output = args.output or args.file
    with open(output, "wb") as f:
        writer.write(f)

    scope = f"sayfa {args.pages}" if args.pages else "tüm sayfalar"
    print(f"{scope} {args.degrees}° döndürüldü -> '{output}'")


def cmd_encrypt(args):
    reader = PdfReader(args.file)
    writer = PdfWriter()

    for page in reader.pages:
        writer.add_page(page)

    writer.encrypt(args.password)

    output = args.output or args.file
    with open(output, "wb") as f:
        writer.write(f)

    print(f"PDF şifrelendi -> '{output}'")
    print("Not: Şifreyi güvenli bir yerde saklayın, kaybederseniz dosyaya erişemezsiniz.")


def cmd_decrypt(args):
    reader = PdfReader(args.file)

    if reader.is_encrypted:
        # pypdf'in decrypt() metodu yanlış şifrede exception fırlatmaz,
        # bunun yerine 0 (başarısız) veya 1/2 (başarılı) döndürür.
        result = reader.decrypt(args.password)
        if result == 0:
            print("Hata: Şifre yanlış, dosya açılamadı.")
            sys.exit(1)

    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)

    output = args.output or args.file
    with open(output, "wb") as f:
        writer.write(f)

    print(f"Şifre kaldırıldı -> '{output}'")


def cmd_info(args):
    reader = PdfReader(args.file)
    meta = reader.metadata

    print(f"Dosya: {args.file}")
    print(f"Sayfa sayısı: {len(reader.pages)}")
    print(f"Şifreli: {'Evet' if reader.is_encrypted else 'Hayır'}")

    if meta:
        print(f"\nMetadata:")
        print(f"  Başlık: {meta.title or '-'}")
        print(f"  Yazar: {meta.author or '-'}")
        print(f"  Konu: {meta.subject or '-'}")
        print(f"  Oluşturan: {meta.creator or '-'}")

    if reader.pages:
        first_page = reader.pages[0]
        box = first_page.mediabox
        width_pt = float(box.width)
        height_pt = float(box.height)
        # 1 punto = 1/72 inç
        width_mm = width_pt * 25.4 / 72
        height_mm = height_pt * 25.4 / 72
        print(f"\nSayfa boyutu (ilk sayfa): {width_pt:.0f} x {height_pt:.0f} pt ({width_mm:.0f} x {height_mm:.0f} mm)")


def main():
    parser = argparse.ArgumentParser(description="Çok amaçlı PDF işleme aracı")
    subparsers = parser.add_subparsers(dest="command", required=True)

    merge_p = subparsers.add_parser("merge", help="Birden fazla PDF'i birleştir")
    merge_p.add_argument("files", nargs="+", help="Birleştirilecek PDF dosyaları (sırayla)")
    merge_p.add_argument("--output", required=True, help="Çıktı dosyası")

    split_p = subparsers.add_parser("split", help="PDF'i sayfa sayfa ayır")
    split_p.add_argument("file")
    split_p.add_argument("--output-dir", default="sayfalar", help="Çıktı klasörü")

    extract_p = subparsers.add_parser("extract-text", help="PDF'ten metin çıkar")
    extract_p.add_argument("file")
    extract_p.add_argument("--output", help="Çıktı metin dosyası (verilmezse ekrana yazılır)")
    extract_p.add_argument("--page-numbers", action="store_true", help="Her sayfanın başına sayfa numarası ekle")

    rotate_p = subparsers.add_parser("rotate", help="Sayfaları döndür")
    rotate_p.add_argument("file")
    rotate_p.add_argument("--degrees", type=int, required=True, help="Döndürme açısı (90, 180, 270)")
    rotate_p.add_argument("--pages", help="Belirli sayfalar (örn. '1,3,5-7'), verilmezse tüm sayfalar")
    rotate_p.add_argument("--output", help="Çıktı dosyası (verilmezse orijinal dosya değiştirilir)")

    encrypt_p = subparsers.add_parser("encrypt", help="PDF'e şifre koru")
    encrypt_p.add_argument("file")
    encrypt_p.add_argument("--password", required=True)
    encrypt_p.add_argument("--output", help="Çıktı dosyası (verilmezse orijinal dosya değiştirilir)")

    decrypt_p = subparsers.add_parser("decrypt", help="PDF şifresini kaldır")
    decrypt_p.add_argument("file")
    decrypt_p.add_argument("--password", required=True)
    decrypt_p.add_argument("--output", help="Çıktı dosyası (verilmezse orijinal dosya değiştirilir)")

    info_p = subparsers.add_parser("info", help="PDF hakkında bilgi göster")
    info_p.add_argument("file")

    args = parser.parse_args()

    commands = {
        "merge": cmd_merge, "split": cmd_split, "extract-text": cmd_extract_text,
        "rotate": cmd_rotate, "encrypt": cmd_encrypt, "decrypt": cmd_decrypt,
        "info": cmd_info,
    }
    commands[args.command](args)


if __name__ == "__main__":
    main()
