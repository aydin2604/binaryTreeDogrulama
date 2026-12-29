# Binary Tree Türü Doğrulama Motoru

Ağaç tabanlı indeks ve heap yapılarının şeklini denetleyen, masaüstü arayüzü ve komut satırı olan araç (BLM203 bireysel ödevi).

## Problem ve amaç
Gece bakımında heap dosyasının complete, bazı indekslerin full, bazılarının balanced olup olmadığı kontrol edilir.
Araç, koşulu bozan ilk düğümü derinlik ve yükseklik bilgisiyle raporlar.
Gerçek disk biçimi okunmaz; ağaç, sentetik bir JSON dosyasından yüklenir.

## Teknoloji
Python 3 (3.13 ve 3.14 ile çalıştırıldı), yalnızca standart kütüphane.

## Çalışma akışı
JSON oku -> yapı kontrolü (kayıp işaretçi, döngü, paylaşılan düğüm, yetim) -> derinlik/yükseklik -> full, complete, balanced -> türe göre karar

## Kurulum ve çalıştırma
Kurulum gerekmez. Proje klasöründe:

    python arayuz.py      # masaüstü arayüzü: dosya seç, tür seç, Denetle
    python agac_denetim.py heap_bozuk.json --tur heap
    python testler.py     # 14 uçtan uca test, ornekler/ klasörünü üretir
    python deney.py       # sınır ve rastgele ağaç testleri, sonuclar.csv
    python olcum.py       # süre ve bellek ölçümü, olcum.csv

`--tur`: heap (complete), full-index (full), balanced-index (balanced)

Çıkış kodu: 0 sağlıklı, 1 bozuk, 2 girdi hatası

## Örnek girdi
    {"root": "A", "nodes": {"A": ["B", "C"], "B": ["D", null], "C": ["F", "G"],
     "D": [null, null], "F": [null, null], "G": [null, null]}}

## Örnek çıktı
```
Düğüm sayısı: 6, ağaç yüksekliği: 2
  complete : HAYIR (ziyaret: 3) -> düğüm C, derinlik 1, yükseklik 1: boşluktan sonra düğüm var (F)
  full     : HAYIR (ziyaret: 2) -> düğüm B, derinlik 1, yükseklik 1: tek çocuklu düğüm
  balanced : EVET (ziyaret: 6)
Karar (heap, zorunlu koşul: complete): BOZUK
```
