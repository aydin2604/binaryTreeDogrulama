"""Deneyler: sınır ağaçları + rastgele ağaçlar; doğruluk, ziyaret sayısı, süre."""
import csv, random, statistics, sys, time
from agac_denetim import (Node, full_mu, complete_mi, balanced_mi, balanced_naif,
                          yapi_kontrol, BozukYapi)

# ---------- Ağaç üreticileri (indeks: kök 1, çocuklar 2i ve 2i+1) ----------
def kur(indeksler):
    d = {i: Node(i) for i in indeksler}
    for i, n in d.items():
        n.left, n.right = d.get(2 * i), d.get(2 * i + 1)
    return d.get(1)

def tam(n):
    return set(range(1, n + 1))

def zincir(n):
    root = None
    for i in range(n, 0, -1):
        root = Node(i, left=root)
    return root

def rastgele(n, rng):
    """Boş çocuk yuvalarından rastgele birine ekler."""
    if n == 0:
        return None
    s, yuva = {1}, [2, 3]
    while len(s) < n:
        i = yuva.pop(rng.randrange(len(yuva)))
        s.add(i)
        yuva += (2 * i, 2 * i + 1)
    return kur(s)

def rastgele_full(n, rng):
    s, yaprak = {1}, [1]
    while len(s) + 2 <= n:
        i = yaprak.pop(rng.randrange(len(yaprak)))
        for c in (2 * i, 2 * i + 1):
            s.add(c); yaprak.append(c)
    return kur(s)

# ---------- Referans (oracle): tanımdan bağımsız, basit ama yavaş ----------
def oracle(root):
    indeks, full, bal = [], True, True
    def gez(d, i):
        nonlocal full, bal
        if d is None:
            return -1
        indeks.append(i)
        full &= (d.left is None) == (d.right is None)
        a, b = gez(d.left, 2 * i), gez(d.right, 2 * i + 1)
        bal &= abs(a - b) <= 1
        return 1 + max(a, b)
    gez(root, 1)
    comp = sorted(indeks) == list(range(1, len(indeks) + 1))
    return (full, comp, bal)

FONK = (full_mu, complete_mi, balanced_mi)
def siniflandir(root):
    return tuple(f(root).gecerli for f in FONK)

# ---------- 1) Elle beklenen değer verilmiş sınır ağaçları ----------
T, F = True, False
SINIR = [  # ad, ağaç, (full, complete, balanced)
    ("bos agac",                     None,                              (T, T, T)),
    ("tek dugum",                    kur({1}),                          (T, T, T)),
    ("sadece sol cocuk",             kur({1, 2}),                       (F, T, T)),
    ("sadece sag cocuk",             kur({1, 3}),                       (F, F, T)),
    ("3 dugumlu zincir",             kur({1, 2, 4}),                    (F, F, F)),
    ("kusursuz 15",                  kur(tam(15)),                      (T, T, T)),
    ("kusursuz 15, son yaprak yok",  kur(tam(14)),                      (F, T, T)),
    ("kusursuz 15, ilk yaprak yok",  kur(tam(15) - {8}),                (F, F, T)),
    ("son seviyede tek bosluk",      kur(tam(12) - {11}),               (F, F, T)),
    ("ust seviyede delik",           kur({1, 2, 3, 4, 6, 7}),           (F, F, T)),
    ("full ama complete degil",      kur({1, 2, 3, 6, 7}),              (T, F, T)),
    ("full ama balanced degil",      kur({1, 2, 3, 6, 7, 14, 15}),      (T, F, F)),
    ("yukseklik farki tam 1",        kur({1, 2, 3, 4, 5}),              (T, T, T)),
    ("yukseklik farki tam 2",        kur({1, 2, 3, 4, 5, 8, 9}),        (T, F, F)),
    ("kok dengeli, alt dugum degil", kur({1, 2, 3, 4, 7, 8, 15}),       (F, F, F)),
]

