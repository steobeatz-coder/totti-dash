class_name Painter
extends RefCounted
## Colora le basi dell'editor: pixel = base + peso1 * colore1 + peso2 * colore2.
const PARTS := ["shirt", "trim", "shorts", "socks", "hair", "skin"]
const NAMES := ["MAGLIA", "BORDI E 10", "PANTALONCINI", "CALZETTONI", "CAPELLI", "PELLE", "ACCESSORIO"]
const ACC := ["CERCHIETTO", "ELMO", "ALLORO", "CAPPELLO", "CORONA", "VISORE"]
const COLS := ["9b1426", "e0304a", "ff7a5a", "f07c1c", "f7b41c", "ffe066", "b8f03c", "4fe07a", "25b35b", "1a7a6a", "27e8ff", "3cb4ff", "1f63cf", "24307a", "8b5cf6", "5a1a9a", "ff4fc3", "f4efe6", "aab4c8", "5a5a6e", "24222e", "6b3f1d", "e8ab7c", "a86a44"]
static var imgs := {}

static func blank() -> Dictionary:
	return {shirt = 0, trim = 4, shorts = 17, socks = 0, hair = 21, skin = 22, acc = 0}

static func _img(n: String) -> Image:
	if not imgs.has(n):
		var i: Image = (load("res://assets/sprites/%s.png" % n) as Texture2D).get_image()
		i.convert(Image.FORMAT_RGBA8)
		imgs[n] = i
	return imgs[n]

static func paint(c: Dictionary, big: bool, one := false) -> ImageTexture:
	var k := "mk_%s%d_" % ["big" if big else "run", int(c.acc)]
	var ia := _img(k + "a")
	var ib := _img(k + "b")
	if one:
		ia = ia.get_region(Rect2i(0, 0, 144, 144)); ib = ib.get_region(Rect2i(0, 0, 144, 144))
	var a := ia.get_data()
	var b := ib.get_data()
	var r := PackedInt32Array(); var g := PackedInt32Array(); var l := PackedInt32Array()
	for p in PARTS:
		var q := Color(COLS[int(c[p])])
		r.append(q.r8); g.append(q.g8); l.append(q.b8)
	var n := a.size()
	var i := 0
	while i < n:
		var w := b[i + 1]
		if w > 0 and a[i + 3] > 0:
			var p1 := b[i] >> 4
			var p2 := b[i] & 15
			var v := b[i + 2]
			a[i] = mini(255, a[i] + (w * r[p1] + v * r[p2]) / 255)
			a[i + 1] = mini(255, a[i + 1] + (w * g[p1] + v * g[p2]) / 255)
			a[i + 2] = mini(255, a[i + 2] + (w * l[p1] + v * l[p2]) / 255)
		i += 4
	return ImageTexture.create_from_image(Image.create_from_data(ia.get_width(), ia.get_height(), false, Image.FORMAT_RGBA8, a))
