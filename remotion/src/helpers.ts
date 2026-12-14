// Tarih sahneleri için ortak renk/rastgelelik yardımcıları.

export function hexToRgb(hex: string): [number, number, number] {
	const h = hex.replace('#', '');
	return [
		parseInt(h.substring(0, 2), 16),
		parseInt(h.substring(2, 4), 16),
		parseInt(h.substring(4, 6), 16),
	];
}

export function lerpColor(a: [number, number, number], b: [number, number, number], t: number): string {
	const r = Math.round(a[0] * (1 - t) + b[0] * t);
	const g = Math.round(a[1] * (1 - t) + b[1] * t);
	const bl = Math.round(a[2] * (1 - t) + b[2] * t);
	return `rgb(${r}, ${g}, ${bl})`;
}

export function rgbStr(c: [number, number, number]): string {
	return `rgb(${c[0]}, ${c[1]}, ${c[2]})`;
}

// Basit, seed'li sözde-rastgele üretici — segmentler arası tutarlı ama
// birbirinden farklı varyasyon üretmek için (Python tarafındaki seg_idx ile aynı).
export function mulberry32(seed: number) {
	let a = seed;
	return function () {
		a |= 0;
		a = (a + 0x6d2b79f5) | 0;
		let t = Math.imul(a ^ (a >>> 15), 1 | a);
		t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
		return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
	};
}

export const OUTLINE = '#0b0a0c'; // yumurta-stili: mürekkep çizgileri, saf siyah değil

/** Üç farklı frekanslı sinüsün toplamıyla organik, deterministik bir "titreme" değeri üretir (0..1 civarı). */
export function flicker(frame: number, phase: number, base = 0.75, amp = 0.25): number {
	const v =
		0.5 * Math.sin(frame * 0.23 + phase) +
		0.3 * Math.sin(frame * 0.71 + phase * 1.7) +
		0.2 * Math.sin(frame * 1.31 + phase * 2.3);
	return Math.max(0, Math.min(1, base + amp * v));
}

/**
 * Kamera hiçbir zaman tam durmuyor (ölçülmüş viral-short analizinden: kare
 * başına ~%0,25-0,37 sürekli itme + hafif kayma). Bir sahnenin tüm içeriğini
 * saran <g> öğesine bu transform'u verince asla statik durmaz.
 */
// yumurta-stili ölçümü: kamera hiç durmuyor, itme hızı kare başına %0,25-0,37
// (medyan %0,28). Bizim segmentler (20-40 sn, tek kesimsiz çekim) referanstaki
// 60 sn'lik, birden çok kesimli videolardan çok daha uzun sürdüğü için bu hızı
// olduğu gibi lineer uygulamak sahneyi dakikalar içinde anlamsız bir yakınlaşmaya
// götürür; bunun yerine aynı anlık itme hissini SINIRLI bir nefes alma
// döngüsüyle (zoom in → zoom out, asla tam durmadan) veriyoruz.
export function creepTransform(frame: number, cx: number, cy: number, ampl = 0.18, period = 220, panAmpl = 18): string {
	const scale = 1 + ampl * (0.5 - 0.5 * Math.cos((2 * Math.PI * frame) / period));
	const panX = Math.sin(frame * 0.012) * panAmpl;
	const panY = Math.cos(frame * 0.009) * panAmpl * 0.4;
	return `translate(${cx} ${cy}) scale(${scale}) translate(${-cx + panX} ${-cy + panY})`;
}
