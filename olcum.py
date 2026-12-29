"""Performans ölçümü: 3 veri boyutu, 2 yöntem, 7 tekrar (medyan, min-maks, bellek)."""
import csv, platform, statistics, time, tracemalloc
from agac_denetim import balanced_mi, balanced_naif
from deney import kur, tam

def olc():
    satirlar = []
    for n in (1023, 16383, 131071):
        r = kur(tam(n))   # kusursuz ağaç: erken çıkış yok
        for ad, f in (("postorder", balanced_mi), ("naif", balanced_naif)):
            t = []
            for _ in range(7):
                a = time.perf_counter(); s = f(r); t.append((time.perf_counter() - a) * 1000)
            tracemalloc.start(); f(r); tepe = tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
            satirlar.append((n, ad, round(statistics.median(t), 2), round(min(t), 2),
                             round(max(t), 2), s.ziyaret, round(tepe / 1024, 1)))
    return satirlar

if __name__ == "__main__":
    print(platform.system(), platform.release(), "Python", platform.python_version())
    s = olc()
    with open("olcum.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["n", "yontem", "medyan_ms", "min_ms", "maks_ms", "ziyaret", "tepe_bellek_kb"])
        w.writerows(s)
    for x in s:
        print(*x, sep="\t")
