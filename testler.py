"""Komut satırı aracını örnek dosyalarla uçtan uca test eder."""
import json, os, subprocess, sys

def agac(*idx):   # indeks: kök 1, çocuklar 2i ve 2i+1
    s = set(idx)
    n = {str(i): [str(c) if c in s else None for c in (2*i, 2*i+1)] for i in idx}
    return {"root": "1" if idx else None, "nodes": n}

def ham(root, nodes):
    return {"root": root, "nodes": nodes}

Y = [None, None]
TESTLER = [  # no, dosya, senaryo, tür, veri, beklenen çıkış kodu, beklenen metin
 ("T-01","saglam_heap","Normal: 6 düğümlü complete heap","heap",agac(1,2,3,4,5,6),0,"SAĞLIKLI"),
 ("T-02","saglam_full","Normal: full indeks","full-index",agac(1,2,3,6,7),0,"SAĞLIKLI"),
 ("T-03","bos","Sınır: boş ağaç","heap",agac(),0,"SAĞLIKLI"),
 ("T-04","tek","Sınır: tek düğüm","full-index",agac(1),0,"SAĞLIKLI"),
 ("T-05","fark1","Sınır: yükseklik farkı 1","balanced-index",agac(1,2,3,4,5),0,"SAĞLIKLI"),
 ("T-06","fark2","Sınır: yükseklik farkı 2","balanced-index",agac(1,2,3,4,5,8,9),1,"BOZUK"),
 ("T-07","bosluk","Sınır: son seviyede tek boşluk","heap",agac(1,2,3,4,6),1,"boşluktan sonra"),
 ("T-08","tek_cocuk","Bozuk: tek çocuklu düğüm","full-index",agac(1,2),1,"tek çocuklu"),
 ("T-09","dongu","Hatalı: döngü","heap",ham("A",{"A":["B",None],"B":["A",None]}),1,"birden fazla yoldan"),
 ("T-10","paylasilan","Hatalı: paylaşılan düğüm","heap",ham("A",{"A":["B","B"],"B":Y}),1,"birden fazla yoldan"),
 ("T-11","kayip","Hatalı: kayıp işaretçi","heap",ham("A",{"A":["X",None]}),1,"kayıp işaretçi"),
 ("T-12","yetim","Hatalı: yetim düğüm","heap",ham("A",{"A":Y,"B":Y}),1,"yetim"),
 ("T-13","bozuk_json","Hatalı: geçersiz JSON","heap","{root:",2,"GİRDİ HATASI"),
 ("T-14","yok","Hatalı: olmayan dosya","heap",None,2,"GİRDİ HATASI"),
]

def calistir():
    os.makedirs("ornekler", exist_ok=True)
    sonuc = []
    for no, ad, senaryo, tur, veri, kod, metin in TESTLER:
        yol = os.path.join("ornekler", ad + ".json")
        if veri is not None:
            with open(yol, "w", encoding="utf-8") as f:
                f.write(veri if isinstance(veri, str) else json.dumps(veri))
        r = subprocess.run([sys.executable, "agac_denetim.py", yol, "--tur", tur],
                           capture_output=True, text=True, encoding="utf-8",
                           env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        gecti = r.returncode == kod and metin in r.stdout
        sonuc.append((no, senaryo, tur, kod, r.returncode, gecti))
        print(f"{no} {senaryo:36s} beklenen={kod} bulunan={r.returncode} {'Geçti' if gecti else 'KALDI'}")
    return sonuc

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(0 if all(s[-1] for s in calistir()) else 1)
