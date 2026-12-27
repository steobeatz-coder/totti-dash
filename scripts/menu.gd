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
var hero_p := Vector2(320, 300)
var hero_s := 1.0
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
const MBPM := 108.0
const CATS := ["skin", "trail", "part", "anim"]
const CARDS := [["LEVELS", "levels", 0, "10 partite a tempo"], ["PRACTICE", "practice", 1, "coi checkpoint"], ["SOPRAVVIVENZA", "surv", 2, "quanto duri?"], ["ALLENAMENTO", "drills", 3, "impara le mosse"],
	["SPOGLIATOIO", "looks", 4, "maglie e scie"], ["CLASSIFICA", "scores", 5, "i tuoi record"], ["CODICI", "codes", 6, "hai un codice?"], ["SETTINGS", "settings", 7, "audio e altro"], ["CREDITS", "credits", 8, "chi l'ha fatto"]]

func _ready() -> void:
	Game.load_data()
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
		toast("SBLOCCATO: " + ", ".join(u))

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
		logo.scale = Vector2.ONE * (logo.get_meta("s") + 0.025 * exp(-4 * fposmod(beat, 1.0)))
		logo.rotation = sin(tt * 1.4) * 0.012

## Fasci di luce dello stadio e velo scuro dietro le pagine.
func _draw_fx() -> void:
	var v := vs()
	if not Save.d.lowfx:
		for q in 4:
			var x := v.x * (0.12 + 0.25 * q)
			var a := sin(tt * 0.5 + q * 1.7) * 0.35
			var tip := Vector2(x + sin(a) * v.y * 1.1, v.y)
			fxn.draw_colored_polygon(PackedVector2Array([Vector2(x - 4, -10), Vector2(x + 4, -10), tip + Vector2(46, 0), tip - Vector2(46, 0)]), Color(1, 0.92, 0.6, 0.07))
	fxn.draw_rect(Rect2(0, 0, v.x, v.y), Color(0.09, 0.01, 0.08, 0.12 if page == "home" else 0.5))

func show_page(p: String) -> void:
	page = p
	logo = null
	bubble = null
	rol = null
	hero_tex = null
	live = {}
	if root:
		root.queue_free()
	root = Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(root)
	layer.move_child(root, 0)
	hero_on = p in ["home", "maker"]
	bdrop.set_theme(str(int(Game.data.levels[sel].theme)) if p == "levels" else "menu")
	call("_" + p)
	if p != "home":
		UI.button(root, "<", Rect2(22 + UI.inset(vs().x), 10, 44, 38), back, 14)
	root.modulate.a = 0.0
	create_tween().tween_property(root, "modulate:a", 1.0, 0.18)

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

func head(s: String) -> void:
	UI.label(root, s, Rect2(80, 14, vs().x - 160, 28), 16, "ffd257", HORIZONTAL_ALIGNMENT_CENTER, true)

func toast(s: String) -> void:
	Snd.play("unlock")
	var l := UI.label(layer, s, Rect2(20, 46, vs().x - 40, 30), 10, "7dffa0", HORIZONTAL_ALIGNMENT_CENTER, true, true)
	var t := l.create_tween()
	t.tween_interval(2.6)
	t.tween_property(l, "modulate:a", 0.0, 0.5)
	t.tween_callback(l.queue_free)

# ---- pezzi disegnati nei rullini (origine al centro della scheda)
var _sb := {}
func _card(r: Roller, w: float, h: float, near: float, kind := "panel") -> void:
	if not _sb.has(kind):
		_sb[kind] = UI.sb(kind)
	if near > 0.5:
		var g := 3.0 + 2.0 * exp(-4 * fposmod(beat, 1.0))
		r.draw_rect(Rect2(-w / 2 - g, -h / 2 - g, w + g * 2, h + g * 2), Color(1, 0.85, 0.35, (near - 0.5) * 0.9))
	r.draw_style_box(_sb[kind], Rect2(-w / 2, -h / 2, w, h))
