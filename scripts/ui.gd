class_name UI
extends RefCounted
## Pulsanti, pannelli e scritte. Le texture sono a 4 px per unita' e si allungano senza sgranare.

## Riquadro a nove pezzi con angoli in alta definizione.
class Box extends StyleBox:
	var tx: Texture2D
	var m := 48.0                # margine in pixel della texture
	var k := 0.25                # unita' per pixel
	var tone := Color.WHITE
	func _draw(ci: RID, r: Rect2) -> void:
		UI.nine(ci, tx, r, m, k, tone)

static func nine(ci: RID, tx: Texture2D, r: Rect2, m: float, k: float, col := Color.WHITE) -> void:
	var s := tx.get_size()
	var e := minf(m * k, minf(r.size.x, r.size.y) * 0.5)
	var X := [r.position.x, r.position.x + e, r.end.x - e, r.end.x]
	var Y := [r.position.y, r.position.y + e, r.end.y - e, r.end.y]
	var U := [0.0, m, s.x - m, s.x]
	var V := [0.0, m, s.y - m, s.y]
	for j in 3:
		for i in 3:
			var d := Rect2(X[i], Y[j], X[i + 1] - X[i], Y[j + 1] - Y[j])
			if d.size.x > 0.01 and d.size.y > 0.01:
				RenderingServer.canvas_item_add_texture_rect_region(ci, d, tx.get_rid(), Rect2(U[i], V[j], U[i + 1] - U[i], V[j + 1] - V[j]), col)

## Margine laterale (in unita' di gioco) per notch, Dynamic Island e angoli arrotondati.
static func inset(width: float) -> float:
	var w := DisplayServer.window_get_size()
	if not OS.has_feature("mobile") or w.x <= 0:
		return 0.0
	var s := DisplayServer.get_display_safe_area()
	if s.size.x <= 0:
		return 0.0
	var side: float = max(s.position.x, w.x - s.end.x, 0)
	return min(side * width / w.x, 80.0)

const M := {"panel": 64.0, "panel_t": 64.0, "card": 64.0, "card_y": 64.0}
static var _c := {}
static func sb(n: String) -> StyleBox:
	if not _c.has(n):
		var s := Box.new()
		s.tx = Art.t("ui_" + n)
		s.m = M.get(n, 52.0)
		s.k = 0.25
		s.content_margin_left = 4; s.content_margin_right = 4
		s.content_margin_top = 3 if n != "btn_p" else 6
		s.content_margin_bottom = 8 if n != "btn_p" else 5
		_c[n] = s
	return _c[n]

## kind: "btn" rosso, "btn_y" oro, "btn_g" verde, "btn_b" blu, "btn_d" scuro
static func button(parent: Node, txt: String, r: Rect2, cb: Callable, size := 14, kind: Variant = "btn") -> Button:
	if kind is bool:
		kind = "btn_y" if kind else "btn"
	var b := Button.new()
	b.text = txt
	b.position = r.position
	b.size = r.size
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_override("font", Art.title)
	b.add_theme_font_size_override("font_size", size)
	b.add_theme_stylebox_override("normal", sb(kind))
	b.add_theme_stylebox_override("hover", sb(kind))
	b.add_theme_stylebox_override("pressed", sb("btn_p" if kind == "btn" else kind))
	b.add_theme_stylebox_override("disabled", sb("off"))
	var y: bool = kind == "btn_y"
	for k in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color"]:
		b.add_theme_color_override(k, Color("6a1604") if y else Color.WHITE)
	b.add_theme_color_override("font_disabled_color", Color("c0b8d0"))
	b.add_theme_color_override("font_outline_color", Color("fff0a0") if y else Color(0.12, 0.01, 0.07, 0.85))
	b.add_theme_constant_override("outline_size", 2 if y else 4)
	b.add_theme_constant_override("line_spacing", -1)
	b.pivot_offset = r.size / 2
	b.button_down.connect(func():
		b.create_tween().tween_property(b, "scale", Vector2(0.93, 0.93), 0.05)
		Snd.play("click"))
	b.button_up.connect(func(): b.create_tween().tween_property(b, "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT))
	b.pressed.connect(cb)
	parent.add_child(b)
	return b

## Disegna un'icona del foglio sopra un pulsante (o altrove).
static func icon(parent: Node, i: int, r: Rect2, col := Color.WHITE) -> Control:
	var c := Control.new()
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.position = r.position; c.size = r.size
	c.draw.connect(func(): Art.icon(c, i, Rect2(Vector2.ZERO, r.size), col))
	parent.add_child(c)
	return c

static func label(parent: Node, txt: String, r: Rect2, size := 14, col := "fff3d0", al := HORIZONTAL_ALIGNMENT_CENTER, title := false, wrap := false) -> Label:
	var l := Label.new()
	if wrap:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.text = txt
	l.position = r.position
	l.horizontal_alignment = al
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.add_theme_font_override("font", Art.title if title else Art.body)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_constant_override("line_spacing", 0 if title else -1)
	l.add_theme_color_override("font_color", Color(col))
	l.add_theme_color_override("font_outline_color", Color("1a0514"))
	l.add_theme_constant_override("outline_size", (5 if size < 22 else 9) if title else 3)
	l.add_theme_color_override("font_shadow_color", Color(0.05, 0, 0.05, 0.55))
	l.add_theme_constant_override("shadow_offset_x", 0)
	l.add_theme_constant_override("shadow_offset_y", 1 if size < 22 else 3)
	l.add_theme_constant_override("shadow_outline_size", 5 if title else 3)
	l.size = r.size
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(l)
	l.size = r.size
	return l

static func panel(parent: Node, r: Rect2, kind := "panel") -> Panel:
	var p := Panel.new()
	p.position = r.position
	p.size = r.size
	p.add_theme_stylebox_override("panel", sb(kind))
	parent.add_child(p)
	return p
## Barra arrotondata disegnata al volo.
static func bar(o: CanvasItem, r: Rect2, f: float, kind := "fill") -> void:
	var ci := o.get_canvas_item()
	nine(ci, Art.t("ui_bar"), r, 35.0, r.size.y / 72.0)
	if f > 0.001:
		var w := maxf(r.size.y, r.size.x * clampf(f, 0, 1))
		nine(ci, Art.t("ui_" + kind), Rect2(r.position, Vector2(w, r.size.y)), 35.0, r.size.y / 72.0)
