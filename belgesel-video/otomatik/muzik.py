"""Sahne duygularına göre sentez müzik (telifsiz, her video için yeniden üretilir)."""
import wave
import numpy as np

SR = 48000

AKOR = {"Dm": ["D3", "A3", "F4"], "Bb": ["Bb2", "F3", "D4"], "F": ["F2", "C4", "A4"], "C": ["C3", "G3", "E4"],
        "Gm": ["G2", "D4", "Bb3"], "A": ["A2", "E3", "C#4"], "Dm9": ["D3", "A3", "E4", "F4"], "Am": ["A2", "E3", "C4"]}
ILERLEME = {
    "merak": (["Dm", "Dm9"], 9, 0.07, 0.6),
    "sakin": (["Dm", "Bb", "F", "C"], 8, 0.085, 1.0),
    "gerilim": (["Dm", "Gm", "Bb", "A"], 6, 0.095, 0.7),
    "yas": (["Dm", "Bb", "Gm", "A"], 10, 0.07, 0.6),
    "umut": (["F", "C", "Dm", "Bb"], 8, 0.09, 1.3),
}


def uret(bolumler: list[tuple[float, float, str]], toplam: float, cikis: str, dususler=(), tohum=7):
    """bolumler: [(bas, bit, duygu)] ; dususler: tam sessizlik anları (sn)."""
    rng = np.random.default_rng(tohum)
    N = int(toplam * SR)
    L = np.zeros(N); R = np.zeros(N)

    def hz(n):
        ad, okt = n[:-1], int(n[-1])
        i = {"C": 0, "C#": 1, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}[ad]
        return 440 * 2 ** ((i - 9) / 12 + okt - 4)

    def ton(f, t, parlak):
        y = np.zeros_like(t)
        for d in (-0.06, 0.0, 0.06):
            ff = f * 2 ** (d / 12)
            vib = 0.002 * np.sin(2 * np.pi * 0.15 * t + rng.random() * 6)
            for h in range(1, 6):
                y += np.sin(2 * np.pi * ff * h * t * (1 + vib) + rng.random() * 6) / h ** (1.9 - 0.4 * parlak)
        return y

    def ekle(t0, t1, notalar, ses, parlak=1.0, atak=2.5, birak=2.5):
        i0, i1 = int(t0 * SR), min(N, int((t1 + birak) * SR))
        if i1 <= i0:
            return
        t = np.arange(i1 - i0) / SR
        zarf = np.minimum(1, t / atak) * np.clip(((t1 - t0 + birak) - t) / birak, 0, 1)
        y = sum(ton(hz(n), t, parlak) for n in notalar) * zarf * ses / len(notalar) ** 0.5
        L[i0:i1] += y; R[i0:i1] += y

    def nabiz(t0, t1, aralik, ses, f=52):
        t = t0
        while t < t1:
            i0 = int(t * SR); n = int(0.5 * SR)
            if i0 + n >= N:
                break
            tt = np.arange(n) / SR
            y = np.sin(2 * np.pi * f * tt * (1 - 0.3 * tt)) * np.exp(-tt * 9) * ses
            y2 = np.sin(2 * np.pi * f * tt) * np.exp(-(tt - 0.22).clip(0) * 11) * (tt > 0.22) * ses * 0.6
            L[i0:i0 + n] += y + y2; R[i0:i0 + n] += y + y2
            t += aralik

    def ugultu(t0, t1, ses):
        i0, i1 = int(t0 * SR), min(N, int(t1 * SR))
        n = i1 - i0
        if n <= SR:
            return
        b = np.cumsum(rng.standard_normal(n)); b -= np.convolve(b, np.ones(4800) / 4800, mode="same")
        b /= np.abs(b).max() + 1e-9
        t = np.arange(n) / SR
        zarf = np.minimum(1, t / 4) * np.minimum(1, (n / SR - t) / 4) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t))
        L[i0:i1] += b * zarf * ses; R[i0:i1] += np.roll(b, 2400) * zarf * ses

    for bas, bit, duygu in bolumler:
        akorlar, sure, ses, parlak = ILERLEME.get(duygu, ILERLEME["sakin"])
        t, k = bas, 0
        while t < bit - 0.5:
            s = min(bit, t + sure)
            ekle(t, s, AKOR[akorlar[k % len(akorlar)]], ses, parlak, atak=min(3, (s - t) / 2), birak=3)
            t, k = s, k + 1
        if duygu in ("merak", "yas"):
            ekle(bas, bit, ["D2", "A2"], 0.07, 0.5, atak=3)
        if duygu == "merak":
            nabiz(bas + 1, bit, 1.25, 0.08)
        if duygu == "gerilim":
            ugultu(bas, bit, 0.045)
            nabiz(bas, bit, 0.8, 0.09)

    ir = rng.standard_normal(int(2.2 * SR)) * np.exp(-np.arange(int(2.2 * SR)) / SR * 3.2)
    ir /= np.sqrt((ir ** 2).sum())

    def yanki(x):
        nfft = 1 << int(np.ceil(np.log2(len(x) + len(ir))))
        return np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)[: len(x)]

    L = 0.7 * L + 0.5 * yanki(L); R = 0.7 * R + 0.5 * yanki(R)
    for d in dususler:
        i, j = int(d * SR), int((d + 1.2) * SR)
        k = int(0.04 * SR)
        L[i:j] = 0; R[i:j] = 0
        if i > k:
            L[i - k:i] *= np.linspace(1, 0, k); R[i - k:i] *= np.linspace(1, 0, k)
    son = np.clip((toplam - np.arange(N) / SR) / min(6, toplam / 4), 0, 1)
    L *= son; R *= son
    m = max(np.abs(L).max(), np.abs(R).max(), 1e-9)
    x = (np.stack([L, R], 1) / m * 0.8 * 32767).astype(np.int16)
    with wave.open(cikis, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())
