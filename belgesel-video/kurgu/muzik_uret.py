"""Belgesel için sade ambiyans müziği (kodla sentez). Bölümler zaman.json'daki sahne başlarına göre."""
import json, os, numpy as np, wave
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Z = json.load(open(f"{KOK}/src/kurgu/zaman.json"))
SR = 48000
T = Z["toplamKare"] / Z["fps"]
N = int(T * SR)
bas = {s["id"]: s["bas"] for s in Z["sahneler"]}
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)

def hz(nota):  # 'D2' gibi
    isim = {"C": 0, "C#": 1, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
    ad, okt = nota[:-1], int(nota[-1])
    return 440 * 2 ** ((isim[ad] + 12 * (okt + 1) - 69) / 12)

def ton(f, t, parlak=1.0):
    y = np.zeros_like(t)
    for d in (-0.12, 0.0, 0.13):           # hafif detune koro
        ff = f * 2 ** (d / 12)
        vib = 0.002 * np.sin(2 * np.pi * 0.15 * t + rng.random() * 6)
        for h in range(1, 7):
            y += np.sin(2 * np.pi * ff * h * t * (1 + vib) + rng.random() * 6) / h ** (1.9 - 0.4 * parlak)
    return y / 3

def ekle(t0, t1, notalar, ses=0.1, parlak=1.0, atak=2.5, birak=2.5, pan=0.0):
    i0, i1 = int(t0 * SR), min(N, int((t1 + birak) * SR))
    if i1 <= i0: return
    t = np.arange(i1 - i0) / SR
    zarf = np.minimum(1, t / atak) * np.clip(((t1 - t0 + birak) - t) / birak, 0, 1)
    y = sum(ton(hz(n), t, parlak) for n in notalar) * zarf * ses / len(notalar) ** 0.5
    L[i0:i1] += y * (1 - pan); R[i0:i1] += y * (1 + pan)

def ilerleme(t0, t1, akorlar, sure, ses, parlak=1.0):
    t, k = t0, 0
    while t < t1:
        son = min(t1, t + sure)
        ekle(t, son, akorlar[k % len(akorlar)], ses, parlak, atak=min(3, sure / 2), birak=3)
        t, k = son, k + 1

def nabiz(t0, t1, aralik, ses, f=52):
    t = t0
    while t < t1:
        i0 = int(t * SR); n = int(0.5 * SR)
        if i0 + n >= N: break
        tt = np.arange(n) / SR
        y = np.sin(2 * np.pi * f * tt * (1 - 0.3 * tt)) * np.exp(-tt * 9) * ses
        y2 = np.sin(2 * np.pi * f * tt) * np.exp(-(tt - 0.22).clip(0) * 11) * (tt > 0.22) * ses * 0.6  # kalp atışı: lup-dup
        L[i0:i0 + n] += y + y2; R[i0:i0 + n] += y + y2
        t += aralik

def ugultu(t0, t1, ses):
    i0, i1 = int(t0 * SR), int(t1 * SR)
    n = i1 - i0
    b = np.cumsum(rng.standard_normal(n)); b -= np.convolve(b, np.ones(4800) / 4800, mode="same")
    b /= np.abs(b).max() + 1e-9
    t = np.arange(n) / SR
    zarf = np.minimum(1, t / 4) * np.minimum(1, (n / SR - t) / 4) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t))
    L[i0:i1] += b * zarf * ses; R[i0:i1] += np.roll(b, 2400) * zarf * ses

Dm = ["D3", "A3", "F4"]; Bb = ["Bb2", "F3", "D4"]; F = ["F2", "C4", "A4"]; C = ["C3", "G3", "E4"]
Gm = ["G2", "D4", "Bb3"]; A = ["A2", "E3", "C#4"]; Dm9 = ["D3", "A3", "E4", "F4"]

# 1) Soğuk açılış (1985): pes drone + nabız
ekle(0, bas["s03"] - 6, ["D2", "A2"], 0.10, 0.6, atak=4)
nabiz(2, bas["s03"] - 7, 1.25, 0.10)
# 2) Başlık: kabaran akor
ekle(bas["s03"] - 6.5, bas["s03"] + 2, Dm9, 0.13, 1.2, atak=3, birak=4)
# 3) 1890 yolculuk: melankolik ilerleme
ilerleme(bas["s03"] + 1, bas["s09"], [Dm, Bb, F, C], 8, 0.085)
# 4) Fırtına: daha karanlık, uğultu, nabız
fd = bas["s12"] + 5.52 - 0.15 + 0.15  # build & drop #1 (çarpma anı)
ilerleme(bas["s09"], fd, [Dm, Gm, Bb, A], 6, 0.095, 0.7)
ugultu(bas["s10"] - 2, fd, 0.05)
nabiz(bas["s11"], fd, 0.75, 0.09)
ekle(fd + 1.3, bas["s14"], ["D2", "A2"], 0.06, 0.5, atak=3)          # S13: sessiz yas
# 5) Kurtarma ve dostluk: sıcak ilerleme
ilerleme(bas["s14"], bas["s24"] - 1.5, [F, C, Dm, Bb], 8, 0.085, 1.2)
# 6) 1985: gerilim
d2 = bas["s28"] + 9.52 - 0.15 + 6.2                                     # build & drop #2
ekle(bas["s24"] - 0.5, d2, ["D2", "A2", "Eb3"], 0.075, 0.6, atak=3, birak=0.05)
nabiz(bas["s24"] + 1, bas["s28"], 0.85, 0.11)
nabiz(bas["s28"], d2 - 0.2, 0.55, 0.13)
ugultu(bas["s27"], d2, 0.04)
# 7) Çözülme
ilerleme(d2 + 1.2, T - 2, [Bb, F, C, Dm, Bb, F], 7, 0.09, 1.3)

# Yankı: kısa üstel gürültü IR, FFT ile parça parça
ir = rng.standard_normal(int(2.2 * SR)) * np.exp(-np.arange(int(2.2 * SR)) / SR * 3.2)
ir /= np.sqrt((ir ** 2).sum())
def yanki(x):
    nfft = 1 << int(np.ceil(np.log2(len(x) + len(ir))))
    return np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)[: len(x)]
L = 0.7 * L + 0.5 * yanki(L); R = 0.7 * R + 0.5 * yanki(R)
# Düşüşlerde tam sessizlik, son 6 sn kararma
for d in (fd, d2):
    i, j = int(d * SR), int((d + 1.2) * SR)
    L[i:j] = 0; R[i:j] = 0
    k = int(0.04 * SR); L[i - k:i] *= np.linspace(1, 0, k); R[i - k:i] *= np.linspace(1, 0, k)
son = np.clip((T - np.arange(N) / SR) / 6, 0, 1); L *= son; R *= son
m = max(np.abs(L).max(), np.abs(R).max())
x = (np.stack([L, R], 1) / m * 0.8 * 32767).astype(np.int16)
with wave.open(f"{KOK}/ses/muzik.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())
print("muzik.wav", round(T, 1), "sn; düşüşler", round(fd, 2), round(d2, 2))
