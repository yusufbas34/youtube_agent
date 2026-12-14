"""
Remotion Köprüsü
Sahne arka planlarını statik PIL illüstrasyonu yerine gerçek, kod
tabanlı animasyonla (bayrak dalgalanması, yürüyüş, ateş titremesi vb.)
üretmek için `remotion/` alt projesini subprocess ile çağırır.

Node.js/Remotion kurulu değilse veya render herhangi bir sebeple
başarısız olursa `None` döner — çağıran taraf (history_video_generator.py)
bu durumda mevcut illustration_generator.py (PIL) yoluna düşer. Yani bu
modül hiçbir zaman prodüksiyonu durdurmaz, sadece isteğe bağlı bir
iyileştirmedir.
"""
import json
import os
import shutil
import subprocess
import tempfile

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REMOTION_DIR = os.path.join(BASE_DIR, "remotion")

_availability_cache = None


def remotion_available() -> bool:
    """Node.js + remotion bağımlılıklarının kurulu olup olmadığını bir kez kontrol eder."""
    global _availability_cache
    if _availability_cache is not None:
        return _availability_cache
    ok = (
        shutil.which("npx") is not None
        and os.path.isdir(REMOTION_DIR)
        and os.path.isdir(os.path.join(REMOTION_DIR, "node_modules"))
    )
    _availability_cache = ok
    return ok


def render_remotion_scene(template: str, accent_hex: str, duration_s: float,
                           seed: int = 0, timeout: int = 90,
                           composition: str = "Scene") -> str | None:
    """Belirtilen şablonu Remotion ile render edip çıktı mp4 yolunu döner.
    composition: "Scene" (9:16, Shorts) veya "SceneWide" (16:9, uzun format).
    Kurulum yoksa veya render başarısız olursa None döner (sessizce)."""
    if not remotion_available():
        return None

    out_fd, out_path = tempfile.mkstemp(suffix=".mp4", prefix="remotion_scene_")
    os.close(out_fd)
    os.remove(out_path)  # remotion kendi oluşturacak, önceden var olmasın

    props = {
        "template": template,
        "accentHex": accent_hex,
        "seed": int(seed),
        "durationInSeconds": max(0.5, float(duration_s)),
    }

    cmd = [
        "npx", "remotion", "render", "src/index.ts", composition, out_path,
        f"--props={json.dumps(props)}",
        "--log=error",
    ]
    try:
        result = subprocess.run(
            cmd, cwd=REMOTION_DIR, capture_output=True, text=True, timeout=timeout,
        )
        if result.returncode != 0 or not os.path.exists(out_path):
            print(f"    ⚠ Remotion render başarısız ({template}): {result.stderr[-400:]}")
            return None
        return out_path
    except subprocess.TimeoutExpired:
        print(f"    ⚠ Remotion render zaman aşımı ({template})")
        return None
    except Exception as e:
        print(f"    ⚠ Remotion render hatası ({template}): {e}")
        return None
