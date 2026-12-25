class_name Backdrop
extends Node2D
## Fondale animato con parallasse, a tempo di musica.
var theme := "menu"
var scroll := 0.0
var beat := 0.0
var ground_y := 290.0
var dim := 0.0
var pts: Array[Vector3] = []

func _ready() -> void:
	for q in 26:
		pts.append(Vector3(randf(), randf(), randf_range(0.4, 1.0)))

func set_theme(t: String) -> void:
	theme = t
	queue_redraw()

func _tile(tx: Texture2D, off: float, y: float, w: float) -> void:
	var x := -fposmod(off, 640.0)
	while x < w:
		draw_texture(tx, Vector2(x, y))
		x += 640.0

func _draw() -> void:
	var v := get_viewport_rect().size
	draw_texture_rect(Art.bg(theme + "_sky"), Rect2(0, 0, v.x, max(v.y, 360.0)), false)
	var pulse := exp(-4.0 * fposmod(beat, 1.0))
	var f2 := int(floor(beat)) % 2 != 0
	_tile(Art.bg(theme + ("_far2" if f2 else "_far")), scroll * 0.12, ground_y - 250, v.x)
	if not Save.d.lowfx:
		var col := Color(Art.AMB[int(theme)] if theme != "menu" else "f7b41c")
		for q in pts.size():
			var p := pts[q]
			var fall := 14.0 if theme in ["4", "5", "menu"] else (-16.0 if theme == "6" else 4.0)
			var x := fposmod(p.x * v.x - scroll * 0.2 * p.z + sin(beat * 0.5 + q) * 10.0, v.x)
			var y := fposmod(p.y * ground_y + beat * fall * p.z, ground_y)
			var c := col
			if theme in ["4", "5", "menu"] and q % 2 == 0:
				c = Color("e0304a") if theme != "5" else Color("4fe07a")
			c.a = 0.75 * p.z
			var s := 2.0 + p.z * 2.0
			draw_rect(Rect2(x, y, s, s * (0.4 + absf(sin(beat * 1.5 + q)) * 0.8)), c)
	_tile(Art.bg(theme + "_mid"), scroll * 0.3, ground_y - 250 - pulse * 2.0, v.x)
	if theme != "menu":
		draw_rect(Rect2(0, 0, v.x, v.y), Color(0.05, 0.0, 0.08, 0.26 + dim))
		var a := Color(Art.ACC[int(theme)])
		a.a = pulse * 0.10
		draw_rect(Rect2(0, 0, v.x, ground_y), a)