func _shade(r: Roller, w: float, h: float, near: float) -> void:
	r.draw_rect(Rect2(-w / 2 + 2, -h / 2 + 2, w - 4, h - 4), Color(0.08, 0.0, 0.07, 0.42 * (1.0 - near)))
func _txt(r: Roller, s: String, y: float, w: float, size := 8, col := Color.WHITE, title := true) -> void:
	var f := Art.title if title else Art.body
	r.draw_string_outline(f, Vector2(-w / 2, y), s, HORIZONTAL_ALIGNMENT_CENTER, w, size, 5, Color("1a0510"))
	r.draw_string(f, Vector2(-w / 2, y), s, HORIZONTAL_ALIGNMENT_CENTER, w, size, col)
func _lock(r: Roller, p: Vector2, k := 1.0) -> void:
	r.draw_texture_rect_region(Art.t("icons"), Rect2(p - Vector2(24, 24) * k, Vector2(48, 48) * k), Rect2(6 * 48, 0, 48, 48))

# ------------------------------------------------------------ HOME
func _home() -> void:
	var v := vs()
	logo = TextureRect.new()
	logo.texture = Art.t("logo")
	var ls := logo.texture.get_size()
	var s: float = min(0.82, (v.x - 60) / ls.x)
	logo.set_meta("s", s)
	logo.scale = Vector2(s, s)
	logo.pivot_offset = ls / 2
	logo.position = Vector2(v.x / 2, 14 + ls.y * s / 2) - ls / 2
	logo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(logo)
	if Demo.on:
		var dm := UI.label(root, "DEMO", Rect2(v.x / 2 + 150, 84, 100, 24), 16, "7dffa0", HORIZONTAL_ALIGNMENT_CENTER, true)
		dm.rotation = -0.16
	hero_p = Vector2(v.x / 2 - 118, v.y - 104)
	hero_s = 1.05
	var hb := Button.new()       # easter egg: tocca er Capitano
	hb.flat = true
	hb.focus_mode = Control.FOCUS_NONE
	for k in ["normal", "hover", "pressed"]:
		hb.add_theme_stylebox_override(k, StyleBoxEmpty.new())
	hb.position = Vector2(v.x / 2 - 170, v.y - 246)
	hb.size = Vector2(100, 140)
	hb.pressed.connect(_poke)
	root.add_child(hb)
	var pb := UI.button(root, "PLAY", Rect2(v.x / 2 - 24, v.y - 226, 210, 70), func(): main.play("level", next_level()), 28, true)
	var tw := pb.create_tween().set_loops()
	tw.tween_property(pb, "modulate", Color(1.12, 1.12, 1.05), 0.55)
	tw.tween_property(pb, "modulate", Color.WHITE, 0.55)
	var l: Dictionary = Game.data.levels[next_level()]
	var strip := ColorRect.new()
	strip.color = Color(0.1, 0.01, 0.08, 0.75); strip.position = Vector2(v.x / 2 - 18, v.y - 152); strip.size = Vector2(198, 22)
	strip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(strip)
	UI.label(root, "%d. %s   %d%%" % [next_level() + 1, l.name, Save.best(l.id)], Rect2(v.x / 2 - 34, v.y - 150, 230, 20), 15, "ffe9b8")
	bubble = UI.label(root, "", Rect2(v.x / 2 - 34, v.y - 250, 230, 22), 14, "ffe066")
	rol = Roller.make(root, Rect2(0, v.y - 124, v.x, 118), CARDS.size(), 134, home_i, func(r: Roller, i: int, near: float):
		_card(r, 126, 98, near, "panel" if near > 0.5 else "card")
		var up := -5.0 * near * absf(sin(beat * PI))
		r.draw_texture_rect_region(Art.t("icons"), Rect2(-24, -42 + up, 48, 48), Rect2(CARDS[i][2] * 48, 0, 48, 48))
		_txt(r, CARDS[i][0], 24, 126, 8, Color("ffe066") if near > 0.5 else Color("fff3d0"))
		_txt(r, CARDS[i][3], 40, 126, 16, Color("d8b8a0"), false)
		if Demo.on and CARDS[i][1] in ["surv", "codes"]:
			_lock(r, Vector2(44, -34), 0.6)
		_shade(r, 126, 98, near))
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
	var s := ["Ahó, fermo co' le mani!", "Me spettini!", "Sto a palleggia'...", "E daje!", "Ancora?!", "So' ar settimo palleggio...", "Otto...", "Nove...", "DIECI!"]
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
	var one := tx.get_width() < 200
	var ph := fposmod(tt * 1.25, 1.0)
	var f := 0 if one else int(ph * 8) % 8
	var w := 144.0 * hero_s
	hero.draw_texture_rect(Art.t("glow"), Rect2(hero_p + Vector2(-w * 0.7, -w * 1.1), Vector2(w * 1.4, w * 1.4)), false, Color(1, 0.75, 0.3, 0.35))
	hero.draw_texture_rect_region(tx, Rect2(hero_p + Vector2(-w / 2, -w * 0.95), Vector2(w, w)), Rect2(f * 144, 0, 144, 144))
	if one:
		return
	var k := fposmod(ph - 0.25, 1.0)
	hero.draw_set_transform(hero_p + Vector2(46 * hero_s, (-30 - sin(k * PI) * 82) * hero_s), tt * 5, Vector2(1.1, 1.1) * hero_s)
	hero.draw_texture(Art.t("ball"), Vector2(-16, -16))
	hero.draw_set_transform(Vector2.ZERO)

