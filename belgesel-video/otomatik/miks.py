"""Anlatımı yerleştirir, müziği konuşmanın 11 dB altına koyar, -14 LUFS'e getirir."""
import json, re, subprocess


def _run(a):
    return subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-y"] + a, capture_output=True, text=True)


def lufs(f):
    e = _run(["-i", f, "-af", "ebur128", "-f", "null", "-"]).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])


def miksle(parcalar: list[tuple[str, float]], muzik: str, toplam: float, cikis: str, gecici: str):
    """parcalar: [(mp3, başlangıç_sn)]"""
    gir, fil = [], []
    for i, (yol, bas) in enumerate(parcalar):
        gir += ["-i", yol]
        ms = int(bas * 1000)
        fil.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[a{i}]")
    n = len(parcalar)
    fil.append("".join(f"[a{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0,apad,atrim=0:{toplam}[out]")
    r = _run(gir + ["-filter_complex", ";".join(fil), "-map", "[out]", "-c:a", "pcm_s16le", gecici])
    assert r.returncode == 0, r.stderr[-800:]
    kazanc = (lufs(gecici) - 11) - lufs(muzik)
    mk = f"[1:a]volume={kazanc}dB[m];[0:a][m]amix=inputs=2:normalize=0[x]"
    e = _run(["-i", gecici, "-i", muzik, "-filter_complex", mk + ";[x]loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-"]).stderr
    m = json.loads(e[e.rfind("{"):e.rfind("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    r = _run(["-i", gecici, "-i", muzik, "-filter_complex", mk + f";[x]{ln},aresample=48000[y]", "-map", "[y]", "-c:a", "pcm_s16le", cikis])
    assert r.returncode == 0, r.stderr[-800:]
    return lufs(cikis)
