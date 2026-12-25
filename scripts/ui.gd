class_name UI
extends RefCounted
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

static func sb(n: String) -> StyleBoxTexture:
	var s := StyleBoxTexture.new()
	s.texture = Art.t("ui_" + n)
	s.set_texture_margin_all(8)
	s.set_content_margin_all(4)
	return s

static func button(parent: Node, txt: String, r: Rect2, cb: Callable, size := 10, yellow := false) -> Button:
	var b := Button.new()
	b.text = txt
	b.position = r.position
	b.size = r.size
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_override("font", Art.title)
	b.add_theme_font_size_override("font_size", size)
	b.add_theme_stylebox_override("normal", sb("btn_y" if yellow else "btn"))
	b.add_theme_stylebox_override("hover", sb("btn_y" if yellow else "btn"))
	b.add_theme_stylebox_override("pressed", sb("btn_p"))
	b.add_theme_stylebox_override("disabled", sb("off"))
	for k in ["font_color", "font_hover_color"]:
		b.add_theme_color_override(k, Color("5a0a18") if yellow else Color("fff3d0"))
	b.add_theme_color_override("font_pressed_color", Color("f7b41c"))
	b.add_theme_color_override("font_disabled_color", Color("9a94a8"))
	b.pivot_offset = r.size / 2
	b.button_down.connect(func():
		b.scale = Vector2(0.94, 0.94)
		Snd.play("click"))
	b.button_up.connect(func(): b.create_tween().tween_property(b, "scale", Vector2.ONE, 0.12).set_trans(Tween.TRANS_BACK))
	b.pressed.connect(cb)
	parent.add_child(b)
	return b

static func label(parent: Node, txt: String, r: Rect2, size := 16, col := "fff3d0", al := HORIZONTAL_ALIGNMENT_CENTER, title := false, wrap := false) -> Label:
	var l := Label.new()
	if wrap:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.text = txt
	l.position = r.position
	l.horizontal_alignment = al
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.add_theme_font_override("font", Art.title if title else Art.body)
	l.add_theme_font_size_override("font_size", size if title else size + 3)
	l.add_theme_constant_override("line_spacing", 3 if title else -2)
	l.add_theme_color_override("font_color", Color(col))
	l.add_theme_color_override("font_outline_color", Color("1a0510"))
	l.add_theme_constant_override("outline_size", 5 if title else 4)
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