# ------------------------------------------------------------ LIVELLI
func _levels() -> void:
	var v := vs()
	head("PRACTICE" if practice else "LEVELS")
	rol = Roller.make(root, Rect2(0, 50, v.x, 214), Game.data.levels.size(), 304, sel, func(r: Roller, i: int, near: float):
		var l: Dictionary = Game.data.levels[i]
		_card(r, 290, 202, near)
		var th := str(int(l.theme))
		var a := Rect2(-137, -93, 274, 86)
		r.draw_texture_rect_region(Art.bg(th + "_sky"), a, Rect2(60, 60, 548, 172))
		r.draw_texture_rect_region(Art.bg(th + ("_far2" if int(beat) % 2 else "_far")), a, Rect2(40, 78, 548, 172))
		r.draw_texture_rect_region(Art.bg(th + "_mid"), a, Rect2(20, 78, 548, 172))
		r.draw_rect(a, Color(0.05, 0, 0.08, 0.25))
		var hop := absf(sin(beat * PI)) * 12.0 * near
		r.draw_texture_rect_region(Art.t("totti_" + Looks.cur("skin").id), Rect2(-24, -55 - hop, 48, 48), Rect2((6 if hop > 5 else 0) * 48, 0, 48, 48))
		_txt(r, str(i + 1), -64, 250, 24, Color("ffe066"))
		_txt(r, l.name, 18, 280, 14, Color.WHITE)
		_txt(r, "%s  -  %d BPM" % [l.diff, int(l.bpm)], 36, 280, 16, Color("ff8a5a") if int(l.stars) > 5 else Color("ffd257"), false)
		for q in 10:
			r.draw_texture_rect_region(Art.t("parts"), Rect2(-80 + q * 16, 40, 14, 14), Rect2(24, 0, 12, 12), Color.WHITE if q < int(l.stars) else Color(0.2, 0.1, 0.2, 0.7))
		for q in 2:
			var p := Save.best(l.id, q == 1)
			r.draw_rect(Rect2(-125, 60 + q * 17, 250, 13), Color("14060e"))
			r.draw_rect(Rect2(-123, 62 + q * 17, 246 * p / 100.0, 9), Color("c98a10") if q == 0 else Color("2f9a50"))
			_txt(r, "%s %d%%" % [["NORMALE", "PRATICA"][q], p], 72 + q * 17, 250, 15, Color.WHITE, false)
		if Save.d.done.has(l.id):
			r.draw_texture_rect_region(Art.t("icons"), Rect2(96, -96, 40, 40), Rect2(5 * 48, 0, 48, 48))
		if not Demo.level_ok(i):
			r.draw_rect(Rect2(-143, -99, 286, 198), Color(0.06, 0, 0.06, 0.72))
			_lock(r, Vector2(0, -34), 1.4)
			_txt(r, "DAL 30 DICEMBRE", 34, 280, 14, Color("ffe066"))
			_txt(r, "nel gioco completo", 56, 280, 16, Color.WHITE, false)
		_shade(r, 290, 202, near))
	rol.changed.connect(func(i):
		sel = i
		bdrop.set_theme(str(int(Game.data.levels[i].theme))))
	rol.chosen.connect(func(i): sel = i; _start_level(sel))
	UI.button(root, "GIOCA", Rect2(v.x / 2 - 150, 280, 190, 52), func(): _start_level(sel), 16, true)
	UI.button(root, "NORMALE" if practice else "PRATICA", Rect2(v.x / 2 + 50, 280, 110, 52), func(): practice = not practice; show_page("levels"), 9)

