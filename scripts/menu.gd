class_name Menu
extends Node
## Menu principale e tutte le pagine: livelli, allenamento, spogliatoio, classifica, impostazioni, crediti.
var main: Node
var page := "home"
var arg := 0
var root: Control
var layer := CanvasLayer.new()
var bdrop := Backdrop.new()
var hero := Node2D.new()
var hero_p := Vector2(320, 300)
var hero_s := 1.0
var hero_on := false
var logo: TextureRect
var tt := 0.0
var sel := 0
var practice := false
var cat := "skin"
var look := 0
var pokes := 0
var swipe := Vector2.ZERO
var bubble: Label
const MBPM := 108.0

func _ready() -> void:
	Game.load_data()
	add_child(bdrop)
	hero.draw.connect(_draw_hero)
	add_child(layer)
	layer.add_child(hero)
	sel = clampi(int(Save.d.last), 0, 8)
	if page == "levels":
		practice = arg >= 100
		sel = arg % 100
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
	var b: float = Snd.music.get_playback_position() * MBPM / 60.0 if Snd.music.playing else tt * 1.8
	bdrop.beat = b
	bdrop.scroll += dt * 26
	bdrop.ground_y = vs().y - 70
	bdrop.queue_redraw()
	hero.queue_redraw()
	if logo:
		logo.scale = Vector2.ONE * (logo.get_meta("s") + 0.025 * exp(-4 * fposmod(b, 1.0)))
		logo.rotation = sin(tt * 1.4) * 0.012

func show_page(p: String) -> void:
	page = p
	logo = null
	bubble = null
	if root:
		root.queue_free()
	root = Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(root)
	layer.move_child(root, 0)
	hero_on = p in ["home", "looks"]
	bdrop.set_theme(str(sel) if p == "levels" else "menu")
	call("_" + p)
	if p != "home":
		UI.button(root, "<", Rect2(22 + UI.inset(vs().x), 10, 44, 38), back, 14)

func back() -> void:
	if page == "home":
		Save.save_all()
		if not OS.has_feature("web"):
			get_tree().quit()
	else:
		Save.save_all()
		show_page("home")

func head(s: String) -> void:
	UI.label(root, s, Rect2(80, 14, vs().x - 160, 28), 16, "ffd257", HORIZONTAL_ALIGNMENT_CENTER, true)

func toast(s: String) -> void:
	Snd.play("unlock")
	var l := UI.label(layer, s, Rect2(20, vs().y - 34, vs().x - 40, 30), 10, "7dffa0", HORIZONTAL_ALIGNMENT_CENTER, true, true)
	var t := l.create_tween()
	t.tween_interval(2.6)
	t.tween_property(l, "modulate:a", 0.0, 0.5)
	t.tween_callback(l.queue_free)

# ------------------------------------------------------------ HOME
func _home() -> void:
	var v := vs()
	logo = TextureRect.new()
	logo.texture = Art.t("logo")
	var ls := logo.texture.get_size()
	var s: float = min(0.86, (v.x - 60) / ls.x)
	logo.set_meta("s", s)
	logo.scale = Vector2(s, s)
	logo.pivot_offset = ls / 2
	logo.position = Vector2(v.x / 2, 14 + ls.y * s / 2) - ls / 2
	logo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(logo)
	hero_p = Vector2(v.x / 2 - 6, v.y - 40)
	hero_s = 1.35
	var y := v.y - 236
	var xl := v.x / 2 - 290
	var xr := v.x / 2 + 120
	UI.button(root, "PLAY", Rect2(xl, y, 170, 62), func(): main.play("level", next_level()), 20, true)
	UI.button(root, "LEVELS", Rect2(xl, y + 70, 170, 42), func(): practice = false; show_page("levels"), 12)
	UI.button(root, "PRACTICE", Rect2(xl, y + 118, 170, 42), func(): practice = true; show_page("levels"), 12)
	UI.button(root, "SETTINGS", Rect2(xl, y + 170, 81, 34), func(): show_page("settings"), 8)
	UI.button(root, "CREDITS", Rect2(xl + 89, y + 170, 81, 34), func(): show_page("credits"), 8)
	UI.button(root, "SOPRAVVIVENZA", Rect2(xr, y, 170, 46), func(): main.play("survival", 0), 10)
	UI.button(root, "ALLENAMENTO", Rect2(xr, y + 53, 170, 46), func(): show_page("drills"), 10)
	UI.button(root, "SPOGLIATOIO", Rect2(xr, y + 106, 170, 46), func(): show_page("looks"), 10)
	UI.button(root, "CLASSIFICA", Rect2(xr, y + 159, 170, 46), func(): show_page("scores"), 10)
	bubble = UI.label(root, "", Rect2(v.x / 2 - 110, v.y - 34, 220, 24), 14, "ffe066")
	var hb := Button.new()       # easter egg: tocca er Capitano
	hb.flat = true
	hb.focus_mode = Control.FOCUS_NONE
	for k in ["normal", "hover", "pressed"]:
		hb.add_theme_stylebox_override(k, StyleBoxEmpty.new())
	hb.position = Vector2(v.x / 2 - 60, v.y - 220)
	hb.size = Vector2(120, 180)
	hb.pressed.connect(_poke)
	root.add_child(hb)

