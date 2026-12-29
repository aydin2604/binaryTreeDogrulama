"""Binary tree "sağlık kontrolü" aracı.

Tanımlar
  derinlik : kökten düğüme kenar sayısı (kök = 0)
  yükseklik: düğümden en uzak yaprağa kenar sayısı (yaprak = 0, boş ağaç = -1)
  full     : her düğümün 0 veya 2 çocuğu var
  complete : son seviye hariç tüm seviyeler dolu, son seviye soldan sağa dolu
  balanced : HER düğümde |yükseklik(sol) - yükseklik(sağ)| <= 1
Boş ağaç üç koşulu da sağlar.

Kullanım: python agac_denetim.py dosya.json --tur heap
Dosya biçimi: {"root": "A", "nodes": {"A": ["B", "C"], "B": [null, null], "C": [null, null]}}
"""
import argparse
import json
import sys
from collections import deque


class Node:
    __slots__ = ("id", "left", "right")

    def __init__(self, id, left=None, right=None):
        self.id, self.left, self.right = id, left, right


class Sonuc:
    def __init__(self, gecerli, ziyaret, dugum=None, neden=""):
        self.gecerli = gecerli    # koşul sağlanıyor mu
        self.ziyaret = ziyaret    # işlenen düğüm sayısı
        self.dugum = dugum        # ilk ihlalin görüldüğü düğüm
        self.neden = neden


class BozukYapi(Exception):
    """Döngü, paylaşılan düğüm veya kayıp işaretçi: yapı ağaç bile değil."""


# ---------------- Yapı kontrolü ve ölçüler ----------------

def yapi_kontrol(root):
    """Döngü / iki ebeveynli düğüm arar. Diğer fonksiyonlardan ÖNCE çağrılmalı."""
    if root is None:
        return
    gorulen, yigin = {id(root)}, [root]
    while yigin:
        d = yigin.pop()
        for c in (d.left, d.right):
            if c is None:
                continue
            if id(c) in gorulen:
                raise BozukYapi(f"{c.id} düğümüne birden fazla yoldan ulaşılıyor")
            gorulen.add(id(c))
            yigin.append(c)


def derinlik_yukseklik(root):
    """{düğüm: (derinlik, yükseklik)} döndürür. Özyinelemesiz, O(n)."""
    sira = [(root, 0)] if root else []
    for d, der in sira:                       # liste büyürken gezilir (BFS)
        for c in (d.left, d.right):
            if c:
                sira.append((c, der + 1))
    yuk, bilgi = {None: -1}, {}
    for d, der in reversed(sira):             # çocuklar ebeveynden önce
        yuk[d] = 1 + max(yuk[d.left], yuk[d.right])
        bilgi[d] = (der, yuk[d])
    return bilgi


# ---------------- Üç ayrı denetim fonksiyonu ----------------

def full_mu(root):
    """Ön sıra gezinme; ilk tek çocuklu düğümde durur."""
    yigin, z = [root] if root else [], 0
    while yigin:
        d = yigin.pop()
        z += 1
        if (d.left is None) != (d.right is None):
            return Sonuc(False, z, d, "tek çocuklu düğüm")
        if d.left:
            yigin += (d.right, d.left)
    return Sonuc(True, z)


def complete_mi(root):
    """Seviye sıralı gezinme; bir boşluktan sonra düğüm gelirse ihlal."""
    kuyruk = deque([(root, None)] if root else [])
    bosluk, z = False, 0
    while kuyruk:
        d, _ = kuyruk.popleft()
        z += 1
        for c in (d.left, d.right):
            if c is None:
                bosluk = True
            elif bosluk:
                return Sonuc(False, z, d, f"boşluktan sonra düğüm var ({c.id})")
            else:
                kuyruk.append((c, d))
    return Sonuc(True, z)