# ------------------------------------------------------------ ALLENAMENTO
func _drills() -> void:
	head("ALLENAMENTO")
	var v := vs()
	var ico := ["spike0", "block0", "pad", "gorb", "spoon", "portal_dt", "portal_dj", "rollball", "ropeend", "portal_fast"]
	rol = Roller.make(root, Rect2(0, 60, v.x, 190), Game.data.drills.size(), 200, arg if arg < 10 else 0, func(r: Roller, i: int, near: float):
		_card(r, 188, 160, near)
		var tx := Art.t(ico[i])
		var k: float = min(70.0 / tx.get_height(), 90.0 / tx.get_width())
		var sz := tx.get_size() * k
		r.draw_texture_rect(tx, Rect2(-sz / 2 + Vector2(0, -28 - 6 * near * absf(sin(beat * PI))), sz), false)
		_txt(r, str(i + 1), -52, 160, 8, Color("f7b41c"))
		_txt(r, Game.data.drills[i].name, 42, 184, 11, Color("ffe066"))
		_txt(r, "Tocca per provare", 62, 184, 16, Color("d8b8a0"), false)
		if Demo.on and i >= Demo.DRILLS:
			r.draw_rect(Rect2(-92, -78, 184, 156), Color(0.06, 0, 0.06, 0.6))
			_lock(r, Vector2(0, -26), 1.2)
		_shade(r, 188, 160, near))
	rol.chosen.connect(func(i): _start_drill(i))
	live.t = UI.label(root, Game.data.drills[rol.cur].text, Rect2(20, 262, v.x - 40, 24), 16)
	rol.changed.connect(func(i): live.t.text = Game.data.drills[i].text)
	UI.button(root, "PROVA", Rect2(v.x / 2 - 90, 292, 180, 46), func(): _start_drill(rol.cur), 14, true)

