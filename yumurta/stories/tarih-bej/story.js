// tarih-bej — uzun format (16:9) tarih videoları için ilk sahne: taş divan.
//
// Renk kararı (kullanıcı): duvar ve zemin BEJ, gökyüzü/gölgeler soğuk, ışık sıcak.
// Bu rehberin "sıcak ve soğuk kareyi paylaşıyor" kuralına da uyuyor: bej taş yüzeyler
// sıcak tarafı, pencereden giren gündüz ışığı ve gölgeler soğuk tarafı tutuyor.
//
// Işık (rehber: "her sahnede görünen TEK ana ışık, sıcak ışık soğuk gölgeye karşı,
// gerçek düşen gölgeler"):
//   - Ana ışık: pencereden giren güneş. decay 0 SpotLight + kafesin gobo maskesi,
//     yani duvara ve zemine pencerenin deseni gerçekten düşüyor.
//   - Soğuk dolgu: HemisphereLight (mavi gök / bej yer sekmesi).
//   - Sıcak vurgu: duvardaki kandil, beyazın üstünde bir renkle (bloom yapsın diye).
import * as THREE from 'three';
import { stoneTex, woodTex, carpetTex, wallTex, ciniTex, frizTex, painted, flat } from '/engine/src/paint.js';
import { Toon, PLUM, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';

import { holedWall, vistaMat, dayGardenTex } from '/engine/src/vista.js';
import { kandil } from '/engine/src/props.js';

export const NAME = 'tarih-bej';
export const FPS = 30;
export const W = 1920;          // uzun format: 16:9
export const H = 1080;
export const DUR = 8;
export const CUES = [];

const V = (...a) => new THREE.Vector3(...a);
const HDR = (r, g, b) => new THREE.Color().setRGB(r, g, b);   // 1'in üstü bloom yapar (post.js)

// Pencerenin dünya konumu: ana ışık buradan geliyor, karakterlerin gölgesi buna göre düşüyor.
const PENCERE = V(-7.2, 4.2, -2.0);
const GUNES = V(-26, 15, -9);

let C, cast = {}, cam;

// Rehberin kuralı: aydınlanan her şey gölge ALIR, hacimli olanlar gölge DÜŞÜRÜR.
function golgeler(g) {
	g.traverse(o => {
		if (!o.isMesh || o.isInstancedMesh) return;
		if (o.material.isMeshLambertMaterial) o.receiveShadow = true;
		if (/Box|Cylinder|Extrude|Lathe|Torus/.test(o.geometry.type) && !o.userData.noShadow) o.castShadow = true;
	});
}

// Pencere kafesinin ışık maskesi: beyaz olan yerden ışık geçer.
function kafesMaskesi(s = 512) {
	const c = document.createElement('canvas'); c.width = c.height = s;
	const g = c.getContext('2d');
	g.fillStyle = '#000'; g.fillRect(0, 0, s, s);
	g.fillStyle = '#fff'; g.fillRect(s * 0.16, s * 0.10, s * 0.68, s * 0.78);
	g.strokeStyle = '#000'; g.lineWidth = s * 0.035;
	for (let i = 1; i < 4; i++) {
		g.beginPath(); g.moveTo(s * 0.16 + (s * 0.68 * i) / 4, s * 0.10);
		g.lineTo(s * 0.16 + (s * 0.68 * i) / 4, s * 0.88); g.stroke();
	}
	for (let i = 1; i < 5; i++) {
		g.beginPath(); g.moveTo(s * 0.16, s * 0.10 + (s * 0.78 * i) / 5);
		g.lineTo(s * 0.84, s * 0.10 + (s * 0.78 * i) / 5); g.stroke();
	}
	const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

function divanKur(scene) {
	const g = new THREE.Group(); scene.add(g);

	// --- zemin: bej taş + bir halı şeridi (sıcak tarafı tutuyor)
	const zemin = new THREE.Mesh(new THREE.PlaneGeometry(40, 40),
		painted(stoneTex({ base: '#e6d6b8', seam: '#bda883', bw: 160, bh: 96, rep: [5, 5] })));
	zemin.rotation.x = -Math.PI / 2; g.add(zemin);

	// Halı açık tutuluyor: koyu kırmızı bir halı karenin alt üçte birini siyaha
	// yakın yapıyordu (ölçümde karanlık piksellerin kaynağı buydu).
	const hali = new THREE.Mesh(new THREE.PlaneGeometry(9, 14),
		painted(carpetTex({ base: '#c25a56', band: '#e8c070', rep: [2, 3] })));
	hali.rotation.x = -Math.PI / 2; hali.position.set(1.5, 0.02, 1.0); g.add(hali);

	// --- duvarlar: bej taş. Arka duvar pencereli (tek parça delikli duvar: taşlar
	//     deliğin çevresinde aynı boyda kalsın diye, rehberin uyardığı hata).
	const duvarTex = stoneTex({ base: '#efe0c4', seam: '#c3ad88', bw: 180, bh: 108, rep: [6, 2.4] });
	const arka = holedWall(34, 13, [-9.6, 1.8, -4.8, 7.4], painted(duvarTex));
	arka.position.set(0, 0, -9); g.add(arka);

	const yan = (x, ry) => {
		const m = new THREE.Mesh(new THREE.PlaneGeometry(26, 13), painted(duvarTex));
		m.position.set(x, 6.5, 2); m.rotation.y = ry; g.add(m); return m;
	};
	yan(-13, Math.PI / 2); yan(13, -Math.PI / 2);

	// tavan: kutuyu kapatır, yoksa duvarın üstünde boş karanlık bir bant kalıyor
	const tavan = new THREE.Mesh(new THREE.PlaneGeometry(34, 26),
		painted(woodTex({ base: '#7d5a38', rep: [6, 4] })));
	tavan.rotation.x = Math.PI / 2; tavan.position.set(0, 11.2, 2); g.add(tavan);

	// --- pencerenin arkasındaki manzara: bakış yönüne göre örneklenen boyalı panorama
	//     (rehber: "pencerenin dışı düz renk olmasın")
	const manzara = new THREE.Mesh(new THREE.PlaneGeometry(14, 9),
		vistaMat(dayGardenTex(), { yaw: Math.atan2(PENCERE.x - 6, PENCERE.z - 8), el: [-0.15, 0.5], gain: 1.3 }));
	manzara.position.set(-7.2, 4.6, -9.3); g.add(manzara);

	// --- rehber: "Duvarlar boş kalmasın." Çini kuşağı ve boyalı friz, duvardan
	//     5 cm ÖNDE dursun ki kendi gölgesini düşürsün.
	const cini = new THREE.Mesh(new THREE.PlaneGeometry(34, 2.6),
		painted(ciniTex({ kind: 'lale', ground: '#f4eee0', rep: [10, 1] })));
	cini.position.set(0, 1.5, -8.93); g.add(cini);

	const friz = new THREE.Mesh(new THREE.PlaneGeometry(34, 1.5),
		painted(frizTex({ ground: '#f1e6c8', rep: [6, 1] })));
	friz.position.set(0, 9.4, -8.93); g.add(friz);

	// --- ahşap sedir: karakterlerin önünde bir hacim, hem gölge düşürür
	const sedir = new THREE.Mesh(new THREE.BoxGeometry(10, 0.9, 2.4),
		painted(woodTex({ base: '#c08a52', rep: [3, 1] })));
	sedir.position.set(4.5, 0.45, -6.2); g.add(sedir);

	// --- IŞIK
	// soğuk dolgu: gökten mavi, yerden bej sekme. Motorun notu: sRGB kodlaması
	// yapılmadığı için aydınlık bir yüzeyin "aydınlık" okunması ~0,6-0,9 radyans
	// istiyor; bu yüzden değerler alışılmıştan yüksek.
	// Rehberin formülü: ortam SOĞUK, ışık sıcak havuzlar yapar ("sıcak ışık soğuk
	// gölgeye karşı", "bir sahnede sıcak renklerin payı %75'i geçmiyor"). Daha
	// önce yer sekmesi de sıcaktı ve bej duvarlarla birleşince kare %78 sıcak
	// çıkıyordu; sekme de soğuğa çevrildi.
	const dolgu = new THREE.HemisphereLight(0x6f9ae0, 0x8d93b8, 2.6);
	scene.add(dolgu);

	// ana ışık: pencereden giren güneş, kafes maskesiyle, gerçek gölgeli
	const gunes = new THREE.SpotLight(0xffe7bc, 9.0, 0, 0.95, 0.28, 0);
	gunes.position.copy(GUNES); gunes.target.position.set(3, 1.5, -1);
	gunes.castShadow = true;
	gunes.shadow.mapSize.set(2048, 2048);
	gunes.shadow.camera.near = 1; gunes.shadow.camera.far = 70;
	gunes.shadow.bias = -0.0006; gunes.shadow.normalBias = 0.03; gunes.shadow.radius = 3;
	gunes.map = kafesMaskesi();
	scene.add(gunes); scene.add(gunes.target);

	// sıcak vurgu: kadrajın sağında asılı kandil. Rehber "ışık kaynağı görüntüde
	// olsun" diyor, bu yüzden lamba kadrajın içinde duruyor; ayrı bir parıltı
	// yaması eklenmiyor (leke gibi duruyordu), ışığı kendi alevinden geliyor.
	const k = kandil({ chain: 2.2, s: 1.25, light: 9, range: 13, halo: 0.45 });
	k.position.set(7.4, 7.0, -4.6); g.add(k);

	// odanın sağ tarafını ısıtan ikinci bir sıcak havuz (duvar dibi)
	const sicak = new THREE.PointLight(0xffb978, 5.5, 16, 1.4);
	sicak.position.set(8.2, 3.0, -6.0); scene.add(sicak);

	// Çini kuşağının üstündeki duvar hiç ışık almıyordu ve karenin beşte biri
	// siyaha yakın çıkıyordu. Rehber "karanlık piksel %1'in altında" diyor; bu
	// iki zayıf lamba üst duvarı ve tavanı sadece okunur hale getiriyor.
	// Üst dolgular da soğuk: sıcaklık yalnızca pencereden ve kandilden gelsin.
	const ustDolgu1 = new THREE.PointLight(0xaec6f2, 4.6, 32, 1.1);
	ustDolgu1.position.set(-2.0, 8.2, -2.0); scene.add(ustDolgu1);
	const ustDolgu2 = new THREE.PointLight(0xc3b8ec, 3.4, 28, 1.2);
	ustDolgu2.position.set(6.0, 8.6, 1.5); scene.add(ustDolgu2);

	// Kameraya bakan yüzeyler (sedirin ön yüzü, karakterlerin önü) hiçbir
	// ışık almıyordu ve karenin %14'ü siyaha yakın çıkıyordu. Bu zayıf soğuk
	// lamba odanın kendi sekmesi gibi davranıp o yüzleri okunur yapıyor.
	const sekme = new THREE.PointLight(0xa8bcea, 4.0, 26, 1.2);
	sekme.position.set(3.0, 3.4, 4.5); scene.add(sekme);
	const koseDolgu = new THREE.PointLight(0xb7c8f0, 3.2, 26, 1.1);
	koseDolgu.position.set(10.5, 9.0, -2.0); scene.add(koseDolgu);

	golgeler(g);
	return g;
}

export const LOOK = {
	anlatici: { hat: 'sarik', beard: '#efe8de', mustache: '#d8d0c6', body: 'robe', cloth: '#2d6a66', trim: '#e0aa3e', sash: '#9d3340', height: 1.76 },
	dinleyen: { hat: 'kulah', hatColor: '#8a5a3a', cloth: '#c8643a', pattern: 'stripes', mustache: true, hair: '#3a2a24', height: 1.66 },
};

export async function setup(ctx) {
	C = ctx;
	divanKur(ctx.scene);
	cast.anlatici = new Toon(LOOK.anlatici, ctx.scene);
	cast.dinleyen = new Toon(LOOK.dinleyen, ctx.scene);

	// Kamera: rehber "kamera karaktere çok yakın, alçak açıdan, geniş lensle
	// bakıyor; ön plandaki karakter kadrajın 1/3-2/3'ünü dolduruyor" diyor ve
	// "kamera hiç durmuyor" — tutuşlar creep ile sürünüyor, araya bir glide var.
	cam = new CamPath([
		{ t: 0, pos: [4.6, 2.0, 1.4], look: [1.4, 1.5, -4.6], fov: 50, creep: 0.3 },
		{ t: 5.2, pos: [3.0, 1.8, -0.2], look: [0.8, 1.5, -4.8], fov: 48, move: 'glide', dur: 2.2, creep: 0.26 },
	], { fps: FPS });
}

export function frame(t, ctx) {
	const c = cam.at(t);
	ctx.cam.position.copy(c.pos);
	ctx.cam.lookAt(c.look);
	ctx.cam.fov = c.fov; ctx.cam.rotation.z = c.roll || 0;
	ctx.cam.updateProjectionMatrix();

	// Anlatıcı konuşuyor, dinleyen duruyor. Rehber: oynamayan karakter kıpırdamaz,
	// sadece göz kırpar.
	const a = cast.anlatici;
	a.place(1.2, 0, -4.4, ctx.cam, [1, 1, 1], 1, 0);
	a.castFrom(GUNES);
	a.draw({
		expr: t < 3.4 ? 'focused' : 'smile',
		look: -0.35, lookY: 0.05,
		blink: blinkAt(t, 3, [3.4], FPS),
		armR: 0.45, armL: -0.1,
		lit: -1, shade: '#cdbfe0',
		rim: { color: '#ffd9a0', a: 0.35 },
	});

	const d = cast.dinleyen;
	d.place(4.6, 0, -2.6, ctx.cam, [1, 1, 1], 1, 0);
	d.castFrom(GUNES);
	d.draw({
		expr: t < 3.4 ? 'neutral' : 'surprised',
		look: -0.7, lookY: 0.02,
		blink: blinkAt(t, 7, [3.5], FPS),
		lit: -1, shade: '#cdbfe0',
		rim: { color: '#ffd9a0', a: 0.3 },
	});

	return {
		ink: 1,
		focus: 9.5, coc: 1.5, range: 7,     // yakın plandaki sedir ve uzak duvar yumuşasın
		bloom: 0.85,                         // yalnızca 1'in üstündeki kandil alevi parlar
		lift: [0.088, 0.078, 0.128],          // saf siyah yok: en koyu ton lacivert/mora kalkar
		contrast: 1.06, sat: 1.05,
		vignette: 0.12,
		captions: false,
	};
}