func next_level() -> int:
	var l: int = clampi(int(Save.d.last), 0, 8)
	if Save.d.done.has(Game.data.levels[l].id) and l < 8:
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
	var id: String = Looks.ALL.skin[look].id if page == "looks" and cat == "skin" else Looks.cur("skin").id
	var tx := Art.t("big_" + id)
	var ph := fposmod(tt * 1.25, 1.0)
	var f := int(ph * 8) % 8
	var w := 144.0 * hero_s
	hero.draw_texture_rect_region(tx, Rect2(hero_p + Vector2(-w / 2, -w * 0.95), Vector2(w, w)), Rect2(f * 144, 0, 144, 144))
	var k := fposmod(ph - 0.25, 1.0)
	var bp := hero_p + Vector2(46 * hero_s, (-30 - sin(k * PI) * 92) * hero_s)
	hero.draw_set_transform(bp, tt * 5, Vector2(1.1, 1.1) * hero_s)
	hero.draw_texture(Art.t("ball"), Vector2(-16, -16))
	hero.draw_set_transform(Vector2.ZERO)

# ------------------------------------------------------------ LIVELLI
func _levels() -> void:
	var v := vs()
	head("PRATICA" if practice else "SCEGLI LA PARTITA")
	var l: Dictionary = Game.data.levels[sel]
	var x := v.x / 2 - 200
	var y := 58.0
	UI.panel(root, Rect2(x, y, 400, 186))
	UI.label(root, "%d" % (sel + 1), Rect2(x + 14, y + 14, 40, 30), 24, "f7b41c", HORIZONTAL_ALIGNMENT_CENTER, true)
	UI.label(root, l.name, Rect2(x + 50, y + 16, 336, 26), 16 if l.name.length() < 16 else 14, "ffffff", HORIZONTAL_ALIGNMENT_CENTER, true)
	UI.label(root, "%s   %d BPM" % [l.diff, int(l.bpm)], Rect2(x + 14, y + 50, 372, 20), 16, "ff8a5a" if int(l.stars) > 5 else "ffd257")
	for q in 10:
		var s := TextureRect.new()
		var at := AtlasTexture.new()
		at.atlas = Art.t("parts"); at.region = Rect2(24, 0, 12, 12)
		s.texture = at
		s.position = Vector2(x + 200 - 100 + q * 20, y + 74)
		s.size = Vector2(16, 16); s.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		s.modulate = Color.WHITE if q < int(l.stars) else Color(0.2, 0.1, 0.2, 0.7)
		root.add_child(s)
	_bar(x + 30, y + 104, 340, "NORMALE", Save.best(l.id), "f7b41c")
	_bar(x + 30, y + 134, 340, "PRATICA", Save.best(l.id, true), "4fe07a")
	UI.label(root, "Tentativi: %d%s" % [int(Save.d.attempts.get(l.id, 0)), "    COMPLETATO!" if Save.d.done.has(l.id) else ""], Rect2(x + 14, y + 160, 372, 18), 14)
	UI.button(root, "<", Rect2(x - 58, y + 62, 48, 64), func(): _sel(-1), 18)
	UI.button(root, ">", Rect2(x + 410, y + 62, 48, 64), func(): _sel(1), 18)
	UI.button(root, "GIOCA", Rect2(v.x / 2 - 170, y + 200, 200, 56), func(): main.play("practice" if practice else "level", sel), 16, true)
	UI.button(root, "NORMALE" if practice else "PRATICA", Rect2(v.x / 2 + 40, y + 200, 130, 56), func(): practice = not practice; show_page("levels"), 10)

func _sel(d: int) -> void:
	sel = posmod(sel + d, 9)
	show_page("levels")

func _bar(x: float, y: float, w: float, s: String, p: int, col: String) -> void:
	var a := ColorRect.new()
	a.color = Color("14060e"); a.position = Vector2(x, y); a.size = Vector2(w, 18)
	root.add_child(a)
	var b := ColorRect.new()
	b.color = Color(col).darkened(0.25); b.position = Vector2(x + 2, y + 2); b.size = Vector2((w - 4) * p / 100.0, 14)
	root.add_child(b)
	UI.label(root, "%s  %d%%" % [s, p], Rect2(x, y - 1, w, 20), 14, "ffffff")