# ------------------------------------------------------------ SPOGLIATOIO
func _looks() -> void:
	var v := vs()
	var names := ["MAGLIE", "SCIE", "EFFETTI", "SALTI"]
	var x := v.x / 2 - 186.0
	for q in 4:
		UI.button(root, names[q], Rect2(x + q * 94, 12, 88, 36), func(): cat = CATS[q]; show_page("looks"), 8, cat == CATS[q])
	var l := Looks.list(cat)
	var now := clampi(int(Save.d[cat]), 0, l.size() - 1)
	rol = Roller.make(root, Rect2(0, 54, v.x, 200), l.size(), 156, now, func(r: Roller, i: int, near: float):
		var e: Dictionary = l[i]
		var ok := Save.ok(e.c)
		_card(r, 146, 186, near)
		var dark := Color.WHITE if ok else Color(0.05, 0.02, 0.08, 0.95)
		match cat:
			"skin":
				var f := int(fposmod(tt * 1.25, 1.0) * 8) % 8 if near > 0.5 else 0
				r.draw_texture_rect_region(Art.t("big_" + e.id), Rect2(-72, -84, 144, 144), Rect2(f * 144, 0, 144, 144), dark)
			"trail":
				for m in e.col.size():
					var h: float = 50.0 / e.col.size()
					for q in 12:
						r.draw_rect(Rect2(-60 + q * 8, -40 + m * h + sin(tt * 4 + q * 0.6) * 10, 8, h), Color(e.col[m]) * dark * Color(1, 1, 1, (q + 2) / 13.0))
				r.draw_texture_rect_region(Art.t("totti_" + Looks.cur("skin").id), Rect2(18, -44 + sin(tt * 4 + 7) * 10, 48, 48), Rect2(8 * 48, 0, 48, 48), dark)
			"part":
				for q in 9:
					var a := q * TAU / 9 + tt * 0.8
					var d := 30.0 + 14.0 * sin(tt * 3 + q)
					r.draw_texture_rect_region(Art.t("parts"), Rect2(Vector2(cos(a), sin(a)) * d + Vector2(-11, -28), Vector2(22, 22)), Rect2(e.i * 12, 0, 12, 12), dark)
			"anim":
				var u := fposmod(tt * 1.1, 1.4) / 1.0
				var j := clampf(u, 0, 1)
				var rot := 0.0
				var sx := 1.0
				match e.id:
					"flip": rot = j * TAU
					"spoon": rot = -sin(j * PI) * 1.1
					"twist": sx = cos(j * TAU)
				var base := Transform2D(0, Vector2(size_k(r, i), size_k(r, i)), 0, Vector2(r.size.x / 2 + (i - r.pos) * r.gap, r.size.y / 2 + absf(i - r.pos) * 3))
				r.draw_set_transform_matrix(base * Transform2D(rot, Vector2(1.7 * (sx if absf(sx) > 0.08 else 0.08), 1.7), 0, Vector2(0, 10 - sin(j * PI) * 46)))
				r.draw_texture_rect_region(Art.t("totti_" + Looks.cur("skin").id), Rect2(-24, -28, 48, 48), Rect2((6 if j < 0.5 else 7) * 48 if j < 1 else 0, 0, 48, 48), dark)
				r.draw_set_transform_matrix(base)
		if not ok:
			_lock(r, Vector2(0, -18), 1.1)
		elif int(Save.d[cat]) == i:
			_txt(r, "IN USO", -78, 140, 8, Color("7dffa0"))
		_txt(r, e.n if e.n.length() < 17 else e.n.left(16), 80, 146, 8, Color("ffe066") if ok else Color("9a94a8"))
		_shade(r, 146, 186, near))
	live.u = UI.label(root, "", Rect2(20, 260, v.x - 40, 22), 15)
	var dlc: bool = Save.d.dlc and cat == "skin"
	live.b = UI.button(root, "INDOSSA", Rect2(v.x / 2 - (190 if dlc else 100), 288, 200, 48), func(): _wear(rol.cur), 14, true)
	if dlc:
		UI.button(root, "CREA SKIN", Rect2(v.x / 2 + 20, 288, 170, 48), func(): slot = 0; _load_slot(); show_page("maker"), 12)
	rol.changed.connect(_look_info)
	rol.chosen.connect(_wear)
	_look_info(rol.cur)

func size_k(r: Roller, i: int) -> float:
	var d := absf(i - r.pos)
	return 1.0 - r.shrink * minf(d, 1.0) - 0.05 * maxf(0.0, d - 1.0)

