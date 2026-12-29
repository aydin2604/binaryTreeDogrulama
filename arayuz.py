"""Sade masaüstü arayüzü. Çalıştırma: python arayuz.py"""
import os
import tkinter as tk
from tkinter import filedialog, ttk

from agac_denetim import BozukYapi, KURALLAR, rapor, yukle

KLASOR = os.path.dirname(os.path.abspath(__file__))


def dosya_sec():
    ornek = os.path.join(KLASOR, "ornekler")
    yol = filedialog.askopenfilename(
        initialdir=ornek if os.path.isdir(ornek) else KLASOR,
        filetypes=[("JSON dosyası", "*.json"), ("Tüm dosyalar", "*.*")])
    if yol:
        dosya.set(yol)
        goster("", "Henüz denetlenmedi", "black")


def goster(metin, karar, renk):
    sonuc.config(text=karar, fg=renk)
    cikti.config(state="normal")
    cikti.delete("1.0", "end")
    cikti.insert("end", metin)
    cikti.config(state="disabled")


def denetle():
    if not dosya.get():
        goster("", "Önce bir dosya seçin", "black")
        return
    try:
        saglikli, metin = rapor(yukle(dosya.get()), tur.get())
    except BozukYapi as e:
        saglikli, metin = False, f"BOZUK (yapısal): {e}"
    except (OSError, ValueError, KeyError, TypeError) as e:
        goster(f"{type(e).__name__}: {e}", "GİRDİ HATASI", "darkorange")
        return
    goster(metin, "SAĞLIKLI" if saglikli else "BOZUK", "green" if saglikli else "red")


pencere = tk.Tk()
pencere.title("Binary Tree Doğrulama Motoru")
pencere.geometry("760x420")
dosya = tk.StringVar()
tur = tk.StringVar(value="heap")

ust = ttk.Frame(pencere, padding=10)
ust.pack(fill="x")
ust.columnconfigure(1, weight=1)
ttk.Label(ust, text="Dosya:").grid(row=0, column=0, sticky="w")
ttk.Entry(ust, textvariable=dosya, state="readonly").grid(row=0, column=1, sticky="ew", padx=6)
ttk.Button(ust, text="Dosya Seç", command=dosya_sec).grid(row=0, column=2)
ttk.Label(ust, text="Ağaç türü:").grid(row=1, column=0, sticky="w", pady=6)
ttk.Combobox(ust, textvariable=tur, values=list(KURALLAR), state="readonly").grid(
    row=1, column=1, sticky="w", padx=6)
ttk.Button(ust, text="Denetle", command=denetle).grid(row=1, column=2)

sonuc = tk.Label(pencere, text="Henüz denetlenmedi", font=("Segoe UI", 16, "bold"))
sonuc.pack(pady=4)
cikti = tk.Text(pencere, font=("Consolas", 10), wrap="word", state="disabled", padx=8, pady=8)
cikti.pack(fill="both", expand=True, padx=10, pady=(0, 10))

if __name__ == "__main__":
    pencere.mainloop()
