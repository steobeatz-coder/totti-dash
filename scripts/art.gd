class_name Art
extends RefCounted
## Texture del gioco. Tutto e' renderizzato in 3D a 4 pixel per unita' (2.5 i fondali).
static var c := {}
static func t(n: String) -> Texture2D:
	if not c.has(n):
		if n.contains("_custom"):
			var p := Painter.get_sheet(n)
			if p == null:               # non ancora dipinta: intanto usa er Capitano
				return t(n.get_slice("_", 0) + "_capitano")
			c[n] = p
		else:
			c[n] = load("res://assets/sprites/%s.png" % n)
	return c[n]
static func bg(n: String) -> Texture2D:
	var k := "bg/" + n
	if not c.has(k):
		var f := "res://assets/bg/%s.png" % n
		c[k] = load(f) if ResourceLoader.exists(f) else null
	return c[k]
## Libera la memoria: tiene solo i fondali del tema dato e i fogli grandi elencati.
static func trim(theme: String, big: Array) -> void:
	for k: String in c.keys():
		if k.begins_with("bg/") and not k.begins_with("bg/" + theme + "_"):
			c.erase(k)
		elif (k.begins_with("big_") or k.begins_with("totti_")) and not k.get_slice("_", 1) in big:
			c.erase(k)
		elif (k.begins_with("bigrat") or k.begins_with("boss") or k.begins_with("thumb") or k == "cards") and not k in big:
			c.erase(k)
static var title: Font = load("res://assets/fonts/title.ttf")
static var body: Font = load("res://assets/fonts/body.ttf")
const ACC := ["ffffff", "f7b41c", "fff0c8", "ffb46a", "ffd257", "9fd4ff", "ffc93c", "27e8ff", "b8f03c", "8ae04a"]
const AMB := ["fff6d8", "ffcf5a", "fff0c0", "fff4e8", "f7b41c", "dff0ff", "ff9a3c", "ff4fae", "b8f03c", "8ae04a"]
## Colore dei portali, delle luci e degli anelli.
const POR := {"grav": "ffd93c", "norm": "3c9bff", "fly": "ff9f1c", "run": "4fe07a", "dt": "ff4fc3", "dj": "58f08a", "fast": "ff5a2a", "slow": "8ad4ff", "ball": "ff5a5a", "spider": "b45aff"}
static func por(k: String) -> Color:
	return Color(POR.get(k, "a8a8d0"))
## Testo con contorno e ombra.
static func txt(o: CanvasItem, p: Vector2, s: String, size: int, col := Color.WHITE, al := HORIZONTAL_ALIGNMENT_LEFT, w := -1.0, out := 5, tit := true) -> void:
	var f := title if tit else body
	o.draw_string_outline(f, p + Vector2(0, maxf(1.0, size * 0.09)), s, al, w, size, out, Color(0.08, 0.01, 0.07, 0.9))
	o.draw_string_outline(f, p, s, al, w, size, out, Color(0.08, 0.01, 0.07))
	o.draw_string(f, p, s, al, w, size, col)
## Icona dal foglio 8x2.
static func icon(o: CanvasItem, i: int, r: Rect2, col := Color.WHITE) -> void:
	o.draw_texture_rect_region(t("icons"), r, Rect2(i % 8 * 192 + 1, i / 8 * 192 + 1, 190, 190), col)
## Forma dal foglio delle particelle.
static func bit(o: CanvasItem, i: int, r: Rect2, col := Color.WHITE) -> void:
	o.draw_texture_rect_region(t("parts"), r, Rect2(i * 64 + 1, 1, 62, 62), col)
## Fotogramma del personaggio (foglio 8x4): p = centro del corpo.
static func guy(o: CanvasItem, tx: Texture2D, f: int, r := Rect2(-32, -42, 64, 64), col := Color.WHITE) -> void:
	o.draw_texture_rect_region(tx, r, Rect2(f % 8 * 256, f / 8 * 256, 256, 256), col)
static func big(o: CanvasItem, tx: Texture2D, f: int, r: Rect2, col := Color.WHITE) -> void:
	o.draw_texture_rect_region(tx, r, Rect2(f % 4 * 512, f / 4 * 512, 512, 512), col)