func _look_info(i: int) -> void:
	var e: Dictionary = Looks.list(cat)[i]
	var ok := Save.ok(e.c)
	live.u.text = "" if ok else "BLOCCATO - " + e.u
	live.b.text = "IN USO" if int(Save.d[cat]) == i and ok else ("INDOSSA" if ok else "BLOCCATO")
	live.b.disabled = not ok or int(Save.d[cat]) == i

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

func _maker() -> void:
	if not Save.d.dlc:
		show_page.call_deferred("looks")
		return
	head("CREA LA TUA SKIN")
	var v := vs()
	hero_p = Vector2(v.x / 2 - 200, v.y - 74)
	hero_s = 1.45
	hero_tex = Painter.paint(work, true, true)
	var x := v.x / 2 - 90.0
	for q in 3:
		var used: bool = q < Save.d.custom.size()
		var b := UI.button(root, str(q + 1), Rect2(v.x / 2 - 268 + q * 48, v.y - 56, 42, 38), func(): slot = q; _load_slot(); show_page("maker"), 12, slot == q)
		b.disabled = q > Save.d.custom.size()
		if not used and not b.disabled:
			b.text = "+"
	rol = Roller.make(root, Rect2(x, 52, 372, 50), Painter.NAMES.size(), 150, field, func(r: Roller, i: int, near: float):
		_card(r, 142, 38, near, "btn_y" if near > 0.5 else "card")
		_txt(r, Painter.NAMES[i], 5, 142, 9, Color("fff3d0")))
	rol.clip_contents = true
	rol.changed.connect(func(i): field = i; _swatches())
	live.box = Control.new()
	root.add_child(live.box)
	_swatches()
	UI.button(root, "A CASO", Rect2(x, v.y - 60, 120, 44), func():
		for p in Painter.PARTS:
			work[p] = randi() % Painter.COLS.size()
		work.acc = randi() % Painter.ACC.size()
		hero_tex = Painter.paint(work, true, true)
		_swatches(), 11)
	UI.button(root, "SALVA E INDOSSA", Rect2(x + 130, v.y - 60, 242, 44), _save_skin, 12, true)

func _swatches() -> void:
	for c in live.box.get_children():
		c.queue_free()
	var x := vs().x / 2 - 90.0
	if field == 6:
		for q in Painter.ACC.size():
			UI.button(live.box, Painter.ACC[q], Rect2(x + (q % 2) * 190, 114 + (q / 2) * 58, 182, 50), func(): work.acc = q; hero_tex = Painter.paint(work, true, true); _swatches(), 10, int(work.acc) == q)
		return
	var key: String = Painter.PARTS[field]
	for q in Painter.COLS.size():
		var b := Button.new()
		b.focus_mode = Control.FOCUS_NONE
		b.position = Vector2(x + (q % 8) * 47, 112 + (q / 8) * 59)
		b.size = Vector2(42, 52)
		var s := StyleBoxFlat.new()
		s.bg_color = Color(Painter.COLS[q])
		s.set_border_width_all(4 if int(work[key]) == q else 2)
		s.border_color = Color("ffffff") if int(work[key]) == q else Color("1a0510")
		for k in ["normal", "hover", "pressed"]:
			b.add_theme_stylebox_override(k, s)
		b.pressed.connect(func():
			work[key] = q
			Snd.play("click")
			hero_tex = Painter.paint(work, true, true)
			_swatches())
		live.box.add_child(b)

func _save_skin() -> void:
	if slot < Save.d.custom.size():
		Save.d.custom[slot] = work.duplicate()
	else:
		slot = Save.d.custom.size()
		Save.d.custom.append(work.duplicate())
	for n in ["totti_custom%d" % slot, "big_custom%d" % slot]:
		Art.c.erase(n)
	Save.d.skin = Looks.ALL.skin.size() + 1 + slot
	Save.save_all()
	cat = "skin"
	show_page("looks")
	toast("SKIN SALVATA! STAI UNA FAVOLA.")