func _unhandled_input(e: InputEvent) -> void:
	if page != "levels" or not (e is InputEventMouseButton) or e.button_index != MOUSE_BUTTON_LEFT:
		return
	if e.pressed:
		swipe = e.position
	elif absf(e.position.x - swipe.x) > 50:
		_sel(-1 if e.position.x > swipe.x else 1)

# ------------------------------------------------------------ ALLENAMENTO
func _drills() -> void:
	head("ALLENAMENTO")
	var v := vs()
	for q in 10:
		var d: Dictionary = Game.data.drills[q]
		UI.button(root, d.name, Rect2(v.x / 2 - 270 + (q % 2) * 280, 56 + (q / 2) * 48, 260, 43), func(): main.play("drill", q), 11, q == 0)
	UI.label(root, "Musica rallentata e checkpoint automatici a ogni battuta.", Rect2(20, 298, v.x - 40, 22), 16)

# ------------------------------------------------------------ SPOGLIATOIO
func _looks() -> void:
	head("SPOGLIATOIO")
	var v := vs()
	hero_p = Vector2(v.x / 2 - 190, v.y - 56)
	hero_s = 1.4
	var x := v.x / 2 - 60
	var names := {skin = "MAGLIE", trail = "SCIE", part = "EFFETTI", anim = "SALTI"}
	var q := 0
	for k in names:
		UI.button(root, names[k], Rect2(x + q * 90, 58, 84, 36), func(): cat = k; look = int(Save.d[k]); show_page("looks"), 8, cat == k)
		q += 1
	var l: Array = Looks.ALL[cat]
	look = clampi(look, 0, l.size() - 1)
	var e: Dictionary = l[look]
	var ok := Save.ok(e.c)
	UI.panel(root, Rect2(x, 102, 354, 130))
	UI.label(root, e.n, Rect2(x + 10, 114, 334, 26), 14, "ffd257" if ok else "9a94a8", HORIZONTAL_ALIGNMENT_CENTER, true)
	UI.label(root, "%d / %d" % [look + 1, l.size()], Rect2(x + 10, 204, 334, 20), 14)
	UI.label(root, ("In uso" if int(Save.d[cat]) == look else "Sbloccato!") if ok else "BLOCCATO: " + e.u, Rect2(x + 14, 142, 326, 24), 15, "7dffa0" if ok else "ff8a5a")
	var pv := Node2D.new()
	pv.position = Vector2(x + 177, 186)
	pv.draw.connect(func():
		if cat == "part":
			for m in 5:
				pv.draw_texture_rect_region(Art.t("parts"), Rect2(-62 + m * 26, -12, 20, 20), Rect2(e.i * 12, 0, 12, 12))
		elif cat == "trail":
			for m in e.col.size():
				pv.draw_rect(Rect2(-80, -14 + m * 28.0 / e.col.size(), 160, 28.0 / e.col.size()), Color(e.col[m]))
		else:
			var tx := Art.t("totti_" + (e.id if cat == "skin" else Looks.cur("skin").id))
			for m in 3:
				var r := 0.0
				var s := Vector2.ONE
				if cat == "anim":
					match e.id:
						"flip": r = (m + 1) * TAU / 4
						"spoon": r = -0.4 * (m + 1)
						"twist": s.x = [0.7, 0.15, -0.8][m]
				pv.draw_set_transform(Vector2(-60 + m * 60, -4), r, s)
				pv.draw_texture_rect_region(tx, Rect2(-24, -24, 48, 48), Rect2([0, 6, 8][m] * 48, 0, 48, 48)))
	root.add_child(pv)
	UI.button(root, "<", Rect2(x, 240, 70, 48), func(): look = posmod(look - 1, l.size()); show_page("looks"), 16)
	UI.button(root, ">", Rect2(x + 284, 240, 70, 48), func(): look = posmod(look + 1, l.size()); show_page("looks"), 16)
	var b := UI.button(root, "INDOSSA" if ok else "BLOCCATO", Rect2(x + 78, 240, 198, 48), func():
		Save.d[cat] = look
		Save.save_all()
		show_page("looks"), 12, true)
	b.disabled = not ok or int(Save.d[cat]) == look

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
	for q in 9:
		var l: Dictionary = Game.data.levels[q]
		UI.label(root, l.name.capitalize() if l.name != "SPQR" else l.name, Rect2(x + 312, 88 + q * 19.5, 170, 20), 15, "ffffff", HORIZONTAL_ALIGNMENT_LEFT)
		UI.label(root, "%d%%  (%d)" % [Save.best(l.id), int(Save.d.attempts.get(l.id, 0))], Rect2(x + 470, 88 + q * 19.5, 96, 20), 15, "7dffa0" if Save.best(l.id) >= 100 else "ffe066", HORIZONTAL_ALIGNMENT_RIGHT)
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
			Save.d = Save.DEF.duplicate(true)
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
