# 📄 PDF Toolkit

PDF dosyaları üzerinde en sık ihtiyaç duyulan işlemleri tek bir komut
satırı aracında toplar: birleştirme, bölme, metin çıkarma, döndürme,
şifre koruma/kaldırma.

## Özellikler

- 🔗 `merge` — Birden fazla PDF'i sırayla birleştirme
- ✂️ `split` — PDF'i sayfa sayfa ayrı dosyalara bölme
- 📝 `extract-text` — Metni çıkarma (sayfa numaralı veya numarasız)
- 🔄 `rotate` — Tüm sayfaları veya belirli sayfaları döndürme
- 🔒 `encrypt` / `decrypt` — Şifre koruma ekleme/kaldırma
- ℹ️ `info` — Sayfa sayısı, metadata, boyut bilgisi

## Kurulum

```bash
pip install -r requirements.txt
```

## Kullanım

```bash
# Birleştirme
python pdf_tool.py merge bolum1.pdf bolum2.pdf bolum3.pdf --output kitap.pdf

# Bölme (her sayfa ayrı dosya olur)
python pdf_tool.py split kitap.pdf --output-dir sayfalar/

# Metin çıkarma
python pdf_tool.py extract-text rapor.pdf --output rapor.txt --page-numbers

# Döndürme (tüm sayfalar)
python pdf_tool.py rotate taranmis.pdf --degrees 90 --output duzeltilmis.pdf

# Döndürme (sadece belirli sayfalar)
python pdf_tool.py rotate belge.pdf --degrees 180 --pages "1,3,5-7" --output duzeltilmis.pdf

# Şifre koruma ekleme
python pdf_tool.py encrypt gizli.pdf --password "guvenliSifre123"

# Şifre kaldırma
python pdf_tool.py decrypt gizli.pdf --password "guvenliSifre123" --output acik.pdf

# Bilgi görüntüleme
python pdf_tool.py info belge.pdf
```

| Komut | Açıklama |
|---|---|
| `merge <dosyalar...> --output <çıktı>` | PDF'leri birleştir |
| `split <dosya> --output-dir <klasör>` | Sayfa sayfa ayır |
| `extract-text <dosya> [--output <txt>] [--page-numbers]` | Metin çıkar |
| `rotate <dosya> --degrees <90\|180\|270> [--pages <liste>]` | Döndür |
| `encrypt <dosya> --password <şifre>` | Şifrele |
| `decrypt <dosya> --password <şifre>` | Şifreyi kaldır |
| `info <dosya>` | Bilgi göster |

## Nasıl çalışır?

Araç, [pypdf](https://pypdf.readthedocs.io/) kütüphanesini kullanır.
Şifre çözme işleminde, pypdf'in `decrypt()` metodu yanlış şifrede
exception fırlatmak yerine `0` döndürür — araç bu durumu yakalayıp
kullanıcıya anlaşılır bir hata mesajı gösterir (ham Python hata izi
yerine).

## Lisans

MIT


---

> Made in [discord.gg/codeshare](https://discord.gg/codeshare) · [astra-dev.com.tr](https://astra-dev.com.tr)