# ------------------------------------------------------------ CODICI
func _codes() -> void:
	head("CODICI")
	typed = ""
	var v := vs()
	var x := v.x / 2 - 250.0
	UI.panel(root, Rect2(x, 58, 250, 266))
	UI.label(root, "Hai un codice? Scrivilo qui!", Rect2(x + 10, 72, 230, 24), 16, "ffd257")
	live.s = UI.label(root, "", Rect2(x + 16, 112, 218, 46), 24, "ffffff", HORIZONTAL_ALIGNMENT_CENTER, true)
	live.m = UI.label(root, "", Rect2(x + 14, 176, 222, 120), 16, "fff3d0", HORIZONTAL_ALIGNMENT_CENTER, false, true)
	var ks := ["1", "2", "3", "4", "5", "6", "7", "8", "9", "<", "0", "OK"]
	for q in 12:
		UI.button(root, ks[q], Rect2(x + 266 + (q % 3) * 80, 58 + (q / 3) * 67, 74, 62), func(): _digit(ks[q]), 16, ks[q] == "OK")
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
		UI.button(root, "VAI!", Rect2(vs().x / 2 - 190, 280, 130, 36), func(): cat = "skin"; Save.d.skin = Looks.ALL.skin.size(); Save.save_all(); show_page("looks"), 11, true)

func _bar(x: float, y: float, w: float, s: String, p: int, col: String) -> void:
	var a := ColorRect.new()
	a.color = Color("14060e"); a.position = Vector2(x, y); a.size = Vector2(w, 18)
	root.add_child(a)
	var b := ColorRect.new()
	b.color = Color(col).darkened(0.25); b.position = Vector2(x + 2, y + 2); b.size = Vector2((w - 4) * p / 100.0, 14)
	root.add_child(b)
	UI.label(root, "%s  %d%%" % [s, p], Rect2(x, y - 1, w, 20), 14, "ffffff")

# ------------------------------------------------------------ CLASSIFICA
func _scores() -> void:
	head("CLASSIFICA")
	var v := vs()
	var x := v.x / 2 - 290
	UI.panel(root, Rect2(x, 56, 284, 250))
	UI.label(root, "SOPRAVVIVENZA", Rect2(x, 66, 284, 18), 10, "ffd257", HORIZONTAL_ALIGNMENT_CENTER, true)
	for q in 10:
		var s := "%2d.  ---" % (q + 1)
		if q < Save.d.survival.size():
			s = "%2d.  %d m    %s" % [q + 1, int(Save.d.survival[q].m), Save.d.survival[q].day]
		UI.label(root, s, Rect2(x + 24, 88 + q * 20.5, 250, 20), 15, "ffffff" if q else "ffe066", HORIZONTAL_ALIGNMENT_LEFT)
	UI.panel(root, Rect2(x + 296, 56, 284, 250))
	UI.label(root, "LIVELLI", Rect2(x + 296, 66, 284, 18), 10, "ffd257", HORIZONTAL_ALIGNMENT_CENTER, true)
	for q in 10:
		var l: Dictionary = Game.data.levels[q]
		UI.label(root, l.name.capitalize() if l.name != "SPQR" else l.name, Rect2(x + 312, 84 + q * 18.8, 170, 20), 15, "ffffff", HORIZONTAL_ALIGNMENT_LEFT)
		UI.label(root, "%d%%  (%d)" % [Save.best(l.id), int(Save.d.attempts.get(l.id, 0))], Rect2(x + 470, 84 + q * 18.8, 96, 20), 15, "7dffa0" if Save.best(l.id) >= 100 else "ffe066", HORIZONTAL_ALIGNMENT_RIGHT)
	UI.label(root, "Salti: %d    Morti: %d" % [int(Save.d.jumps), int(Save.d.deaths)], Rect2(x + 296, 276, 284, 20), 15)

