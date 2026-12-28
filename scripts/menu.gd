class_name Menu
extends Node
## Menu principale e pagine. Quasi tutto si sfoglia a rullino (Roller).
var main: Node
var page := "home"
var arg := 0
var root: Control
var layer := CanvasLayer.new()
var bdrop := Backdrop.new()
var fxn := Node2D.new()
var hero := Node2D.new()
var hero_p := Vector2(320, 300)      # punto a terra sotto ai piedi
var hero_s := 1.0                    # lato del fotogramma / 200
var hero_on := false
var hero_tex: Texture2D
var logo: TextureRect
var tt := 0.0
var beat := 0.0
var sel := 0
var practice := false
var cat := "skin"
var pokes := 0
var bubble: Label
var rol: Roller
var live := {}               # etichette aggiornate dal rullino
var home_i := 0
var typed := ""
var fails := 0
var wait_until := 0
var slot := 0
var field := 0
var work := {}
var focus_id := ""           # skin caricata per intero al centro del rullino
const MBPM := 108.0
const CATS := ["skin", "trail", "part", "anim"]
const CARDS := [["LIVELLI", "levels", 0, "10 partite a tempo"], ["PRATICA", "practice", 1, "coi checkpoint"], ["SOPRAVVIVENZA", "surv", 2, "quanto duri?"], ["ALLENAMENTO", "drills", 3, "impara le mosse"],
	["SPOGLIATOIO", "looks", 4, "maglie e scie"], ["CLASSIFICA", "scores", 5, "i tuoi record"], ["CODICI", "codes", 6, "hai un codice?"], ["IMPOSTAZIONI", "settings", 7, "audio e grafica"], ["CREDITI", "credits", 8, "chi l'ha fatto"]]

func _ready() -> void:
	Game.load_data()
	Art.trim("menu", [Looks.cur("skin").id, "cards"])
	add_child(bdrop)
	fxn.draw.connect(_draw_fx)
	add_child(fxn)
	hero.draw.connect(_draw_hero)
	add_child(layer)
	layer.add_child(hero)
	sel = clampi(int(Save.d.last), 0, 9)
	if page == "levels":
		practice = arg >= 100
		sel = clampi(arg % 100, 0, 9)
	Snd.menu()
	get_viewport().size_changed.connect(func(): show_page(page))
	show_page(page)
	var u := Save.new_unlocks()
	if not u.is_empty():
		toast("SBLOCCATO: " + ", ".join(u.slice(0, 3)) + ("" if u.size() < 4 else " E ALTRI %d!" % (u.size() - 3)))

func vs() -> Vector2:
	return get_viewport().get_visible_rect().size

func _process(dt: float) -> void:
	tt += dt
	beat = Snd.music.get_playback_position() * MBPM / 60.0 if Snd.music.playing else tt * 1.8
	bdrop.beat = beat
	bdrop.scroll += dt * 26
	bdrop.ground_y = vs().y - 70
	bdrop.queue_redraw()
	fxn.queue_redraw()
	hero.queue_redraw()
	if logo:
		logo.scale = Vector2.ONE * (logo.get_meta("s") * (1.0 + 0.03 * exp(-4 * fposmod(beat, 1.0))))
		logo.rotation = sin(tt * 1.4) * 0.014

## Velo scuro dietro alle pagine e prato in basso.
func _draw_fx() -> void:
	var v := vs()
	var g := v.y - 70.0
	var off := fposmod(bdrop.scroll, 256.0)
	var x := -off
	while x < v.x:
		fxn.draw_texture_rect(Art.t("ground4"), Rect2(x, g - 8, 256, 128), false)
		x += 256.0
	fxn.draw_texture_rect(Art.t("grad"), Rect2(0, g - 30, v.x, 110), false, Color(0.05, 0, 0.09, 0.85))
	if page != "home":
		fxn.draw_rect(Rect2(0, 0, v.x, v.y), Color(0.07, 0.01, 0.12, 0.58))
	fxn.draw_texture_rect(Art.t("vig"), Rect2(-20, -20, v.x + 40, v.y + 40), false, Color(0.04, 0, 0.08, 0.75))