def dogruluk():
    print("== Sinir agaclari (full, complete, balanced) ==")
    hata = 0
    for ad, r, beklenen in SINIR:
        sonuc = siniflandir(r)
        ok = sonuc == beklenen == oracle(r) and balanced_naif(r).gecerli == beklenen[2]
        hata += not ok
        yaz = lambda t: "".join("E" if x else "H" for x in t)
        print(f"  {ad:30s} beklenen={yaz(beklenen)} bulunan={yaz(sonuc)} {'OK' if ok else 'HATA'}")

    # Yapısal bozukluklar: döngü ve paylaşılan düğüm
    a, b = Node("A"), Node("B"); a.left = b; b.left = a
    c = Node("C"); p = Node("P", c, c)
    for ad, r in (("dongu", a), ("paylasilan dugum", p)):
        try:
            yapi_kontrol(r); hata += 1; print(f"  {ad}: HATA, yakalanmadi")
        except BozukYapi:
            print(f"  {ad:30s} yapisal bozukluk yakalandi OK")
    print(f"Sinir testlerinde hata: {hata}")

    print("\n== Rastgele agaclar, oracle ile karsilastirma ==")
    rng = random.Random(42)
    aileler = {
        "rastgele sekil": lambda n: rastgele(n, rng),
        "rastgele full":  lambda n: rastgele_full(n, rng),
        "complete":       lambda n: kur(tam(n)),
        "complete, 1 yaprak tasinmis": lambda n: tasi(n, rng),
    }
    for ad, uret in aileler.items():
        yanlis, poz = 0, [0, 0, 0]
        for _ in range(2000):
            r = uret(rng.randint(1, 40))
            beklenen = oracle(r)
            yanlis += siniflandir(r) != beklenen or balanced_naif(r).gecerli != beklenen[2]
            poz = [p + x for p, x in zip(poz, beklenen)]
        print(f"  {ad:30s} 2000 agac, dogruluk %{100*(2000-yanlis)/2000:.1f}, "
              f"EVET sayilari full/complete/balanced = {poz}")
        hata += yanlis

    # Küçük boyutlarda TÜM ağaç şekilleri
    def sekiller(n, i=1):
        if n == 0:
            yield frozenset(); return
        for k in range(n):
            for s in sekiller(k, 2 * i):
                for t in sekiller(n - 1 - k, 2 * i + 1):
                    yield s | t | {i}
    adet = yanlis = 0
    for n in range(11):
        for s in sekiller(n):
            r = kur(s); adet += 1
            yanlis += siniflandir(r) != oracle(r)
    print(f"\n== Tum sekiller (n<=10) == {adet} agac, hatali: {yanlis}")
    return hata + yanlis

def tasi(n, rng):
    """Complete ağaçta son yaprağı rastgele başka bir boş yuvaya taşır."""
    s = tam(n)
    if n > 1:
        s.remove(n)
        bos = [c for i in s for c in (2 * i, 2 * i + 1) if c not in s and c != n]
        s.add(rng.choice(bos))
    return kur(s)

# ---------- 2) Ziyaret sayısı ve süre ----------
def olc(f, r):
    sureler = []
    for _ in range(7):
        t = time.perf_counter(); s = f(r); sureler.append(time.perf_counter() - t)
    return s, statistics.median(sureler) * 1000

def basari():
    rng = random.Random(7)
    fonk = [("full", full_mu), ("complete", complete_mi),
            ("balanced", balanced_mi), ("balanced_naif", balanced_naif)]
    satirlar = []
    def ekle(ad, r, n, liste):
        for fad, f in liste:
            s, ms = olc(f, r)
            satirlar.append((ad, n, fad, s.gecerli, s.ziyaret, round(ms, 4)))
    for n in (1023, 16383, 131071):
        ekle("kusursuz", kur(tam(n)), n, fonk)
        ekle("sinir: son yaprak yok", kur(tam(n - 1)), n - 1, fonk)
        ekle("sinir: ilk yaprak yok", kur(tam(n) - {(n + 1) // 2}), n - 1, fonk)
        ekle("rastgele", rastgele(n, rng), n, fonk)
    # zincir: indeks tabanlı kurucu burada kullanılamaz (2^n)
    for n in (1000, 4000):
        ekle("zincir", zincir(n), n, fonk)
    # kök dengeli, ihlal bir alt düzeyde: kökün iki yanında eşit uzun zincir
    for n in (1001, 4001):
        r = Node(0, zincir(n // 2), zincir(n // 2))
        ekle("iki zincir", r, n, fonk)
    with open("sonuclar.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["agac", "n", "kontrol", "sonuc", "ziyaret", "sure_ms"])
        w.writerows(satirlar)
    print("\n== Ziyaret sayisi ve sure (7 tekrarin medyani) ==")
    for s in satirlar:
        print(f"  {s[0]:24s} n={s[1]:<7d} {s[2]:14s} {str(s[3]):6s} ziyaret={s[4]:<9d} {s[5]} ms")

if __name__ == "__main__":
    sys.setrecursionlimit(10000)
    h = dogruluk()
    basari()
    sys.exit(1 if h else 0)
