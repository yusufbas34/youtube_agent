"""Anlatım parçalarını zaman çizelgesine yerleştirir, müziği konuşmanın ~11 dB altına koyar, sonucu -14 LUFS'e getirir."""
import json, os, subprocess, re
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Z = json.load(open(f"{KOK}/src/kurgu/zaman.json"))
T = Z["toplamKare"] / Z["fps"]
O = f"{KOK}/out"; os.makedirs(O, exist_ok=True)
def run(a): return subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-y"] + a, capture_output=True, text=True)
def lufs(f):
    e = run(["-i", f, "-af", "ebur128", "-f", "null", "-"]).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])
# 1) Anlatım
gir, fil = [], []
for i, s in enumerate(Z["sahneler"]):
    gir += ["-i", f"{KOK}/{s['ses']}"]
    ms = int(s["bas"] * 1000)
    fil.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[a{i}]")
n = len(Z["sahneler"])
fil.append("".join(f"[a{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0,apad,atrim=0:{T}[out]")
r = run(gir + ["-filter_complex", ";".join(fil), "-map", "[out]", "-c:a", "pcm_s16le", f"{O}/anlatim.wav"])
assert r.returncode == 0, r.stderr[-800:]
la, lm = lufs(f"{O}/anlatim.wav"), lufs(f"{KOK}/ses/muzik.wav")
kazanc = (la - 11) - lm
print(f"anlatım {la:.1f} LUFS, müzik {lm:.1f} LUFS → müzik kazancı {kazanc:+.1f} dB")
# 2) Miks + -14 LUFS (2 geçişli loudnorm)
miks = f"[1:a]volume={kazanc}dB[m];[0:a][m]amix=inputs=2:normalize=0[x]"
e = run(["-i", f"{O}/anlatim.wav", "-i", f"{KOK}/ses/muzik.wav", "-filter_complex", miks + ";[x]loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-"]).stderr
m = json.loads(e[e.rfind("{"):e.rfind("}") + 1])
ln = f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
r = run(["-i", f"{O}/anlatim.wav", "-i", f"{KOK}/ses/muzik.wav", "-filter_complex", miks + f";[x]{ln},aresample=48000[y]", "-map", "[y]", "-c:a", "pcm_s16le", f"{O}/miks.wav"])
assert r.returncode == 0, r.stderr[-800:]
print(f"miks.wav: {lufs(f'{O}/miks.wav'):.1f} LUFS")