# ------------------------------------------------------------ IMPOSTAZIONI
func _settings() -> void:
	head("SETTINGS")
	var v := vs()
	var x := v.x / 2 - 270
	UI.panel(root, Rect2(x, 54, 540, 256))
	_step(x, 64, "Musica", "%d%%" % roundi(Save.d.music * 100), func(k): Save.d.music = clamp(snappedf(Save.d.music + k * 0.1, 0.1), 0.0, 1.0); Snd.volumes())
	_step(x, 106, "Effetti sonori", "%d%%" % roundi(Save.d.sfx * 100), func(k): Save.d.sfx = clamp(snappedf(Save.d.sfx + k * 0.1, 0.1), 0.0, 1.0); Snd.volumes())
	_step(x, 148, "Sincronia audio", "%+d ms" % int(Save.d.offset), func(k): Save.d.offset = clampi(int(Save.d.offset) + k * 10, -300, 300))
	UI.label(root, "Se la musica arriva in ritardo (cuffie Bluetooth) alza la sincronia.", Rect2(x + 20, 184, 500, 18), 13, "d8b8a0")
	var q := 0
	for e in [["shake", "TREMOLIO"], ["vibra", "VIBRAZIONE"], ["lowfx", "EFFETTI RIDOTTI"]]:
		var on: bool = Save.d[e[0]]
		UI.button(root, "%s\n%s" % [e[1], "SI" if on else "NO"], Rect2(x + 16 + q * 171, 204, 164, 42), func(): Save.d[e[0]] = not Save.d[e[0]]; show_page("settings"), 8, on)
		q += 1
	var b := UI.button(root, "CANCELLA TUTTI I PROGRESSI", Rect2(x + 120, 264, 300, 36), func(): pass, 8)
	b.pressed.connect(func():
		if b.has_meta("sure"):
			var keep := [Save.d.music, Save.d.sfx, Save.d.offset]
			var had: bool = Save.d.dlc
			var mine: Array = Save.d.custom
			Save.d = Save.DEF.duplicate(true)
			Save.d.dlc = had; Save.d.custom = mine      # quello pagato non si perde
			Save.d.music = keep[0]; Save.d.sfx = keep[1]; Save.d.offset = keep[2]
			Save.save_all()
			show_page("settings")
			toast("PROGRESSI CANCELLATI")
		else:
			b.set_meta("sure", true)
			b.text = "SICURO SICURO? TOCCA ANCORA")

func _step(x: float, y: float, n: String, val: String, cb: Callable) -> void:
	UI.label(root, n, Rect2(x + 24, y, 200, 36), 18, "fff3d0", HORIZONTAL_ALIGNMENT_LEFT)
	UI.button(root, "-", Rect2(x + 240, y, 56, 36), func(): cb.call(-1); show_page("settings"), 14)
	UI.label(root, val, Rect2(x + 300, y, 140, 36), 12, "ffffff", HORIZONTAL_ALIGNMENT_CENTER, true)
	UI.button(root, "+", Rect2(x + 444, y, 56, 36), func(): cb.call(1); show_page("settings"), 14)

# ------------------------------------------------------------ CREDITI
func _credits() -> void:
	head("CREDITS")
	var v := vs()
	UI.panel(root, Rect2(v.x / 2 - 280, 54, 560, 258))
	UI.label(root, "TOTTI DASH 2027\nUn omaggio ironico al numero 10.\n\nCodice, pixel art, musiche ed effetti: originali, creati per questo gioco.\nFont: Press Start 2P e VT323 (SIL Open Font License). Motore: Godot 4.\n\nGioco amatoriale NON ufficiale: nessun legame con Francesco Totti, club, federazioni o altri giochi. Le battute sono della curva, non citazioni.\n\n" + Jokes.pick(Jokes.FACTS), Rect2(v.x / 2 - 260, 62, 520, 242), 16, "fff3d0", HORIZONTAL_ALIGNMENT_CENTER, false, true)