def balanced_mi(root):
    """Son sıra (post-order) gezinme: yükseklik aşağıdan yukarı, O(n)."""
    yuk, z = {None: -1}, 0
    yigin = [(root, False)] if root else []
    while yigin:
        d, cocuklar_hazir = yigin.pop()
        if not cocuklar_hazir:
            yigin.append((d, True))
            if d.right:
                yigin.append((d.right, False))
            if d.left:
                yigin.append((d.left, False))
            continue
        z += 1
        sol, sag = yuk[d.left], yuk[d.right]
        if abs(sol - sag) > 1:
            return Sonuc(False, z, d, f"sol yükseklik {sol}, sağ yükseklik {sag}")
        yuk[d] = 1 + max(sol, sag)
    return Sonuc(True, z)


def balanced_naif(root):
    """Karşılaştırma için: yüksekliği her düğümde baştan hesaplar (dengeli ağaçta O(n log n))."""
    z = 0

    def yukseklik(d):
        nonlocal z
        en_buyuk, yigin = -1, [(d, 0)] if d else []
        while yigin:
            x, k = yigin.pop()
            z += 1
            en_buyuk = max(en_buyuk, k)
            for c in (x.left, x.right):
                if c:
                    yigin.append((c, k + 1))
        return en_buyuk

    yigin = [root] if root else []
    while yigin:
        d = yigin.pop()
        if abs(yukseklik(d.left) - yukseklik(d.right)) > 1:
            return Sonuc(False, z, d, "yükseklik farkı > 1")
        yigin += [c for c in (d.right, d.left) if c]
    return Sonuc(True, z)


# ---------------- Denetim raporu ----------------

KURALLAR = {"heap": ("complete", complete_mi),
            "full-index": ("full", full_mu),
            "balanced-index": ("balanced", balanced_mi)}


def rapor(root, tur):
    """(sağlıklı mı, rapor metni) döndürür."""
    try:
        yapi_kontrol(root)
    except BozukYapi as e:
        return False, f"BOZUK (yapısal): {e}"
    bilgi = derinlik_yukseklik(root)
    satirlar = [f"Düğüm sayısı: {len(bilgi)}, ağaç yüksekliği: {bilgi[root][1] if root else -1}"]
    sonuclar = {ad: f(root) for ad, f in KURALLAR.values()}
    for ad, s in sonuclar.items():
        satir = f"  {ad:9s}: {'EVET' if s.gecerli else 'HAYIR'} (ziyaret: {s.ziyaret})"
        if not s.gecerli:
            der, yuk = bilgi[s.dugum]
            satir += f" -> düğüm {s.dugum.id}, derinlik {der}, yükseklik {yuk}: {s.neden}"
        satirlar.append(satir)
    zorunlu = KURALLAR[tur][0]
    saglikli = sonuclar[zorunlu].gecerli
    satirlar.append(f"Karar ({tur}, zorunlu koşul: {zorunlu}): {'SAĞLIKLI' if saglikli else 'BOZUK'}")
    return saglikli, "\n".join(satirlar)


def yukle(yol):
    with open(yol, encoding="utf-8") as f:
        veri = json.load(f)
    dugumler = {k: Node(k) for k in veri["nodes"]}

    def bul(k):
        if k is None:
            return None
        if k not in dugumler:
            raise BozukYapi(f"kayıp işaretçi: {k}")
        return dugumler[k]

    for k, (sol, sag) in veri["nodes"].items():
        dugumler[k].left, dugumler[k].right = bul(sol), bul(sag)
    root = bul(veri["root"])
    yapi_kontrol(root)
    ulasilan = len(derinlik_yukseklik(root))
    if ulasilan != len(dugumler):
        raise BozukYapi(f"{len(dugumler) - ulasilan} düğüme kökten ulaşılamıyor (yetim)")
    return root


def main():
    p = argparse.ArgumentParser(description="Ağaç sağlık kontrolü")
    p.add_argument("dosya")
    p.add_argument("--tur", choices=KURALLAR, required=True)
    a = p.parse_args()
    try:
        saglikli, metin = rapor(yukle(a.dosya), a.tur)
    except BozukYapi as e:
        saglikli, metin = False, f"BOZUK (yapısal): {e}"
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f"GİRDİ HATASI: {type(e).__name__}: {e}")
        sys.exit(2)
    print(metin)
    sys.exit(0 if saglikli else 1)   # 0 sağlıklı, 1 bozuk, 2 girdi hatası


if __name__ == "__main__":
    main()