func show_page(p: String) -> void:
	page = p
	logo = null
	bubble = null
	rol = null
	hero_tex = null
	live = {}
	focus_id = ""
	if root:
		root.queue_free()
	root = Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(root)
	layer.move_child(root, 0)
	hero_on = p in ["home", "maker"]
	call("_" + p)
	if p != "home":
		UI.button(root, "<", Rect2(18 + UI.inset(vs().x), 8, 48, 44), back, 22, "btn")
	root.modulate.a = 0.0
	root.pivot_offset = vs() / 2
	root.scale = Vector2(0.96, 0.96)
	var t := create_tween().set_parallel()
	t.tween_property(root, "modulate:a", 1.0, 0.16)
	t.tween_property(root, "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

func open(p: String) -> void:
	if Demo.on and p in ["surv", "codes"]:
		_locked()
		return
	match p:
		"levels": practice = false; show_page("levels")
		"practice": practice = true; show_page("levels")
		"surv": main.play("survival", 0)
		_: show_page(p)

func _locked() -> void:
	Snd.play("fail")
	toast(Demo.MSG)

func _start_level(i: int) -> void:
	if Demo.level_ok(i):
		main.play("practice" if practice else "level", i)
	else:
		_locked()

func _start_drill(i: int) -> void:
	if Demo.on and i >= Demo.DRILLS:
		_locked()
	else:
		main.play("drill", i)

func back() -> void:
	Save.save_all()
	if page == "home":
		if not OS.has_feature("web"):
			get_tree().quit()
	elif page == "maker":
		show_page("looks")
	else:
		show_page("home")

func _unhandled_key_input(e: InputEvent) -> void:
	if not e.is_pressed() or e.is_echo():
		return
	if page == "codes" and e.keycode >= KEY_0 and e.keycode <= KEY_9:
		_digit(str(e.keycode - KEY_0))
	elif page == "codes" and e.keycode == KEY_BACKSPACE:
		_digit("<")
	elif page == "codes" and e.keycode == KEY_ENTER:
		_digit("OK")
	elif rol and e.keycode in [KEY_LEFT, KEY_RIGHT]:
		rol.go(rol.target + (1 if e.keycode == KEY_RIGHT else -1))
	elif rol and e.keycode in [KEY_ENTER, KEY_SPACE]:
		rol.chosen.emit(rol.cur)

## Titolo della pagina su nastro.
func head(s: String) -> void:
	var v := vs()
	var w := Art.title.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x + 70
	var c := Control.new()
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(c)
	c.draw.connect(func():
		var m := v.x / 2
		c.draw_colored_polygon(PackedVector2Array([Vector2(m - w / 2, 8), Vector2(m + w / 2, 8), Vector2(m + w / 2 - 14, 46), Vector2(m - w / 2 + 14, 46)]), Color("7a0420"))
		c.draw_colored_polygon(PackedVector2Array([Vector2(m - w / 2, 8), Vector2(m + w / 2, 8), Vector2(m + w / 2 - 13, 42), Vector2(m - w / 2 + 13, 42)]), Color("e8203c"))
		c.draw_colored_polygon(PackedVector2Array([Vector2(m - w / 2, 8), Vector2(m + w / 2, 8), Vector2(m + w / 2 - 2, 13), Vector2(m - w / 2 + 2, 13)]), Color("ff7a78")))
	UI.label(root, s, Rect2(v.x / 2 - 240, 9, 480, 32), 24, "fff0b0", HORIZONTAL_ALIGNMENT_CENTER, true)

func toast(s: String) -> void:
	Snd.play("unlock")
	var v := vs()
	var w := minf(v.x - 40, Art.title.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 60)
	var b := Control.new()
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.position = Vector2(v.x / 2 - w / 2, -60)
	layer.add_child(b)
	UI.panel(b, Rect2(0, 0, w, 46), "card_y").mouse_filter = Control.MOUSE_FILTER_IGNORE
	UI.label(b, s, Rect2(10, 2, w - 20, 40), 16, "ffe066", HORIZONTAL_ALIGNMENT_CENTER, true, true)
	var t := b.create_tween()
	t.tween_property(b, "position:y", 50.0, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	t.tween_interval(2.6)
	t.tween_property(b, "position:y", -70.0, 0.3)
	t.tween_callback(b.queue_free)

# ---- pezzi disegnati nei rullini (origine al centro della scheda)
func _card(r: Roller, w: float, h: float, near: float, kind := "card") -> void:
	if near > 0.5:
		var g := 26.0 + 8.0 * exp(-4 * fposmod(beat, 1.0))
		r.draw_texture_rect(Art.t("glow"), Rect2(-w / 2 - g * 1.6, -h / 2 - g, w + g * 3.2, h + g * 2), false, Color(1, 0.78, 0.3, (near - 0.5) * 1.1))
	UI.nine(r.get_canvas_item(), Art.t("ui_" + (kind if near <= 0.5 or kind != "card" else "card_y")), Rect2(-w / 2, -h / 2, w, h), 64.0, 0.25)
func _shade(r: Roller, w: float, h: float, near: float) -> void:
	if near < 0.98:
		UI.nine(r.get_canvas_item(), Art.t("ui_bar"), Rect2(-w / 2 + 1, -h / 2 + 1, w - 2, h - 3), 35.0, 0.36, Color(0.5, 0.2, 0.7, 0.62 * (1.0 - near)))
func _txt(r: CanvasItem, s: String, y: float, w: float, size := 14, col := Color.WHITE, title := true) -> void:
	var f := Art.title if title else Art.body
	while size > 8 and f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x > w - 8:
		size -= 1
	Art.txt(r, Vector2(-w / 2, y), s, size, col, HORIZONTAL_ALIGNMENT_CENTER, w, (5 if size < 22 else 8) if title else 3, title)
func _lock(r: Roller, p: Vector2, k := 1.0) -> void:
	Art.icon(r, 6, Rect2(p - Vector2(24, 24) * k, Vector2(48, 48) * k))

# ------------------------------------------------------------ HOME
func _home() -> void:
	var v := vs()
	bdrop.set_theme("menu")
	var cx := v.x * 0.63
	logo = TextureRect.new()
	logo.texture = Art.t("logo")
	var ls := logo.texture.get_size()
	var s: float = minf(292.0 / ls.x, (v.y - 206.0) / ls.y)
	logo.set_meta("s", s)
	logo.scale = Vector2(s, s)
	logo.pivot_offset = ls / 2
	logo.position = Vector2(cx, 4 + ls.y * s / 2) - ls / 2
	logo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(logo)
	if Demo.on:
		var dm := UI.label(root, "DEMO", Rect2(cx + 90, 14, 100, 28), 24, "7dffa0", HORIZONTAL_ALIGNMENT_CENTER, true)
		dm.rotation = 0.16
	hero_p = Vector2(v.x * 0.24, v.y - 118)
	hero_s = minf(1.24, (v.y - 128.0) / 186.0)
	var hb := Button.new()       # easter egg: tocca er Capitano
	hb.flat = true
	hb.focus_mode = Control.FOCUS_NONE
	for k in ["normal", "hover", "pressed"]:
		hb.add_theme_stylebox_override(k, StyleBoxEmpty.new())
	hb.position = hero_p + Vector2(-60, -190)
	hb.size = Vector2(120, 190)
	hb.pressed.connect(_poke)
	root.add_child(hb)
	var l: Dictionary = Game.data.levels[next_level()]
	var py := v.y - 192.0
	var pb := UI.button(root, "GIOCA", Rect2(cx - 112, py, 224, 66), func(): main.play("level", next_level()), 34, "btn_y")
	var tw := pb.create_tween().set_loops()
	tw.tween_property(pb, "scale", Vector2(1.035, 1.035), 0.55).set_trans(Tween.TRANS_SINE)
	tw.tween_property(pb, "scale", Vector2.ONE, 0.55).set_trans(Tween.TRANS_SINE)
	UI.label(root, "LIVELLO %d: %s  %d%%" % [next_level() + 1, l.name, Save.best(l.id)], Rect2(cx - 150, py + 63, 300, 18), 13, "ffe9b8", HORIZONTAL_ALIGNMENT_CENTER, true)
	bubble = UI.label(root, "", Rect2(v.x * 0.24 - 110, 12, 220, 24), 16, "ffe066", HORIZONTAL_ALIGNMENT_CENTER, true)
	rol = Roller.make(root, Rect2(0, v.y - 108, v.x, 104), CARDS.size(), 128, home_i, func(r: Roller, i: int, near: float):
		_card(r, 122, 94, near)
		var up := -5.0 * near * absf(sin(beat * PI))
		Art.icon(r, CARDS[i][2], Rect2(-28, -46 + up, 56, 56))
		_txt(r, CARDS[i][0], 25, 118, 14, Color("ffe066") if near > 0.5 else Color.WHITE)
		_txt(r, CARDS[i][3], 38, 118, 10, Color("d8c4e8"), false)
		if Demo.on and CARDS[i][1] in ["surv", "codes"]:
			_lock(r, Vector2(44, -34), 0.6)
		_shade(r, 122, 94, near))
	rol.changed.connect(func(i): home_i = i)
	rol.chosen.connect(func(i):
		home_i = i
		Snd.play("click")
		open(CARDS[i][1]))

func next_level() -> int:
	var l: int = clampi(int(Save.d.last), 0, 9)
	if Demo.on:
		if not l in Demo.LEVELS:
			l = 0
		if Save.d.done.has(Game.data.levels[l].id) and Demo.next(l) > 0:
			l = Demo.next(l)
		return l
	if Save.d.done.has(Game.data.levels[l].id) and l < 9:
		return l + 1
	return l

func _poke() -> void:
	pokes += 1
	Snd.play("kick", 1.0 + pokes * 0.05)
	var s := ["Aho, fermo co' le mani!", "Me spettini!", "Sto a palleggia'...", "E daje!", "Ancora?!", "So' ar settimo palleggio...", "Otto...", "Nove...", "DIECI!"]
	bubble.text = s[min(pokes - 1, 8)]
	if pokes == 10 and not Save.d.secret:
		Save.d.secret = true
		var u := Save.new_unlocks()
		Save.save_all()
		toast("EASTER EGG! SBLOCCATO: " + ", ".join(u))
	elif pokes == 27:
		toast("27 TOCCHI: MO' SEI PRONTO PE' ER 2027!")

func _draw_hero() -> void:
	if not hero_on:
		return
	var tx := hero_tex if hero_tex else Art.t("big_" + Looks.cur("skin").id)
	var ph := fposmod(tt * 1.25, 1.0)
	var w := 200.0 * hero_s
	hero.draw_set_transform(hero_p + Vector2(0, -w * 0.42), tt * 0.12)
	hero.draw_texture_rect(Art.t("rays"), Rect2(-w * 0.95, -w * 0.95, w * 1.9, w * 1.9), false, Color(1, 0.72, 0.3, 0.42))
	hero.draw_set_transform(Vector2.ZERO)
	hero.draw_texture_rect(Art.t("glow"), Rect2(hero_p + Vector2(-w * 0.62, -w * 1.02), Vector2(w * 1.24, w * 1.24)), false, Color(1, 0.62, 0.25, 0.40))
	hero.draw_texture_rect(Art.t("shadow"), Rect2(hero_p + Vector2(-w * 0.26, -w * 0.05), Vector2(w * 0.52, w * 0.1)), false, Color(0, 0, 0.02, 0.8))
	Art.big(hero, tx, int(ph * 16) % 16, Rect2(hero_p + Vector2(-w / 2, -w * 0.93), Vector2(w, w)))
	var k := fposmod(ph - 0.25, 1.0)
	var u := sin(k * PI)
	var bp := hero_p + Vector2(0.19 * w, (-0.22 - u * 0.52) * w)
	var br := w * 0.135
	hero.draw_texture_rect(Art.t("shadow"), Rect2(hero_p.x + 0.19 * w - br * 0.8, hero_p.y - w * 0.03, br * 1.6, w * 0.06), false, Color(0, 0, 0.02, 0.6 - 0.35 * u))
	hero.draw_set_transform(bp, tt * 5)
	hero.draw_texture_rect(Art.t("ball"), Rect2(-br, -br, br * 2, br * 2), false)
	hero.draw_set_transform(Vector2.ZERO)

# ------------------------------------------------------------ LIVELLI
func _levels() -> void:
	var v := vs()
	head("PRATICA" if practice else "LIVELLI")
	var th := func(i: int) -> void: bdrop.set_theme(str(int(Game.data.levels[i].theme)))
	th.call(sel)
	var H := minf(228.0, v.y - 134.0)
	rol = Roller.make(root, Rect2(0, 54, v.x, H), Game.data.levels.size(), 322, sel, func(r: Roller, i: int, near: float):
		var l: Dictionary = Game.data.levels[i]
		var h := H - 12
		var y0 := -h / 2
		_card(r, 306, h, near)
		var ph := h - 88.0
		var a := Rect2(-143, y0 + 10, 286, ph)
		var tx := Art.t("thumb%d" % int(l.theme))
		var sx := sin(tt * 0.5) * 8.0 * near
		var th2 := 600.0 * ph / 286.0
		r.draw_texture_rect_region(tx, a, Rect2(20 + sx, 288 - th2, 600, th2))
		r.draw_texture_rect(Art.t("grad"), Rect2(a.position.x, a.end.y - 40, a.size.x, 40), false, Color(0.08, 0, 0.12, 0.75))
		var hop := absf(sin(beat * PI)) * 20.0 * near
		var hy := y0 + 10 + ph * 0.785
		r.draw_texture_rect(Art.t("shadow"), Rect2(-20 + hop * 0.2, hy - 4, 40 - hop * 0.4, 8), false, Color(0, 0, 0, 0.6))
		Art.guy(r, Art.t("totti_" + Looks.cur("skin").id), 12 if hop > 8 else (int(beat * 6) % 12 if near > 0.5 else 0), Rect2(-36, hy - 65 - hop, 72, 72))
		r.draw_circle(Vector2(-126, y0 + 27), 19, Color("1a0514"), true, -1, true)
		r.draw_circle(Vector2(-126, y0 + 27), 16.5, Color("ffc21e"), true, -1, true)
		Art.txt(r, Vector2(-146, y0 + 35), str(i + 1), 22, Color("6a1604"), HORIZONTAL_ALIGNMENT_CENTER, 40, 0)
		_txt(r, l.name, y0 + ph + 12, 290, 24, Color("ffe066"))
		for q in 10:
			Art.bit(r, 2, Rect2(-78 + q * 15.8, y0 + ph + 18, 14, 14), Color.WHITE if q < int(l.stars) else Color(0.28, 0.16, 0.36, 0.85))
		_txt(r, "%s  -  %d BPM" % [l.diff, int(l.bpm)], y0 + ph + 44, 290, 12, Color("ff9a7a") if int(l.stars) > 5 else Color("e8d8ff"), false)
		for q in 2:
			var p := Save.best(l.id, q == 1)
			var br := Rect2(-138 + q * 142, y0 + ph + 50, 134, 17)
			UI.bar(r, br, p / 100.0, "fill" if q == 0 else "fill_g")
			r.draw_set_transform_matrix(_base(r, i) * Transform2D(0, Vector2(br.get_center().x, br.position.y)))
			_txt(r, "%s %d%%" % [["NORMALE", "PRATICA"][q], p], 12.5, 134, 11)
			r.draw_set_transform_matrix(_base(r, i))
		var md := int(Save.d.medals.get(l.id, 0))
		if md == 0 and Save.d.done.has(l.id):
			md = 1
		if md > 0:
			var g := 1.0 + 0.05 * sin(tt * 3)
			Art.icon(r, [12, 11, 10][md - 1], Rect2(Vector2(118, y0 + 32) - Vector2(26, 26) * g, Vector2(52, 52) * g))
		if not Demo.level_ok(i):
			UI.nine(r.get_canvas_item(), Art.t("ui_bar"), Rect2(-152, y0 + 1, 304, h - 3), 35.0, 0.36, Color(0.6, 0.3, 0.8, 0.85))
			_lock(r, Vector2(0, -24), 1.6)
			_txt(r, "DAL 30 DICEMBRE", 34, 280, 20, Color("ffe066"))
			_txt(r, "nel gioco completo", 52, 280, 13, Color.WHITE, false)
		_shade(r, 306, h, near))
	rol.changed.connect(func(i):
		sel = i
		th.call(i))
	rol.chosen.connect(func(i): sel = i; _start_level(sel))
	var by := v.y - 72.0
	UI.button(root, "GIOCA", Rect2(v.x / 2 - 164, by, 200, 60), func(): _start_level(sel), 28, "btn_y")
	UI.button(root, "NORMALE" if practice else "PRATICA", Rect2(v.x / 2 + 44, by, 120, 60), func(): practice = not practice; show_page("levels"), 16, "btn_b" if practice else "btn_g")

# ------------------------------------------------------------ ALLENAMENTO
func _drills() -> void:
	head("ALLENAMENTO")
	bdrop.set_theme("0")
	var v := vs()
	var ico := ["spike0", "block0", "pad", "gorb", "spoon", "portal_dt", "portal_dj", "rollball", "ropeend", "portal_fast"]
	rol = Roller.make(root, Rect2(0, 60, v.x, 186), Game.data.drills.size(), 206, arg if arg < 10 else 0, func(r: Roller, i: int, near: float):
		_card(r, 194, 166, near)
		r.draw_texture_rect(Art.t("glow"), Rect2(-80, -96, 160, 140), false, Color(1, 0.8, 0.4, 0.28))
		var tx := Art.t(ico[i])
		var up := -6 * near * absf(sin(beat * PI))
		if ico[i].begins_with("portal"):
			for q in 2:
				r.draw_texture_rect_region(tx, Rect2(-17, -72 + up, 34, 94), Rect2(q * 192, 0, 192, 528))
		else:
			var k: float = min(78.0 / tx.get_height(), 104.0 / tx.get_width())
			var sz := tx.get_size() * k
			r.draw_texture_rect(tx, Rect2(-sz / 2 + Vector2(0, -26 + up), sz), false)
		Art.txt(r, Vector2(-84, -54), str(i + 1), 20, Color("ffc21e"))
		_txt(r, Game.data.drills[i].name, 48, 184, 18, Color("ffe066"))
		_txt(r, "Tocca per provare", 66, 184, 12, Color("d8c4e8"), false)
		if Demo.on and i >= Demo.DRILLS:
			_lock(r, Vector2(0, -26), 1.4)
		_shade(r, 194, 166, near))
	rol.chosen.connect(func(i): _start_drill(i))
	live.t = UI.label(root, Game.data.drills[rol.cur].text, Rect2(20, 250, v.x - 40, 24), 15)
	rol.changed.connect(func(i): live.t.text = Game.data.drills[i].text)
	UI.button(root, "PROVA", Rect2(v.x / 2 - 100, v.y - 72, 200, 58), func(): _start_drill(rol.cur), 26, "btn_y")

# ------------------------------------------------------------ SPOGLIATOIO
func _looks() -> void:
	var v := vs()
	bdrop.set_theme("menu")
	var names := ["SKIN", "SCIE", "EFFETTI", "SALTI"]
	var x := v.x / 2 - 204.0
	for q in 4:
		UI.button(root, names[q], Rect2(x + q * 104, 8, 98, 44), func(): cat = CATS[q]; show_page("looks"), 17, "btn_y" if cat == CATS[q] else "btn_d")
	var l := Looks.list(cat)
	var now := clampi(int(Save.d[cat]), 0, l.size() - 1)
	var H := minf(214.0, v.y - 146.0)
	rol = Roller.make(root, Rect2(0, 56, v.x, H), l.size(), 166, now, func(r: Roller, i: int, near: float):
		var e: Dictionary = l[i]
		var ok := Save.ok(e.c)
		var h := H - 14
		_card(r, 156, h, near)
		var dark := Color.WHITE if ok else Color(0.10, 0.05, 0.16, 0.95)
		match cat:
			"skin":
				r.draw_set_transform_matrix(_base(r, i) * Transform2D(tt * 0.3, Vector2(0, -12)))
				r.draw_texture_rect(Art.t("rays"), Rect2(-86, -86, 172, 172), false, Color(1, 0.78, 0.35, 0.34 * near + 0.08))
				r.draw_set_transform_matrix(_base(r, i))
				r.draw_texture_rect(Art.t("shadow"), Rect2(-38, h / 2 - 46, 76, 14), false, Color(0, 0, 0, 0.6))
				var pr := Rect2(-80, h / 2 - 38 - 149, 160, 160)
				if e.id == focus_id and near > 0.6:
					Art.big(r, Art.t("big_" + e.id), int(fposmod(tt * 1.25, 1.0) * 16) % 16, pr, dark)
				else:
					Looks.portrait(r, e.id, pr, dark)
			"trail":
				for m in e.col.size():
					var hh: float = 52.0 / e.col.size()
					var pts := PackedVector2Array(); var cl := PackedColorArray(); var ix := PackedInt32Array()
					for q in 16:
						var u := q / 15.0
						for z in 2:
							pts.append(Vector2(-68 + q * 7.2, -34 + (m + z) * hh + sin(tt * 4 + q * 0.5) * 9))
							var c := Color(e.col[m]) * dark
							c.a = u
							cl.append(c)
						if q < 15: ix.append_array([q * 2, q * 2 + 1, q * 2 + 2, q * 2 + 1, q * 2 + 3, q * 2 + 2])
					RenderingServer.canvas_item_add_triangle_array(r.get_canvas_item(), ix, pts, cl)
				Art.guy(r, Art.t("totti_" + Looks.cur("skin").id), int(beat * 6) % 12, Rect2(4, -50 + sin(tt * 4 + 7) * 9, 82, 82), dark)
			"part":
				for q in 9:
					var a := q * TAU / 9 + tt * 0.8
					var d := 34.0 + 16.0 * sin(tt * 3 + q)
					Art.bit(r, e.i, Rect2(Vector2(cos(a), sin(a)) * d + Vector2(-14, -30), Vector2(28, 28)), dark)
			"anim":
				var u := fposmod(tt * 1.1, 1.4) / 1.0
				var j := clampf(u, 0, 1)
				var rot := 0.0
				var sx := 1.0
				match e.id:
					"flip": rot = j * TAU
					"spoon": rot = -sin(j * PI) * 1.1
					"twist": sx = cos(j * TAU)
				r.draw_set_transform_matrix(_base(r, i) * Transform2D(rot, Vector2(1.6 * (sx if absf(sx) > 0.08 else 0.08), 1.6), 0, Vector2(0, 22 - sin(j * PI) * 50)))
				Art.guy(r, Art.t("totti_" + Looks.cur("skin").id), (12 if j < 0.4 else 14) if j < 1 else 0, Rect2(-32, -42, 64, 64), dark)
				r.draw_set_transform_matrix(_base(r, i))
		if not ok:
			_lock(r, Vector2(0, -14), 1.4)
		elif int(Save.d[cat]) == i:
			UI.nine(r.get_canvas_item(), Art.t("ui_fill_g"), Rect2(-36, -h / 2 + 8, 72, 20), 35.0, 0.27)
			_txt(r, "IN USO", -h / 2 + 22.5, 72, 12)
		_txt(r, e.n, h / 2 - 17, 150, 16, Color("ffe066") if ok else Color("b0a4c4"))
		_shade(r, 156, h, near))
	live.u = UI.label(root, "", Rect2(20, v.y - 91, v.x - 40, 20), 13)
	var dlc: bool = Save.d.dlc and cat == "skin"
	live.b = UI.button(root, "INDOSSA", Rect2(v.x / 2 - (196 if dlc else 105), v.y - 68, 210, 56), func(): _wear(rol.cur), 24, "btn_y")
	if dlc:
		UI.button(root, "CREA SKIN", Rect2(v.x / 2 + 22, v.y - 68, 174, 56), func(): slot = 0; _load_slot(); show_page("maker"), 20, "btn_b")
	rol.changed.connect(_look_info)
	rol.chosen.connect(_wear)
	_look_info(rol.cur)

## Trasformazione di base della scheda i dentro al rullino.
func _base(r: Roller, i: int) -> Transform2D:
	var d: float = i - r.pos
	var k := 1.0 - r.shrink * minf(absf(d), 1.0) - 0.05 * maxf(0.0, absf(d) - 1.0)
	return Transform2D(0, Vector2(k, k), 0, Vector2(r.size.x / 2 + d * r.gap, r.size.y / 2 + absf(d) * 3))

func _look_info(i: int) -> void:
	var e: Dictionary = Looks.list(cat)[i]
	var ok := Save.ok(e.c)
	live.u.text = "" if ok else "BLOCCATO - " + e.u
	live.b.text = "IN USO" if int(Save.d[cat]) == i and ok else ("INDOSSA" if ok else "BLOCCATO")
	live.b.disabled = not ok or int(Save.d[cat]) == i
	if cat == "skin":               # il foglio grande si carica solo quando il rullino si ferma
		var id: String = e.id
		get_tree().create_timer(0.22).timeout.connect(func():
			if page == "looks" and cat == "skin" and rol and rol.cur == i and focus_id != id:
				Art.trim(bdrop.theme, [id, Looks.cur("skin").id, "cards"])
				Art.t("big_" + id)
				focus_id = id)

func _wear(i: int) -> void:
	if not Save.ok(Looks.list(cat)[i].c):
		Snd.play("fail")
		return
	if int(Save.d[cat]) != i:
		Save.d[cat] = i
		Save.save_all()
		Snd.play("check")
	_look_info(i)

# ------------------------------------------------------------ CREA SKIN (serve il codice)
func _load_slot() -> void:
	work = (Save.d.custom[slot] as Dictionary).duplicate() if slot < Save.d.custom.size() else Painter.blank()

func _paint() -> void:
	Painter.live(self, work, func(tx: Texture2D): hero_tex = tx)

func _maker() -> void:
	if not Save.d.dlc:
		show_page.call_deferred("looks")
		return
	head("CREA LA TUA SKIN")
	bdrop.set_theme("menu")
	var v := vs()
	hero_p = Vector2(v.x / 2 - 206, v.y - 70)
	hero_s = 1.12
	_paint()
	var x := v.x / 2 - 96.0
	for q in 3:
		var used: bool = q < Save.d.custom.size()
		var b := UI.button(root, str(q + 1), Rect2(v.x / 2 - 282 + q * 52, v.y - 56, 48, 46), func(): slot = q; _load_slot(); show_page("maker"), 18, "btn_y" if slot == q else "btn_d")
		b.disabled = q > Save.d.custom.size()
		if not used and not b.disabled:
			b.text = "+"
	rol = Roller.make(root, Rect2(x, 54, 384, 52), Painter.NAMES.size(), 156, field, func(r: Roller, i: int, near: float):
		UI.nine(r.get_canvas_item(), Art.t("ui_btn_y" if near > 0.5 else "ui_btn_d"), Rect2(-74, -21, 148, 44), 52.0, 0.25)
		_txt(r, Painter.NAMES[i], 5, 142, 16, Color("fff3d0")))
	rol.clip_contents = true
	rol.changed.connect(func(i): field = i; _swatches())
	live.box = Control.new()
	root.add_child(live.box)
	_swatches()
	UI.button(root, "A CASO", Rect2(x, v.y - 62, 116, 52), func():
		for p in Painter.PARTS:
			work[p] = randi() % Painter.COLS.size()
		work.acc = randi() % Painter.ACC.size()
		_paint()
		_swatches(), 18, "btn_b")
	UI.button(root, "SALVA E INDOSSA", Rect2(x + 124, v.y - 62, 260, 52), _save_skin, 20, "btn_y")

func _swatches() -> void:
	for c in live.box.get_children():
		c.queue_free()
	var x := vs().x / 2 - 96.0
	if field == 6:
		for q in Painter.ACC.size():
			UI.button(live.box, Painter.ACC[q], Rect2(x + (q % 2) * 194, 114 + (q / 2) * 58, 188, 52), func(): work.acc = q; _paint(); _swatches(), 18, "btn_y" if int(work.acc) == q else "btn_d")
		return
	var key: String = Painter.PARTS[field]
	for q in Painter.COLS.size():
		var b := Button.new()
		b.focus_mode = Control.FOCUS_NONE
		b.position = Vector2(x + (q % 8) * 48.5, 114 + (q / 8) * 58)
		b.size = Vector2(43, 50)
		var s := StyleBoxFlat.new()
		s.bg_color = Color(Painter.COLS[q])
		s.set_corner_radius_all(11)
		s.anti_aliasing = true
		s.set_border_width_all(4 if int(work[key]) == q else 2)
		s.border_color = Color("ffffff") if int(work[key]) == q else Color("1a0510")
		s.shadow_size = 3; s.shadow_color = Color(0, 0, 0, 0.35); s.shadow_offset = Vector2(0, 2)
		for k in ["normal", "hover", "pressed"]:
			b.add_theme_stylebox_override(k, s)
		b.pressed.connect(func():
			work[key] = q
			Snd.play("click")
			_paint()
			_swatches())
		live.box.add_child(b)

func _save_skin() -> void:
	if slot < Save.d.custom.size():
		Save.d.custom[slot] = work.duplicate()
	else:
		slot = Save.d.custom.size()
		Save.d.custom.append(work.duplicate())
	Painter.forget(slot)
	Save.d.skin = Looks.ALL.skin.size() + 1 + slot
	Save.save_all()
	await Painter.prepare(self)
	cat = "skin"
	show_page("looks")
	toast("SKIN SALVATA! STAI UNA FAVOLA.")

# ------------------------------------------------------------ CODICI
func _codes() -> void:
	head("CODICI")
	bdrop.set_theme("menu")
	typed = ""
	var v := vs()
	var x := v.x / 2 - 262.0
	UI.panel(root, Rect2(x, 58, 256, v.y - 74))
	UI.label(root, "Hai un codice? Scrivilo qui!", Rect2(x + 10, 74, 236, 24), 15, "ffd257")
	UI.panel(root, Rect2(x + 20, 104, 216, 54), "panel_t")
	live.s = UI.label(root, "", Rect2(x + 16, 108, 224, 44), 32, "ffffff", HORIZONTAL_ALIGNMENT_CENTER, true)
	live.m = UI.label(root, "", Rect2(x + 18, 168, 220, 116), 15, "fff3d0", HORIZONTAL_ALIGNMENT_CENTER, false, true)
	var ks := ["1", "2", "3", "4", "5", "6", "7", "8", "9", "<", "0", "OK"]
	var kh := (v.y - 74) / 4.0
	for q in 12:
		UI.button(root, ks[q], Rect2(x + 270 + (q % 3) * 86, 58 + (q / 3) * kh, 80, kh - 5), func(): _digit(ks[q]), 26, "btn_y" if ks[q] == "OK" else ("btn" if ks[q] == "<" else "btn_b"))
	_digit("")

func _digit(k: String) -> void:
	if k == "<":
		typed = typed.left(-1)
	elif k == "OK":
		_try_code()
		return
	elif typed.length() < 10:
		typed += k
	live.s.text = typed if typed != "" else "- - -"

func _try_code() -> void:
	if typed == "":
		return
	var now := Time.get_ticks_msec()
	if now < wait_until:
		live.m.text = "Cartellino giallo! Riprova tra %d secondi." % ceili((wait_until - now) / 1000.0)
		Snd.play("fail")
		return
	var r := Codes.check(typed)
	typed = ""
	live.s.text = "- - -"
	if r == "":
		fails += 1
		Snd.play("whistle")
		live.m.text = Jokes.pick(["Codice sbajato! Er VAR nun conferma.", "Fuorigioco! 'Sto codice nun esiste.", "Ma che t'ha dato, er bagarino?"])
		if fails % 5 == 0:
			wait_until = now + 30000 * (fails / 5)
			live.m.text = "Troppi tentativi! Aspetta un po' in panchina."
	elif Save.d.dlc:
		live.m.text = "Questo l'hai gia' usato, volpone!"
	else:
		Save.d.dlc = true
		Save.save_all()
		Snd.play("win")
		live.m.text = "GOOOL! Skin segreta ER PISCHELLO sbloccata!\n\nE nello SPOGLIATOIO ora puoi CREARE le tue skin."
		UI.button(root, "VAI!", Rect2(vs().x / 2 - 204, vs().y - 72, 140, 48), func(): cat = "skin"; Save.d.skin = Looks.ALL.skin.size(); Save.save_all(); show_page("looks"), 20, "btn_y")

# ------------------------------------------------------------ CLASSIFICA
func _scores() -> void:
	head("CLASSIFICA")
	bdrop.set_theme("menu")
	var v := vs()
	var x := v.x / 2 - 300
	var H := v.y - 72
	UI.panel(root, Rect2(x, 58, 290, H))
	UI.label(root, "SOPRAVVIVENZA", Rect2(x, 70, 290, 22), 18, "ffd257", HORIZONTAL_ALIGNMENT_CENTER, true)
	var dy := (H - 60) / 10.0
	for q in 10:
		var y := 96 + q * dy
		var has: bool = q < Save.d.survival.size()
		if q < 3:
			UI.icon(root, 10 + q, Rect2(x + 22, y - 1, 24, 24), Color.WHITE if has else Color(0.4, 0.35, 0.5, 0.7))
		else:
			UI.label(root, str(q + 1), Rect2(x + 22, y, 24, dy), 14, "c8b4e8", HORIZONTAL_ALIGNMENT_CENTER, true)
		UI.label(root, "%d m" % int(Save.d.survival[q].m) if has else "---", Rect2(x + 58, y, 100, dy), 16 if has else 13, "ffe066" if q == 0 else "ffffff", HORIZONTAL_ALIGNMENT_LEFT, has)
		if has:
			UI.label(root, str(Save.d.survival[q].day), Rect2(x + 160, y, 108, dy), 12, "c8b4e8", HORIZONTAL_ALIGNMENT_RIGHT)
	UI.panel(root, Rect2(x + 302, 58, 298, H))
	UI.label(root, "LIVELLI", Rect2(x + 302, 70, 298, 22), 18, "ffd257", HORIZONTAL_ALIGNMENT_CENTER, true)
	dy = (H - 82) / 10.0
	for q in 10:
		var l: Dictionary = Game.data.levels[q]
		var y := 94 + q * dy
		var md := int(Save.d.medals.get(l.id, 1 if Save.d.done.has(l.id) else 0))
		if md > 0:
			UI.icon(root, [12, 11, 10][md - 1], Rect2(x + 320, y, 20, 20))
		UI.label(root, l.name, Rect2(x + 344, y, 160, dy), 12, "ffffff", HORIZONTAL_ALIGNMENT_LEFT, true)
		UI.label(root, "%d%%  (%d)" % [Save.best(l.id), int(Save.d.attempts.get(l.id, 0))], Rect2(x + 484, y, 96, dy), 13, "7dffa0" if Save.best(l.id) >= 100 else "ffe066", HORIZONTAL_ALIGNMENT_RIGHT, true)
	UI.label(root, "Salti: %d    Morti: %d" % [int(Save.d.jumps), int(Save.d.deaths)], Rect2(x + 302, 58 + H - 32, 298, 18), 13)

# ------------------------------------------------------------ IMPOSTAZIONI
func _settings() -> void:
	head("IMPOSTAZIONI")
	bdrop.set_theme("menu")
	var v := vs()
	var x := v.x / 2 - 280
	UI.panel(root, Rect2(x, 56, 560, v.y - 68))
	_step(x, 68, "Musica", Save.d.music, "%d%%" % roundi(Save.d.music * 100), func(k): Save.d.music = clamp(snappedf(Save.d.music + k * 0.1, 0.1), 0.0, 1.0); Snd.volumes())
	_step(x, 110, "Effetti sonori", Save.d.sfx, "%d%%" % roundi(Save.d.sfx * 100), func(k): Save.d.sfx = clamp(snappedf(Save.d.sfx + k * 0.1, 0.1), 0.0, 1.0); Snd.volumes())
	_step(x, 152, "Sincronia audio", (float(Save.d.offset) + 300.0) / 600.0, "%+d ms" % int(Save.d.offset), func(k): Save.d.offset = clampi(int(Save.d.offset) + k * 10, -300, 300))
	UI.label(root, "Se la musica arriva in ritardo (cuffie Bluetooth) alza la sincronia.", Rect2(x + 20, 191, 520, 18), 12, "c8b4e8")
	var q := 0
	for e in [["shake", "TREMOLIO"], ["vibra", "VIBRAZIONE"], ["fast", "GRAFICA\nVELOCE"], ["lowfx", "EFFETTI\nRIDOTTI"]]:
		var on: bool = Save.d[e[0]]
		var b := UI.button(root, "%s: %s" % [e[1], "SI" if on else "NO"], Rect2(x + 18 + q * 132, 212, 128, 48), func():
			Save.d[e[0]] = not Save.d[e[0]]
			Fx.slow = false
			Fx.quality()
			show_page("settings"), 13, "btn_g" if on else "btn_d")
		q += 1
	var b := UI.button(root, "CANCELLA TUTTI I PROGRESSI", Rect2(x + 130, v.y - 80, 300, 48), func(): pass, 15, "btn")
	b.pressed.connect(func():
		if b.has_meta("sure"):
			var keep := [Save.d.music, Save.d.sfx, Save.d.offset]
			var had: bool = Save.d.dlc
			var mine: Array = Save.d.custom
			Save.d = Save.DEF.duplicate(true)
			Save.d.dlc = had; Save.d.custom = mine      # quello pagato non si perde
			Save.d.music = keep[0]; Save.d.sfx = keep[1]; Save.d.offset = keep[2]
			Save.d.ver = 2
			Save.save_all()
			show_page("settings")
			toast("PROGRESSI CANCELLATI")
		else:
			b.set_meta("sure", true)
			b.text = "SICURO SICURO? TOCCA ANCORA")

func _step(x: float, y: float, n: String, f: float, val: String, cb: Callable) -> void:
	UI.label(root, n, Rect2(x + 28, y, 170, 36), 17, "fff3d0", HORIZONTAL_ALIGNMENT_LEFT, true)
	UI.button(root, "-", Rect2(x + 206, y - 2, 52, 42), func(): cb.call(-1); show_page("settings"), 24, "btn_b")
	var c := Control.new()
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(c)
	c.draw.connect(func(): UI.bar(c, Rect2(x + 266, y + 7, 200, 22), f, "fill"))
	UI.label(root, val, Rect2(x + 266, y, 200, 36), 15, "ffffff", HORIZONTAL_ALIGNMENT_CENTER, true)
	UI.button(root, "+", Rect2(x + 474, y - 2, 52, 42), func(): cb.call(1); show_page("settings"), 24, "btn_b")

# ------------------------------------------------------------ CREDITI
func _credits() -> void:
	head("CREDITI")
	bdrop.set_theme("menu")
	var v := vs()
	UI.panel(root, Rect2(v.x / 2 - 290, 56, 580, v.y - 70))
	UI.label(root, "TOTTI DASH 2027", Rect2(v.x / 2 - 270, 70, 540, 28), 24, "ffd23c", HORIZONTAL_ALIGNMENT_CENTER, true)
	UI.label(root, "Un omaggio ironico al numero 10.\n\nCodice, modelli 3D, musiche ed effetti: originali, creati per questo gioco.\nPersonaggi e mondi modellati e illuminati in 3D con Blender. Motore: Godot 4.\nFont: Lilita One e Nunito (SIL Open Font License).\n\nGioco amatoriale NON ufficiale: nessun legame con Francesco Totti, club, federazioni o altri giochi. Le battute sono della curva, non citazioni.\n\n" + Jokes.pick(Jokes.FACTS), Rect2(v.x / 2 - 268, 98, 536, v.y - 128), 14, "fff3d0", HORIZONTAL_ALIGNMENT_CENTER, false, true)
