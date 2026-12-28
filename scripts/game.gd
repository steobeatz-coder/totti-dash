class_name Game
extends Node
## Partita: orologio musicale, disegno, effetti, HUD, modalita' (level, practice, drill, survival).

const TS := 32.0
static var data: Dictionary = {}
var main: Node
var mode := "level"
var idx := 0
var info: Dictionary
var sim: Sim
var lv: LevelData
var bpm := 128.0
var pitch := 1.0
var theme := 0
var t := 0.0                 # orologio musicale (secondi)
var au_last := -1.0          # ultima posizione audio letta
var au_still := 0.0          # da quanto e' ferma (audio bloccato dal browser)
var started := false
var state := "play"          # play dead win pause
var dead_t := 0.0
var attempt := 0
var cps: Array = []
var pending_cp = null
var cp_mark := 0
var hold := false
var touches := {}
static var bot := false      # usati dai test automatici
static var sync := true
var bdrop := Backdrop.new()
var world := Node2D.new()
var glow := Node2D.new()
var hud := CanvasLayer.new()
var hudc := Control.new()
var overlay: Control
var parts: Array = []        # particelle: pos vel life max idx col size
var hist: Array[Vector2] = []
var shake := 0.0
var flash := 0.0
var flash_c := Color.WHITE
var spin := 0.0
var land_t := 9.0
var dp := Vector2.ZERO       # corpo comico
var dv := Vector2.ZERO
var fxl := Fx.new(5)
var rings: Array = []         # anelli di luce: [punto, eta', durata, raggio, colore]
var cam_z := 0.0             # colpo di zoom
var ab := 0.0                # sbandata dei colori
var grey := 0.0
var zoomb := 0.0
var stop_t := 0.0            # fermo immagine nell'impatto
var run_t := 0.0
var jumps0 := 0
var gol_t := -1.0
var bar_f := 0.0
var bar_v := 0.0
var best0 := 0
var hudd := Control.new()
var pct_l: Label
var joke_l: Label
var info_l: Label
var boss_l: Label
var cp_btns: Array = []
var new_best := false
var boss_hit := 9.0
var boss_dead := 0.0
var shots: Array = []        # palloni d'oro verso il boss
var snack_got := false
var skin := {}
var cube_a := 0.0
var cube_b := 0.0
var trail := {}
var part := {}
var anim := {}
var bars_added := 0
var chunk_last := ""
var music := "l1"
var loop := false
var tut_ok := 0
var fails := 0               # morti di fila: ogni 3 un pallone, a 10 quello di fuoco
var balls := 0
var supers := 0
var pw_btns: Array = []
var kicks: Array = []        # palloni in volo
var charge := 0.0
var charge_done := false
const CHARGE_T := 2.6
var rat := false             # boss: er topo laziale
var intro_t := 0.0
var intro_n := 0
var skip_b: Button
const INTRO_T := 7.6

static func load_data() -> Dictionary:
	if data.is_empty():
		data = JSON.parse_string(FileAccess.get_file_as_string("res://data/levels.json"))
	return data

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	load_data()
	skin = Looks.cur("skin"); trail = Looks.cur("trail"); part = Looks.cur("part"); anim = Looks.cur("anim")
	match mode:
		"drill":
			info = data.drills[idx]
			bpm = 140.0; pitch = 0.8; music = "survival"; loop = true
			theme = [0, 4, 2, 5, 1, 3, 6, 8, 8, 7][idx]
		"survival":
			info = {name = "SOPRAVVIVENZA", id = "surv"}
			bpm = 140.0; music = "survival"; loop = true
			theme = randi() % 9
		_:
			info = data.levels[idx]
			bpm = info.bpm; music = info.music; theme = int(info.theme)
			Save.d.last = idx
	rat = info.get("boss", "") == "rat"
	bdrop.theme = str(theme)
	bdrop.game = true
	Art.trim(str(theme), [skin.id, "bigrat0", "bigrat1", "bigrat2"] if rat else [skin.id, "boss0", "boss1", "boss2"])
	_warm()
	add_child(bdrop)
	world.draw.connect(_draw_world)
	add_child(world)
	var m := CanvasItemMaterial.new()
	m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	glow.material = m
	glow.draw.connect(_draw_glow)
	add_child(glow)
	add_child(fxl)
	fxl.eased.connect(func():
		_layout()
		info_l.text = "GRAFICA VELOCE ATTIVATA"
		info_l.modulate.a = 1.0)
	hud.layer = 10
	add_child(hud)
	hudc.set_anchors_preset(Control.PRESET_FULL_RECT)
	hudc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(hudc)
	_make_hud()
	get_viewport().size_changed.connect(_layout)
	if mode in ["level", "practice"]:
		for q in 2:
			var b := UI.button(hudc, "x1", Rect2(0, 0, 84, 48), func(): pass, 17, "btn" if q == 1 else "btn_b")
			b.icon = Art.t("fireball" if q == 1 else "ball")
			b.expand_icon = true
			b.add_theme_constant_override("icon_max_width", 34)
			b.add_theme_constant_override("h_separation", 1)
			b.button_down.connect(use_super if q == 1 else use_ball)
			pw_btns.append(b)
		_pw_show()
	_layout()
	restart(true)
	if info.has("cine") and mode in ["level", "practice"] and not bot:
		_start_intro()

## Carica subito tutto quello che serve: niente scatti durante la partita.
func _warm() -> void:
	for n in ["sky", "clouds", "near", "far", "mid", "far0", "far2", "mid0", "mid1", "mid2"]:
		Art.bg("%d_%s" % [theme, n])
	for n in ["ground%d" % theme, "block%d" % theme, "spike%d" % theme, "saw%d" % theme, "totti_" + skin.id, "glow", "ring", "shadow", "parts", "orb", "gorb", "pad", "goal", "grad"]:
		Art.t(n)
	if rat:
		for n in ["bigrat0", "bigrat1", "bigrat2", "fist", "ratarm"]: Art.t(n)

func vs() -> Vector2:
	return get_viewport().get_visible_rect().size

func gy() -> float:
	return vs().y - 70.0

# ------------------------------------------------------------ HUD
var pause_b: Button
func _make_hud() -> void:
	hudd.set_anchors_preset(Control.PRESET_FULL_RECT)
	hudd.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hudd.draw.connect(_draw_hud)
	hudc.add_child(hudd)
	pct_l = UI.label(hudc, "0%", Rect2(0, 0, 90, 18), 14, "ffffff", HORIZONTAL_ALIGNMENT_LEFT, true)
	joke_l = UI.label(hudc, "", Rect2(0, 0, 600, 70), 21, "ffe066", HORIZONTAL_ALIGNMENT_CENTER, true, true)
	info_l = UI.label(hudc, "", Rect2(0, 0, 600, 24), 15, "ffffff")
	boss_l = UI.label(hudc, "", Rect2(0, 0, 300, 18), 13, "ffd6c8", HORIZONTAL_ALIGNMENT_CENTER, true)
	pause_b = UI.button(hudc, "II", Rect2(0, 0, 42, 38), pause, 17, "btn_d")
	if mode == "practice":
		cp_btns = [UI.button(hudc, "SALVA", Rect2(0, 0, 78, 42), add_cp, 13, "btn_g"), UI.button(hudc, "TOGLI", Rect2(0, 0, 78, 42), del_cp, 13, "btn_d")]

func _layout() -> void:
	var v := vs()
	pct_l.position = Vector2(v.x * 0.71 + 12, 6)
	joke_l.size.x = v.x - 60; joke_l.position = Vector2(30, 66)
	info_l.size.x = v.x - 120; info_l.position = Vector2(60, 28)
	boss_l.position = Vector2((v.x - 300) / 2, v.y - 45 if rat else 31.0)
	pause_b.position = Vector2(v.x - 62 - UI.inset(v.x), 6)
	for q in cp_btns.size():
		cp_btns[q].position = Vector2(v.x / 2 - 82 + q * 86, v.y - 48)
	for q in pw_btns.size():
		pw_btns[q].position = Vector2(20 + UI.inset(v.x) + q * 90, v.y - 54)
	bdrop.ground_y = gy()

func set_bar(f: float) -> void:
	bar_f = clampf(f, 0.0, 1.0)

## Barra col pallone che rotola, bandierina del record, vita dei boss, scritta del gol.
func _draw_hud() -> void:
	var o := hudd
	var v := vs()
	var w := v.x * 0.42
	var x := (v.x - w) / 2
	var hot := bar_f > 0.9 and mode != "survival"
	UI.bar(o, Rect2(x, 8, w, 14), bar_v, "fill" if not hot else "fill_r")
	if best0 > 0 and best0 < 100 and mode != "survival" and state != "win":
		var bx := x + 7 + (w - 14) * best0 / 100.0
		o.draw_line(Vector2(bx, 5), Vector2(bx, 22), Color("1a0514"), 3.5)
		o.draw_line(Vector2(bx, 5), Vector2(bx, 22), Color.WHITE, 1.6)
		o.draw_colored_polygon(PackedVector2Array([Vector2(bx, 4), Vector2(bx + 9, 7.5), Vector2(bx, 11)]), Color("4fe07a"))
	var hx := x + 7 + (w - 14) * bar_v
	o.draw_set_transform(Vector2(hx, 15), sim.px * 0.9 if state == "play" else 0.0, Vector2.ONE)
	o.draw_texture_rect(Art.t("ball" if not hot else "fireball"), Rect2(-13, -13, 26, 26), false)
	o.draw_set_transform(Vector2.ZERO)
	if boss_on() and state == "play" or (rat and boss_on() and state != "win"):
		var f := float(lv.hp - sim.kicks) / lv.hp
		var bw := 260.0
		var r := Rect2(v.x / 2 - bw / 2, v.y - 27 if rat else 47.0, bw, 16)
		var sh := Vector2(randf_range(-2, 2), randf_range(-2, 2)) if boss_hit < 0.25 else Vector2.ZERO
		UI.bar(o, Rect2(r.position + sh, r.size), f, "fill_b" if rat and f > 0.34 else "fill_r")
		for q in range(1, lv.hp):
			o.draw_line(r.position + sh + Vector2(bw * q / lv.hp, 3), r.position + sh + Vector2(bw * q / lv.hp, 13), Color(0.05, 0, 0.05, 0.4), 1.2)
	if gol_t >= 0:                       # GOOOOL! una lettera alla volta
		var tx := "GOOOOL!"
		var fz := 74
		var tw := Art.title.get_string_size(tx, HORIZONTAL_ALIGNMENT_LEFT, -1, fz).x
		var px := v.x / 2 - tw / 2
		o.draw_set_transform(Vector2(v.x / 2, v.y * 0.4), gol_t * 0.25, Vector2.ONE * (1.5 + 0.1 * sin(gol_t * 9)))
		o.draw_texture_rect(Art.t("rays"), Rect2(-240, -240, 480, 480), false, Color(1, 0.86, 0.35, 0.55 * clampf(gol_t * 3, 0, 1)))
		for q in tx.length():
			var u := clampf((gol_t - q * 0.055) / 0.3, 0, 1)
			var cw := Art.title.get_string_size(tx[q], HORIZONTAL_ALIGNMENT_LEFT, -1, fz).x
			if u > 0:
				var k := 1.0 + 1.6 * pow(1.0 - u, 3) - 0.18 * sin(u * PI)
				o.draw_set_transform(Vector2(px + cw / 2, v.y * 0.4 + 26 + sin(gol_t * 7 + q * 0.7) * 5), sin(gol_t * 5 + q) * 0.05, Vector2(k, k))
				var at := Vector2(-cw / 2, 0)
				o.draw_string_outline(Art.title, at + Vector2(0, 7), tx[q], HORIZONTAL_ALIGNMENT_LEFT, -1, fz, 20, Color("3a0412"))
				o.draw_string_outline(Art.title, at, tx[q], HORIZONTAL_ALIGNMENT_LEFT, -1, fz, 20, Color("7a0620"))
				o.draw_string_outline(Art.title, at, tx[q], HORIZONTAL_ALIGNMENT_LEFT, -1, fz, 9, Color.WHITE)
				o.draw_string(Art.title, at, tx[q], HORIZONTAL_ALIGNMENT_LEFT, -1, fz, Color("ffb81c"))
			px += cw
		o.draw_set_transform(Vector2.ZERO)

## Cartello di inizio livello.
func _title_card() -> void:
	var v := vs()
	var n := Control.new()
	n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	n.position = Vector2(-460, 40)
	hudc.add_child(n)
	var th: Color = Color(Art.ACC[theme])
	n.draw.connect(func():
		n.draw_colored_polygon(PackedVector2Array([Vector2(-40, 0), Vector2(372, 0), Vector2(344, 66), Vector2(-40, 66)]), Color(0.07, 0.01, 0.10, 0.82))
		n.draw_colored_polygon(PackedVector2Array([Vector2(372, 0), Vector2(382, 0), Vector2(354, 66), Vector2(344, 66)]), Color("f7b41c"))
		n.draw_colored_polygon(PackedVector2Array([Vector2(388, 0), Vector2(394, 0), Vector2(366, 66), Vector2(360, 66)]), Color("d0182e"))
		Art.txt(n, Vector2(20, 18), "%sLIVELLO %d  -  %d BPM" % ["PRATICA: " if mode == "practice" else "", idx + 1, int(bpm)], 12, th.lerp(Color.WHITE, 0.3))
		Art.txt(n, Vector2(19, 46), info.name, 27, Color("ffd23c"), HORIZONTAL_ALIGNMENT_LEFT, -1, 7)
		for q in 10:
			Art.bit(n, 2, Rect2(20 + q * 13, 50, 12, 12), Color.WHITE if q < int(info.stars) else Color(0.25, 0.12, 0.3, 0.8)))
	var tw := n.create_tween()
	tw.tween_property(n, "position:x", UI.inset(v.x) * 0.5, 0.45).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_interval(1.5)
	tw.tween_property(n, "position:x", -500.0, 0.35).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	tw.tween_callback(n.queue_free)

func on_button(p: Vector2) -> bool:
	for b: Button in [pause_b] + cp_btns + pw_btns:
		if b.visible and b.get_global_rect().grow(4).has_point(p):
			return true
	return false

# ------------------------------------------------------------ ciclo
func progress() -> float:
	return clamp(sim.beat / lv.win_beat, 0.0, 1.0)

func pct() -> int:
	return 100 if sim.won else int(progress() * 100)

func restart(first := false) -> void:
	attempt += 1
	if mode in ["level", "practice"]:
		Save.d.attempts[info.id] = int(Save.d.attempts.get(info.id, 0)) + 1
	if mode == "survival":
		lv = LevelData.new()
		lv.speeds.append(Vector3(0, 0, 4))
		bars_added = 0
		for c in ["....", "1...", "1.1."]:
			lv.add(c)
		lv.sort()
		lv.win_beat = 1e9
		grow()
	elif first or lv == null:
		lv = LevelData.from_bars(info.bars, rat)
	sim = Sim.new(lv)
	for o in lv.objs:
		o.used = false; o.used_at = -99.0; o.gone = false; o.seen_gone = false
	kicks.clear(); charge = 0.0
	get_viewport().canvas_transform = Transform2D.IDENTITY
	var b0 := 0.0
	if not cps.is_empty():
		sim.restore(cps[-1])
		b0 = sim.beat - 2.0
	pending_cp = null
	cp_mark = int((b0 + 2.12) / (16 if mode == "practice" else 4)) if not cps.is_empty() else 0
	state = "play"
	hudc.visible = true
	if skip_b:
		skip_b.queue_free(); skip_b = null
	hist.clear(); parts.clear(); shots.clear(); rings.clear()
	cam_z = 0.05; ab = 0.0; grey = 0.0; zoomb = 0.0; stop_t = 0.0; gol_t = -1.0; run_t = 0.0; bar_v = progress()
	jumps0 = Save.d.jumps
	best0 = Save.best(info.id, mode == "practice") if mode in ["level", "practice"] else 0
	new_best = false; boss_dead = 0.0; boss_hit = 9.0; spin = 0.0; dead_t = 0.0
	joke_l.text = ""
	pause_b.visible = true
	bdrop.dim = 0.0
	hold = false
	t = b0 * 60.0 / bpm
	started = true
	if t < 0:
		t = 0.0
	Snd.song(music, fposmod(t, _len()), pitch, loop)
	if mode == "drill":
		info_l.text = info.text
	elif mode == "survival":
		info_l.text = "RECORD: %d m" % Save.survival_best()
	else:
		info_l.text = "TENTATIVO %d" % attempt
	info_l.modulate.a = 1.0
	if first and mode in ["level", "practice"] and not info.has("cine"):
		_title_card()

func _len() -> float:
	var s := Snd.music.stream
	return s.get_length() if loop and s else 100000.0

func grow() -> void:
	# sopravvivenza: aggiunge battute sempre piu' difficili
	if sim and sim.lo > 200:
		lv.objs = lv.objs.slice(sim.lo); sim.lo = 0
	for q in 4:
		bars_added += 1
		if bars_added in [16, 48]:
			lv.add(">5" if bars_added == 16 else ">6")
		var tier := clampi(bars_added / 9, 0, 3)
		if tier > 0 and randf() < 0.3:
			tier -= 1
		var l: Array = data.survival[tier]
		var c: String = l[randi() % l.size()]
		while c == chunk_last:
			c = l[randi() % l.size()]
		chunk_last = c
		lv.add(c)
		if bars_added % 8 == 0:
			lv.add("....")
	lv.sort()

func beat_now() -> float:
	return (t - Save.d.offset / 1000.0) * bpm / 60.0

func _process(dt: float) -> void:
	dt = min(dt, 0.1)
	if state == "pause":
		return
	if state == "charge":
		_charge(dt)
	if state == "intro":
		_intro(dt)
	if state in ["play", "win"]:
		_clock(dt)
	if state == "play":
		var target := beat_now()
		var guard := 0
		while (sim.i + 1) * Sim.DT <= target and guard < 64:
			guard += 1
			sim.step(sim.autoplay() if bot else hold)
			if not sim.events.is_empty():
				for e in sim.events:
					_event(e)
				sim.events.clear()
			if sim.dead or sim.won:
				break
		if state == "play":
			_tick(dt)
	elif state == "dead":
		if stop_t > 0:               # un attimo fermo: la botta si sente
			stop_t -= dt
			dt = 0.0
		dead_t += dt
		dv.y -= 26 * dt
		dp += dv * dt
		if dp.y < 0.4 and dv.y < 0:
			dp.y = 0.4; dv.y *= -0.45; dv.x *= 0.6
		if dead_t > (1.15 if mode != "survival" else 1.4):
			_after_death()
	_fx(dt)
	bdrop.beat = beat_now()
	bdrop.scroll = _vx() * TS
	_camera(dt)
	bdrop.queue_redraw()
	world.queue_redraw()
	glow.queue_redraw()
	hudd.queue_redraw()
	fxl.watch(dt)

## Telecamera: tremolio, colpi di zoom, scia sfocata nei portali.
func _camera(dt: float) -> void:
	var v := vs()
	cam_z = move_toward(lerpf(cam_z, 0.0, 1.0 - exp(-7.0 * dt)), 0.0, dt * 0.01)
	ab = move_toward(ab, 0.0, dt * 2.6)
	zoomb = move_toward(zoomb, 0.0, dt * 2.2)
	grey = move_toward(grey, 0.75 if state in ["dead", "over"] else 0.0, dt * 3.0)
	bar_v = lerpf(bar_v, bar_f, 1.0 - exp(-10.0 * dt))
	if gol_t >= 0:
		gol_t += dt
	var sh := Vector2(randf_range(-1, 1), randf_range(-1, 1)) * shake * 6.0 if Save.d.shake and shake > 0 else Vector2.ZERO
	var z := 1.0 + maxf(cam_z, 0.0)
	var f := scr(dp if state == "dead" else Vector2(sim.px, sim.y))
	if state == "win":
		f.x = lerpf(f.x, v.x * 0.7, 0.6)
	var o := f * (1.0 - z)
	world.scale = Vector2(z, z); glow.scale = world.scale
	world.position = Vector2(clampf(o.x, v.x * (1 - z), 0), clampf(o.y, v.y * (1 - z), 0)) + sh
	glow.position = world.position
	bdrop.pan = sh * 0.5
	bdrop.scale = Vector2.ONE * (1.0 + maxf(cam_z, 0.0) * 0.5)
	bdrop.position = world.position * 0.5 - sh * 0.5
	if fxl.visible:
		fxl.put("ab", ab); fxl.put("grey", grey); fxl.put("zoomb", zoomb)

func audio_time() -> float:
	var p := Snd.music.get_playback_position()
	if OS.has_feature("web"):      # nel browser la posizione arriva gia' dal motore audio
		return p - AudioServer.get_output_latency() * pitch
	return p + (AudioServer.get_time_since_last_mix() - AudioServer.get_output_latency()) * pitch

func _clock(dt: float) -> void:
	t += dt * pitch
	var ap := Snd.music.get_playback_position()
	au_still = 0.0 if ap != au_last else au_still + dt
	au_last = ap
	if sync and Snd.music.playing and au_still < 0.4:     # se l'audio e' bloccato il gioco va avanti da solo
		var a := audio_time()
		var l := _len()
		var diff := a - t
		if loop:
			diff = fposmod(a - fposmod(t, l) + l * 0.5, l) - l * 0.5
		if absf(diff) > 0.1:
			t += diff
		else:
			t += diff * min(1.0, dt * 4.0)

func _tick(dt: float) -> void:
	hist.append(Vector2(sim.px, sim.y))
	if hist.size() > 24:
		hist.pop_front()
	land_t += dt
	run_t += dt
	if sim.grounded and int(sim.beat * 2.0) != int((sim.beat - dt * bpm / 60.0) * 2.0) and not Save.d.lowfx:      # polvere dei passi
		_puff(Vector2(sim.px - 0.3, sim.y - 0.42 * sim.grav), 1, 0.7)
	if rat:
		for q in range(sim.lo, mini(sim.lo + 40, lv.objs.size())):
			var o := lv.objs[q]
			if o.t == Sim.BALL and o.k == "slam" and not o.gone and not o.used and sim.beat >= o.bm - 1.0:
				o.used = true
				shake = maxf(shake, 0.45)
				Snd.play("kick", 0.6)
				if o.y < 0.8:
					_emit(Vector2(o.x, 0.2), 6, 0, Color("8ae04a"), 4.0)
	if not sim.grounded and not sim.fly:
		spin += dt * bpm / 60.0
	if info_l.text != "" and sim.beat > 6 and mode != "drill":
		info_l.modulate.a = move_toward(info_l.modulate.a, 0.0, dt * 2)
	if mode == "survival":
		pct_l.text = "%d m" % int(sim.px)
		set_bar(sim.px / max(100.0, float(Save.survival_best())))
		if sim.beat > lv.cb - 24.0:
			grow()
	else:
		pct_l.text = "%d%%" % pct()
		set_bar(progress())
	if mode in ["practice", "drill"]:
		var step := 16 if mode == "practice" else 4
		var b := int((sim.beat + 0.12) / step)      # numero di traguardi superati
		if b > cp_mark and pending_cp == null and (sim.grounded or sim.fly):
			cp_mark = b
			pending_cp = sim.snapshot()
		if pending_cp != null and sim.i > pending_cp.i + 64:
			cps.append(pending_cp); pending_cp = null
	if sim.fly and int(sim.beat * 16) % 2 == 0 and hold:
		_emit(Vector2(sim.px - 0.7, sim.y - 0.4), 1, 0, Color("ffd257"), 2.0)
	if lv.hp > 0 and sim.beat >= lv.boss_from and (sim.beat < lv.boss_to):
		boss_l.text = "ER TOPO LAZIALE" if rat else "PALLONE SUPREMO"
	else:
		boss_l.text = ""

# ------------------------------------------------------------ palloni
func _pw_show() -> void:
	if pw_btns.is_empty():
		return
	pw_btns[0].visible = balls > 0
	pw_btns[0].text = "x%d" % balls
	pw_btns[1].visible = supers > 0
	pw_btns[1].text = "x%d" % supers

func _count_death() -> String:
	if pw_btns.is_empty():
		return ""
	fails += 1
	if fails >= 10:
		fails = 0
		supers += 1
		_pw_show()
		Snd.play("unlock")
		return "SBLOCCATO: PALLONE DE FOCO! (-15 OSTACOLI)"
	if fails % 3 == 0:
		balls += 1
		_pw_show()
		Snd.play("unlock", 1.3)
		return "SBLOCCATO: PALLONE! (-3 OSTACOLI)"
	return ""

func use_ball() -> void:
	if state != "play" or balls <= 0 or sim.beat < 0.5:
		return
	balls -= 1
	_pw_show()
	_shoot(3, false)
	Snd.play("kick", 1.1)
	shake = 0.4

func use_super() -> void:
	if state != "play" or supers <= 0 or sim.beat < 0.5:
		return
	supers -= 1
	_pw_show()
	state = "charge"; charge = 0.0; charge_done = false
	hold = false
	Snd.music.stream_paused = true
	Snd.play("whistle", 0.8)

func _shoot(n: int, fire: bool) -> void:
	var pts := [Vector2(sim.px + 0.6, sim.y)]
	var gr := sim.smash(n)
	for g in gr:
		var o: Sim.Obj = g[0]
		var y := o.y + (0.4 if not o.inv else -0.4)
		if o.t == Sim.BLOCK:
			y = clampf(sim.y, o.y + 0.4, o.y + maxf(0.4, o.h - 0.4))
		elif o.t == Sim.SAW:
			y = Sim.obj_pos(o, sim.beat).y
		pts.append(Vector2(maxf(o.x + o.w * 0.5, pts[-1].x + 0.2), y))
	pts.append(pts[-1] + Vector2(24, 7))
	kicks.append({pts = pts, gr = gr, i = 0, p = pts[0], fire = fire})

func _charge(dt: float) -> void:
	charge += dt
	var k: float = clampf(charge / 0.35, 0, 1)
	if charge > 1.72:          # subito dopo il calcio si allarga per vedere il pallone
		k = clampf(1.0 - (charge - 1.72) / 0.22, 0, 1)
	k = k * k * (3 - 2 * k)
	var z := 1.0 + 1.5 * k
	var c := scr(Vector2(sim.px, sim.y))
	var mid := vs() / 2 + Vector2(-20, 24)
	var o := (c.lerp(mid, k)) - c * z
	o.x = clampf(o.x, vs().x * (1 - z), 0); o.y = clampf(o.y, vs().y * (1 - z), 0)
	get_viewport().canvas_transform = Transform2D(0, Vector2(z, z), 0, o)
	var foot := Vector2(sim.px + 0.75, sim.y - 0.25 * sim.grav)
	if charge < 1.65:
		shake = 0.12 + charge * 0.3
		if randf() < 0.4 + charge * 0.4:
			var a := randf() * TAU
			parts.append([foot + Vector2(cos(a), sin(a)) * 1.6, -Vector2(cos(a), sin(a)) * 4.0 + Vector2(0, 1.5), 0.35, 0.35, 6, [Color("ff5a2a"), Color("ffc93c")][randi() % 2], 0.6])
		if int(charge * 6) != int((charge - dt) * 6):
			Snd.play("pad", 0.5 + charge * 0.6)
	elif not charge_done:
		charge_done = true
		flash = 0.9; flash_c = Color("ffb03c")
		shake = 1.6
		Snd.play("boom"); Snd.play("kick", 0.8)
		if Save.d.vibra:
			Input.vibrate_handheld(120)
		_shoot(15, true)
		_emit(foot, 30, 6, Color("ff7a2a"), 9.0)
	if charge >= CHARGE_T:
		get_viewport().canvas_transform = Transform2D.IDENTITY
		state = "play"
		Snd.music.stream_paused = false
		au_still = 0.0

func _fly_kicks(dt: float) -> void:
	for q in range(kicks.size() - 1, -1, -1):
		var b: Dictionary = kicks[q]
		var left := dt * (38.0 if b.fire else 46.0)
		while left > 0 and b.i < b.pts.size() - 1:
			var to: Vector2 = b.pts[b.i + 1]
			var d: float = b.p.distance_to(to)
			if d > left:
				b.p = b.p.move_toward(to, left)
				break
			left -= d
			b.p = to
			if b.i < b.gr.size():
				for o in b.gr[b.i]:
					o.seen_gone = true
				_emit(to, 16 if b.fire else 12, 6, Color("ff7a2a") if b.fire else Color("ffe066"), 8.0)
				_emit(to, 8, 0, Color(Art.ACC[theme]), 7.0)
				shake = maxf(shake, 0.7 if b.fire else 0.45)
				Snd.play("boom" if b.fire else "kick", randf_range(1.1, 1.5))
			b.i += 1
		if b.i >= b.pts.size() - 1:
			kicks.remove_at(q)

func _exit_tree() -> void:
	get_viewport().canvas_transform = Transform2D.IDENTITY

func add_cp() -> void:
	if state == "play" and not sim.dead:
		cps.append(sim.snapshot())
		Snd.play("check")

func del_cp() -> void:
	if not cps.is_empty():
		cps.pop_back()

func _event(e: String) -> void:
	var p := Vector2(sim.px, sim.y)
	match e:
		"jump", "jump2":
			_puff(p + Vector2(-0.1, -0.42 * sim.grav), 3, 1.0)
			if e == "jump2": _ring(p + Vector2(0, -0.3 * sim.grav), Color("9ad8ff"), 26, 0.3)
			spin = 0.0
			Save.d.jumps += 1
			Snd.play("jump", 1.0 if e == "jump" else 1.35)
			_emit(p + Vector2(0, -0.45 * sim.grav), 5, part.i, Color.WHITE, 2.6)
		"land":
			land_t = 0.0
			_puff(p + Vector2(0, -0.42 * sim.grav), 4, 1.3)
		"pad":
			spin = 0.0
			Snd.play("pad"); _emit(p, 10, 6, Color("ffd93c"), 5.0); _ring(p + Vector2(0, -0.4 * sim.grav), Color("ffc93c"), 46, 0.4); cam_z = maxf(cam_z, 0.025)
		"orb", "gorb":
			spin = 0.0
			Save.d.jumps += 1
			Snd.play("orb", 1.0 if e == "orb" else 0.75); _emit(p, 10, 6, Color("ffd93c") if e == "orb" else Color("3cb4ff"), 5.0); _ring(p, Color("ffd93c") if e == "orb" else Color("3cb4ff"), 52, 0.42); cam_z = maxf(cam_z, 0.02)
		"kick":
			spin = 0.0
			Snd.play("kick"); _emit(p, 10, 6, Color("ffd93c"), 6.0); _ring(p, Color("ffd93c"), 60, 0.4); cam_z = maxf(cam_z, 0.04)
			shots.append({p = scr(p), t = 0.0})
		"grab":
			spin = 0.0
			Snd.play("orb", 0.6); _emit(p, 6, 0, Color("d9a441"), 3.0)
		"roll":
			Snd.play("jump", 0.7); _emit(p, 4, part.i, Color.WHITE, 2.6); Save.d.jumps += 1
		"zip":
			Snd.play("orb", 1.7); Save.d.jumps += 1
			_emit(p, 8, 6, Color("b45aff"), 4.0); _ring(p, Color("b45aff"), 40, 0.3)
			_emit(Vector2(sim.px, sim.jump_from), 5, 0, Color("b8f03c"), 3.0)
			hist.clear()
		"die": _die()
		"win": _win()
	if e.begins_with("egg:"):
		found_egg(e.substr(4))
	if e.begins_with("portal:"):
		Snd.play("portal")
		var k := e.substr(7)
		flash_c = Art.por(k)
		flash = 0.14; zoomb = 0.18; cam_z = maxf(cam_z, 0.03)
		_emit(p, 14, 6, flash_c, 7.0); _ring(p, flash_c, 84, 0.4)

## Segreto trovato: la skin si sblocca subito, anche se poi si muore.
func found_egg(id: String) -> void:
	var fresh: bool = not Save.d.eggs.has(id)
	var p := Vector2(sim.px, sim.y)
	for q in 3:
		_emit(p, 12, [1, 6, part.i][q], [Color("ffd93c"), Color.WHITE, Color("ff9f1c")][q], 7.0)
		_ring(p, [Color("ffd93c"), Color.WHITE, Color("ff9f1c")][q], 60 + q * 30, 0.4 + q * 0.15)
	Snd.play("unlock" if fresh else "check")
	if not fresh:
		return
	flash = 0.45; flash_c = Color("ffd93c")
	Save.d.eggs[id] = true
	Save.d.seen.append("skin" + id)
	Save.save_all()
	var nm := id
	for e in Looks.ALL.skin:
		if e.id == id:
			nm = e.n
	toast(id, nm)

func toast(id: String, nm: String) -> void:
	var box := Control.new()
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.position = Vector2(vs().x / 2 - 165, -90)
	hud.add_child(box)
	UI.panel(box, Rect2(0, 0, 330, 70)).mouse_filter = Control.MOUSE_FILTER_IGNORE
	var pic := Control.new()
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(pic)
	pic.draw.connect(func():
		pic.draw_texture_rect(Art.t("rays"), Rect2(-10, -16, 100, 100), false, Color(1, 0.85, 0.35, 0.8))
		Looks.portrait(pic, id, Rect2(6, 0, 68, 68)))
	UI.label(box, "SEGRETO TROVATO! NUOVA SKIN:", Rect2(72, 11, 250, 18), 13, "ffffff", HORIZONTAL_ALIGNMENT_CENTER, true)
	UI.label(box, nm, Rect2(72, 31, 250, 28), 22, "ffe066", HORIZONTAL_ALIGNMENT_CENTER, true)
	var tw := box.create_tween()
	tw.tween_property(box, "position:y", 46.0, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(2.6)
	tw.tween_property(box, "position:y", -100.0, 0.3)
	tw.tween_callback(box.queue_free)

func _die() -> void:
	state = "dead"
	dead_t = 0.0
	hold = false
	Save.d.deaths += 1
	Snd.stop()
	Snd.play("death", randf_range(0.92, 1.1))
	if Save.d.vibra:
		Input.vibrate_handheld(60)
	shake = 1.2; stop_t = 0.07; ab = 1.6; cam_z = 0.10; flash = 0.5; flash_c = Color.WHITE
	dp = Vector2(sim.px, sim.y)
	_ring(dp, Color.WHITE, 120, 0.45); _ring(dp, Color("ff5a3c"), 80, 0.6); _puff(dp, 7, 3.2)
	dv = Vector2(randf_range(-3, 2), 11)
	_emit(dp, 22, part.i, Color.WHITE, 9.0)
	_emit(dp, 12, 6, Color("ffc93c"), 10.0)
	_emit(dp, 10, 6, Color("ff4a3c"), 8.0)
	var pc := pct()
	if mode == "survival":
		var m := int(sim.px)
		var pos := Save.add_survival(m)
		joke_l.text = Jokes.death(sim.killer, 50, 0) + "\n%d METRI%s" % [m, "  -  RECORD!" if pos == 0 else ("  -  %d° POSTO" % (pos + 1) if pos > 0 else "")]
	elif mode == "drill":
		joke_l.text = "TRANQUILLO, E' ALLENAMENTO!"
	else:
		new_best = Save.report(info.id, pc, mode == "practice")
		joke_l.text = Jokes.death("topo" if rat and sim.killer in ["pallone", "buca"] else sim.killer, pc, attempt) + ("\nNUOVO RECORD %d%%" % pc if new_best and pc > 0 else "")
		var got := _count_death()
		if got != "":
			joke_l.text = got + "\n" + joke_l.text.split("\n")[0]
	joke_l.scale = Vector2.ONE
	joke_l.modulate.a = 0.0
	joke_l.pivot_offset = joke_l.size / 2
	joke_l.scale = Vector2(1.35, 1.35)
	var jt := create_tween().set_parallel()
	jt.tween_property(joke_l, "modulate:a", 1.0, 0.12)
	jt.tween_property(joke_l, "scale", Vector2.ONE, 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	if attempt % 5 == 0:
		Save.save_all()

func _after_death() -> void:
	if mode == "survival":
		_end_panel("ELIMINATO!", "%d METRI" % int(sim.px), joke_l.text.split("\n")[0], false)
		joke_l.text = ""
		state = "over"
	else:
		restart()

func _win() -> void:
	state = "win"
	hold = false
	Snd.play("win")
	flash = 0.6; flash_c = Color.WHITE; cam_z = 0.12; zoomb = 0.8
	gol_t = 0.0 if mode != "drill" else -1.0
	for q in 6:
		var wp := Vector2(sim.px + randf_range(-3, 14), randf_range(2, 7))
		_emit(wp, 14, [1, 6, part.i][q % 3], [Color("ffc93c"), Color("ff4a4a"), Color.WHITE][q % 3], 8.0)
		_ring(wp, [Color("ffc93c"), Color("ff4a4a"), Color.WHITE][q % 3], 70, 0.5 + q * 0.12)
	var unlocked := []
	if mode in ["level", "practice"]:
		Save.report(info.id, 100, mode == "practice")
	unlocked = Save.new_unlocks()
	var medal := 0
	if mode == "level":
		medal = 3 if attempt <= 5 else (2 if attempt <= 20 else 1)
		Save.d.medals[info.id] = maxi(medal, int(Save.d.medals.get(info.id, 0)))
	Save.save_all()
	pause_b.visible = false
	set_bar(1.0); pct_l.text = "100%"
	joke_l.text = "BRAVO!" if mode == "drill" else ""
	pct_l.text = "100%"
	await get_tree().create_timer(2.1).timeout
	if state != "win":
		return
	joke_l.text = ""
	gol_t = -1.0
	var ti: String = {"drill": "BRAVO!", "practice": "PRATICA COMPLETATA!"}.get(mode, "LIVELLO COMPLETATO!")
	var sub: String = "Tentativi: %d" % attempt
	var extra: String = Jokes.pick(Jokes.WIN) if mode != "drill" else "Sei pronto pe' la partita vera."
	if not unlocked.is_empty():
		extra = "SBLOCCATO: " + ", ".join(unlocked)
		Snd.play("unlock")
	elif mode == "level":
		extra += "\n" + Jokes.pick(Jokes.FACTS)
	if Demo.on and mode == "level" and Demo.next(idx) < 0:
		ti = "DEMO FINITA!"
		sub = "Il gioco completo esce il 30 dicembre su itch.io"
		extra = "10 livelli, due boss, er ragno, le corde, la sopravvivenza..."
	_end_panel(ti, sub, extra, true, medal)

func _end_panel(title: String, sub: String, extra: String, won: bool, medal := 0) -> void:
	_clear_overlay()
	overlay = Control.new()
	overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	hud.add_child(overlay)
	hudc.visible = false
	var v := vs()
	var w := 500.0
	var h := 262.0
	var x := (v.x - w) / 2
	var y := (v.y - h) / 2 + 6
	var shade := ColorRect.new()
	shade.color = Color(0.06, 0.0, 0.08, 0.0)
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	overlay.add_child(shade)
	create_tween().tween_property(shade, "color:a", 0.55, 0.3)
	var box := Control.new()
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	overlay.add_child(box)
	UI.panel(box, Rect2(x, y, w, h))
	var rib := Control.new()               # nastro del titolo
	rib.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(rib)
	var c1 := Color("e8203c") if won else Color("5a48a0")
	rib.draw.connect(func():
		var m := x + w / 2
		for q in 2:
			var sx: float = [-1.0, 1.0][q]
			rib.draw_colored_polygon(PackedVector2Array([Vector2(m + sx * 176, y - 4), Vector2(m + sx * 226, y - 4), Vector2(m + sx * 208, y + 13), Vector2(m + sx * 226, y + 30), Vector2(m + sx * 176, y + 30)]), c1.darkened(0.45))
		rib.draw_colored_polygon(PackedVector2Array([Vector2(m - 196, y - 14), Vector2(m + 196, y - 14), Vector2(m + 186, y + 24), Vector2(m - 186, y + 24)]), c1)
		rib.draw_colored_polygon(PackedVector2Array([Vector2(m - 196, y - 14), Vector2(m + 196, y - 14), Vector2(m + 194, y - 8), Vector2(m - 194, y - 8)]), c1.lightened(0.35)))
	UI.label(box, title, Rect2(x + 40, y - 13, w - 80, 34), 24, "fff0b0", HORIZONTAL_ALIGNMENT_CENTER, true)
	var tx := x + 24
	var tw := w - 48
	if medal > 0:
		tx = x + 150; tw = w - 172
		var md := Control.new()
		md.mouse_filter = Control.MOUSE_FILTER_IGNORE
		md.position = Vector2(x + 82, y + 104)
		box.add_child(md)
		var t0 := Time.get_ticks_msec()
		md.draw.connect(func():
			var a := (Time.get_ticks_msec() - t0) / 1000.0
			var u := clampf((a - 0.25) / 0.3, 0, 1)
			md.draw_set_transform(Vector2.ZERO, a * 0.5, Vector2.ONE)
			md.draw_texture_rect(Art.t("rays"), Rect2(-92, -92, 184, 184), false, Color(1, 0.86, 0.4, 0.75 * u))
			var k := 1.0 + 1.8 * pow(1.0 - u, 3)
			md.draw_set_transform(Vector2(0, sin(a * 2) * 2), sin(a * 1.6) * 0.06, Vector2(k, k))
			if u > 0:
				Art.icon(md, [12, 11, 10][medal - 1], Rect2(-52, -52, 104, 104))
			md.draw_set_transform(Vector2.ZERO))
		var tk := md.create_tween().set_loops()
		tk.tween_callback(md.queue_redraw).set_delay(0.016)
		UI.label(box, "MEDAJA " + ["DE BRONZO", "D'ARGENTO", "D'ORO"][medal - 1], Rect2(x + 14, y + 158, 136, 20), 13, ["ffb07a", "dfe6f4", "ffd83c"][medal - 1], HORIZONTAL_ALIGNMENT_CENTER, true)
	var st := [["TENTATIVI", attempt], ["SARTI", Save.d.jumps - jumps0], ["SECONDI", int(run_t)]] if mode != "survival" else [["METRI", int(sim.px)], ["SARTI", Save.d.jumps - jumps0], ["RECORD", Save.survival_best()]]
	var cw := tw / 3.0
	for q in 3:
		UI.panel(box, Rect2(tx + q * cw + 3, y + 40, cw - 6, 50), "panel_t")
		UI.label(box, st[q][0], Rect2(tx + q * cw + 3, y + 44, cw - 6, 14), 10, "c8b4e8", HORIZONTAL_ALIGNMENT_CENTER, true)
		var nl := UI.label(box, "0", Rect2(tx + q * cw + 3, y + 58, cw - 6, 26), 22, "ffffff", HORIZONTAL_ALIGNMENT_CENTER, true)
		var ct := nl.create_tween()
		ct.tween_interval(0.25 + q * 0.15)
		ct.tween_method(func(z: float): nl.text = str(int(z)), 0.0, float(st[q][1]), 0.6).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	UI.label(box, (sub + "\n" if title == "DEMO FINITA!" else "") + extra, Rect2(tx, y + 96, tw, 84), 14, "fff3d0", HORIZONTAL_ALIGNMENT_CENTER, false, true)
	var nxt := -1
	if won and mode == "level":
		nxt = Demo.next(idx) if Demo.on else (idx + 1 if idx < 9 else -1)
	var bs := [["MENU", leave, "btn_d"], ["RIGIOCA", _replay, "btn_b" if nxt >= 0 else "btn_y"]]
	if nxt >= 0:
		bs.append(["PROSSIMO", func(): main.play("level", nxt), "btn_y"])
	var bw := 148.0
	var bx := x + w / 2 - (bs.size() * (bw + 8) - 8) / 2
	for q in bs.size():
		UI.button(box, bs[q][0], Rect2(bx + q * (bw + 8), y + h - 66, bw, 50), bs[q][1], 18, bs[q][2])
	box.pivot_offset = v / 2
	box.scale = Vector2(0.7, 0.7); box.modulate.a = 0.0
	var tb := create_tween().set_parallel()
	tb.tween_property(box, "scale", Vector2.ONE, 0.32).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tb.tween_property(box, "modulate:a", 1.0, 0.15)

func _clear_overlay() -> void:
	if overlay:
		overlay.queue_free()
		overlay = null

func _replay() -> void:
	_clear_overlay()
	hudc.visible = true
	cps.clear()
	attempt = 0
	restart()

func leave() -> void:
	Save.save_all()
	Snd.stop()
	main.menu({"level": "levels", "practice": "levels", "drill": "drills", "survival": "home"}[mode], idx + (100 if mode == "practice" else 0))

func pause() -> void:
	if state != "play":
		return
	state = "pause"
	Snd.music.stream_paused = true
	hold = false; touches.clear()
	overlay = Control.new()
	overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	hud.add_child(overlay)
	var v := vs()
	var r := ColorRect.new()
	r.color = Color(0.05, 0, 0.08, 0.62)
	r.set_anchors_preset(Control.PRESET_FULL_RECT)
	overlay.add_child(r)
	var box := Control.new()
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	overlay.add_child(box)
	var w := 372.0
	var h := 274.0
	var x := (v.x - w) / 2
	var y := (v.y - h) / 2
	UI.panel(box, Rect2(x, y, w, h))
	UI.label(box, "INTERVALLO", Rect2(x, y + 14, w, 30), 26, "ffd23c", HORIZONTAL_ALIGNMENT_CENTER, true)
	UI.label(box, "%s   %s" % [info.name, pct_l.text], Rect2(x, y + 44, w, 20), 15)
	UI.button(box, "RIPRENDI", Rect2(x + 36, y + 70, w - 72, 56), resume, 24, "btn_y")
	UI.button(box, "DA CAPO", Rect2(x + 36, y + 132, 146, 48), _replay, 17, "btn_b")
	UI.button(box, "ESCI", Rect2(x + 190, y + 132, 146, 48), leave, 17, "btn")
	for q in 2:
		var k: String = ["music", "sfx"][q]
		var nm: String = ["MUSICA", "EFFETTI"][q]
		var on: bool = Save.d[k] > 0.001
		var b := UI.button(box, "%s: %s" % [nm, "SI" if on else "NO"], Rect2(x + 36 + q * 154, y + 190, 146, 42), func(): pass, 13, "btn_g" if on else "btn_d")
		b.pressed.connect(func():
			Save.d[k] = 0.0 if Save.d[k] > 0.001 else float(Save.DEF[k])
			var o2: bool = Save.d[k] > 0.001
			b.text = "%s: %s" % [nm, "SI" if o2 else "NO"]
			for z in ["normal", "hover", "pressed"]: b.add_theme_stylebox_override(z, UI.sb("btn_g" if o2 else "btn_d"))
			Snd.volumes())
	UI.label(box, "Tentativo %d" % attempt, Rect2(x, y + h - 36, w, 18), 13, "c8b4e8")
	box.pivot_offset = v / 2
	box.scale = Vector2(0.85, 0.85)
	create_tween().tween_property(box, "scale", Vector2.ONE, 0.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

func resume() -> void:
	_clear_overlay()
	state = "play"
	Snd.music.stream_paused = false

func back() -> void:
	match state:
		"play": pause()
		"pause": resume()
		"intro": _end_intro()
		"over", "win": leave()

func app_paused() -> void:
	if state == "play":
		pause()

func _notification(w: int) -> void:
	if w == NOTIFICATION_APPLICATION_FOCUS_OUT and sim and not bot:
		app_paused()

func _input(e: InputEvent) -> void:      # prima della GUI: minima latenza
	_handle(e)

func _handle(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if e.pressed and _snack_tap(e.position):
			return
		if e.pressed and not on_button(e.position):
			touches[e.index] = true
			_down()
		elif not e.pressed:
			touches.erase(e.index)
			if touches.is_empty():
				hold = false
	elif e is InputEventMouseButton and e.device != InputEvent.DEVICE_ID_EMULATION and e.button_index == MOUSE_BUTTON_LEFT:
		if e.pressed and _snack_tap(e.position):
			return
		if e.pressed and not on_button(e.position):
			_down()
		elif not e.pressed:
			hold = false
	elif e is InputEventKey and e.keycode in [KEY_SPACE, KEY_UP, KEY_W] and not e.echo:
		if e.pressed:
			_down()
		else:
			hold = false
	if e is InputEventKey and e.pressed and not e.echo and mode == "practice":
		if e.keycode == KEY_Z: add_cp()
		if e.keycode == KEY_X: del_cp()
	if e is InputEventKey and e.pressed and not e.echo:
		if e.keycode == KEY_F: use_ball()
		if e.keycode == KEY_G: use_super()

func _snack_tap(p: Vector2) -> bool:
	if state != "intro" or p.distance_to(snack()) > 38:
		return false
	if not snack_got:
		snack_got = true
		found_egg("suppli")
		_emit(Vector2(sim.px + (snack().x - ox()) / TS, 0.5), 20, 4, Color.WHITE, 7.0)
	return true

func _down() -> void:
	if state == "play":
		hold = true
		sim.press()
	elif state == "dead" and dead_t > 0.25 and mode != "survival":
		restart()
	elif state == "intro" and intro_t > 0.5:
		_end_intro()

# ------------------------------------------------------------ effetti
func _emit(p: Vector2, n: int, ix: int, col: Color, sp: float) -> void:
	if Save.d.lowfx:
		n = n / 3 + 1
	for q in n:
		if parts.size() > 170:
			return
		var a := randf() * TAU
		var l := randf_range(0.35, 0.95)
		parts.append([p, Vector2(cos(a), sin(a)) * sp * randf_range(0.3, 1.0) + Vector2(0, sp * 0.3), l, l, ix, col, randf_range(0.6, 1.25)])

## Sbuffi di polvere che si allargano e svaniscono.
func _puff(p: Vector2, n: int, sp: float) -> void:
	if Save.d.lowfx:
		return
	for q in n:
		if parts.size() > 170:
			return
		var l := randf_range(0.3, 0.6)
		parts.append([p + Vector2(randf_range(-0.2, 0.2), 0), Vector2(randf_range(-1.6, 0.9) * sp, randf_range(0.2, 0.9) * sp * (sim.grav if sim else 1)), l, l, -1, Color(1, 1, 1, 0.42), randf_range(0.8, 1.5)])

func _ring(p: Vector2, col: Color, r: float, d: float) -> void:
	if rings.size() < 14 and not Save.d.lowfx:
		rings.append([p, 0.0, d, r, col])

func _fx(dt: float) -> void:
	_fly_kicks(dt)
	var k := parts.size() - 1
	while k >= 0:
		var p: Array = parts[k]
		p[2] -= dt
		if p[2] <= 0:
			parts.remove_at(k)
		else:
			p[1].y -= (14.0 if p[4] >= 0 else -1.0) * dt
			p[0] += p[1] * dt
		k -= 1
	k = rings.size() - 1
	while k >= 0:
		rings[k][1] += dt
		if rings[k][1] >= rings[k][2]:
			rings.remove_at(k)
		k -= 1
	shake = move_toward(shake, 0, dt * 3)
	flash = move_toward(flash, 0, dt * 1.6)
	boss_hit += dt
	k = shots.size() - 1
	while k >= 0:
		shots[k].t += dt * 3.2
		if shots[k].t >= 1:
			shots.remove_at(k)
			boss_hit = 0.0
			shake = 0.8; ab = 0.4; cam_z = maxf(cam_z, 0.035)
			var hp := boss_pos()
			var hw := Vector2(_vx() + (hp.x - ox()) / TS, (gy() - hp.y) / TS)
			_ring(hw, Color("ffd93c"), 130, 0.45); _emit(hw, 12, 6, Color("ffe07a"), 11.0)
			Snd.play("boom" if sim.kicks >= lv.hp and shots.is_empty() else "kick", 1.0 if sim.kicks >= lv.hp else 0.7)
			if sim.kicks >= lv.hp and boss_dead == 0.0:
				boss_dead = 0.001
				joke_l.text = "TOPO ELIMINATO! FORMAGGIO PE' TUTTI!" if rat else "PALLONE SUPREMO SGONFIATO!"
		k -= 1
	if boss_dead > 0:
		boss_dead += dt
		if boss_dead > 1.8 and state == "play" and (joke_l.text.begins_with("PALLONE") or joke_l.text.begins_with("TOPO")):
			joke_l.text = ""

# ------------------------------------------------------------ disegno
func _vx() -> float:
	if state == "play" and sim.beat > 0 and beat_now() > sim.beat:
		return lv.x_at(min(beat_now(), sim.beat + Sim.DT))
	return sim.px

func ox() -> float:
	return vs().x * 0.29

func scr(p: Vector2) -> Vector2:
	return Vector2(ox() + (p.x - _vx()) * TS, gy() - p.y * TS)

func boss_pos() -> Vector2:
	var b := beat_now()
	var k: float = clamp((b - lv.boss_from) / 4.0, 0.0, 1.0)
	k = 1.0 - pow(1.0 - k, 3)
	if rat:                      # il muso del topo gigante, al centro
		return Vector2(vs().x * 0.5 + 24 + sin(b * PI * 0.25) * 16, gy() - 158 + 300 * (1.0 - k) + sin(b * PI * 0.5) * 5)
	return Vector2(vs().x + 90 - 170 * k, gy() - 130 + sin(b * PI * 0.5) * 34 - (absf(sin(b * PI)) * 8))

func boss_on() -> bool:
	return lv.boss_from >= 0 and sim.beat > lv.boss_from and boss_dead < 1.0

func _ground(x0: float, x1: float, tex: Texture2D, up: bool, y: float) -> void:
	# x0,x1 in pixel schermo; allineato al mondo. La texture e' larga 256 unita', il filo d'erba sta 8 sotto al bordo
	if x1 <= x0:
		return
	var off := fposmod(_vx() * TS - ox() + x0, 256.0)
	var x := x0
	if not up:
		world.draw_set_transform(Vector2(0, y), 0, Vector2(1, -1))
	while x < x1:
		var w: float = min(256.0 - off, x1 - x)
		world.draw_texture_rect_region(tex, Rect2(x, (y if up else 0.0) - 8.0, w, 128), Rect2(off * 4, 0, w * 4, 512))
		x += w
		off = 0.0
	world.draw_texture_rect(Art.t("grad"), Rect2(x0, (y if up else 0.0) + 10, x1 - x0, 110), false, Color(0.05, 0, 0.09, 0.8))
	if not up:
		world.draw_set_transform(Vector2.ZERO)
		if y > 118:
			world.draw_rect(Rect2(x0, -20, x1 - x0, y - 98), Color(0.05, 0.01, 0.08))

const PIT := ["ff5a2a", "ff7a1c", "ff7a2a", "ff5a2a", "ff3a3a", "2a9aff", "ff4a1c", "ff2d8e", "a04aff", "7adf3a"]
## Fossa: pareti in ombra, liquido che ondeggia e brilla sul fondo.
func _pit(s0: float, s1: float, g: float, b: float, pulse: float, cave: bool) -> void:
	var c := world
	var w := s1 - s0
	c.draw_rect(Rect2(s0, g - 1, w, 90), Color(0.045, 0.005, 0.06))
	var col := Color(PIT[theme])
	var gr := Art.t("grad")
	if cave:                         # passaggio sotterraneo: si puo' camminare
		var fy := g - Sim.CAVE_Y * TS
		for q in range(int((s0 + _vx() * TS) / 44) - 1, int((s1 + _vx() * TS) / 44) + 1):
			var lx := q * 44.0 - _vx() * TS + ox() + (q * 17) % 20
			if lx > s0 + 2 and lx < s1 - 18:
				c.draw_rect(Rect2(lx, g + 10 + (q * 13) % 20, 16, 6), Color(0.20, 0.08, 0.12))
		c.draw_texture_rect(gr, Rect2(s0, g, w, fy - g), false, Color(col.r, col.g, col.b, 0.30 + 0.15 * pulse))
		c.draw_rect(Rect2(s0, fy, w, 70), Color(0.28, 0.10, 0.10)); c.draw_rect(Rect2(s0, fy, w, 2.5), col.lightened(0.25))
	else:
		c.draw_texture_rect(gr, Rect2(s0, g + 2, w, 66), false, Color(col.r, col.g, col.b, 0.55 + pulse * 0.2))
		for m in 2:
			var pts := PackedVector2Array([Vector2(s1, g + 90), Vector2(s0, g + 90)])
			var n := maxi(3, int(w / 9.0))
			for q in n + 1:
				var x := s0 + w * q / n
				var wx := x + _vx() * TS
				pts.append(Vector2(x, g + 38 + m * 9 - pulse * 2 + sin(wx * 0.055 + b * 2.4 + m * 2) * 3.0 + sin(wx * 0.021 - b * 1.3) * 2.0))
			c.draw_colored_polygon(pts, col.darkened(0.25) if m == 0 else col.lightened(0.12))
		for q in int(w / 40) + 1:         # bolle
			var u := fposmod(b * 0.45 + q * 0.37, 1.0)
			var bx := s0 + 8 + fposmod(q * 61.0, maxf(1.0, w - 16))
			c.draw_circle(Vector2(bx, g + 46 - u * 24), 2.6 * (1.0 - u) + 0.6, col.lightened(0.45), true, -1, true)
	for q in 2:                      # spessore delle pareti
		var ex: float = [s0, s1][q]
		var d: float = [1.0, -1.0][q]
		for m in 4:
			c.draw_rect(Rect2(ex if d > 0 else ex - 3 * (m + 1), g - 1, 3 * (m + 1), 90), Color(0.02, 0, 0.04, 0.26))
		c.draw_line(Vector2(ex, g - 6), Vector2(ex, g + 80), Color(0.05, 0.0, 0.05), 2.5)

## Altezza del terreno sotto un punto (per l'ombra); -99 = vuoto.
func _floor(x: float, y: float) -> float:
	var h := 0.0
	for p in lv.pits:
		if x > p.x and x < p.y:
			h = -99.0
	var q := sim.lo
	while q < lv.objs.size() and lv.objs[q].x < x + 1.0:
		var o := lv.objs[q]
		q += 1
		if o.t == Sim.BLOCK and x > o.x - 0.35 and x < o.x + o.w + 0.35 and o.y + o.h <= y + 0.1:
			h = maxf(h, o.y + o.h)
	return h

func _shadow(p: Vector2, w: float, a: float) -> void:
	world.draw_texture_rect(Art.t("shadow"), Rect2(p.x - w, p.y - w * 0.2, w * 2, w * 0.4), false, Color(0, 0, 0.02, a))

## Er topo: mezzo busto enorme dietro al pavimento. Le braccia seguono i pugni in arrivo.
var fists: Array = []         # [punto schermo, spalla, davanti]
func _calc_fists(b: float) -> void:
	fists.clear()
	var v := vs()
	var f := boss_pos()
	var near := []
	var q := sim.lo
	while q > 0 and lv.objs[q - 1].x > sim.px - 12:
		q -= 1
	while q < lv.objs.size() and lv.objs[q].x < sim.px + 16:
		var o := lv.objs[q]
		q += 1
		if o.t == Sim.BALL and not o.seen_gone:
			near.append(o)
	for side in 2:
		var sh := f + Vector2((-1 if side == 0 else 1) * 128, 62)
		var rest := f + Vector2((-72.0 if side == 0 else 150.0) + 5 * sin(b * PI), 108 + 7 * sin(b * PI + side * 2))
		var p := rest
		var hot := false
		for o in near:
			if int(o.i) % 2 != side:
				continue
			var d: float = b - o.bm
			if d < -1.75 or d > 0.95:
				continue
			hot = true
			if o.k == "slam":
				var up := scr(Vector2(o.x, o.y + 4.6))
				if d < -1.3:
					p = rest.lerp(up, smoothstep(0, 1, (d + 1.75) / 0.45))
				elif d < 0.4:
					var w := scr(Sim.obj_pos(o, b))
					p = Vector2(w.x, maxf(w.y, up.y))
				else:
					p = scr(Vector2(o.x, o.y)).lerp(rest, smoothstep(0, 1, (d - 0.4) / 0.55))
			else:
				var st := scr(Sim.obj_pos(o, maxf(b, o.bm - 0.95)))
				if d < -0.95:
					p = rest.lerp(st, smoothstep(0, 1, (d + 1.75) / 0.8))
				elif d < 0.35:
					p = scr(Sim.obj_pos(o, b))
				else:
					p = scr(Sim.obj_pos(o, o.bm + 0.35)).lerp(rest, smoothstep(0, 1, (d - 0.35) / 0.6))
			break
		fists.append([p, sh, hot])
	for o in near:
		if b < o.bm - 1.0 or b > o.bm + 0.45:
			continue
		var w := scr(Sim.obj_pos(o, b))
		if o.k == "slam":
			w.y = maxf(w.y, scr(Vector2(o.x, o.y + 4.6)).y)
		if not fists.any(func(q): return q[0].distance_to(w) < 14):
			fists.append([w, f + Vector2((-1 if int(o.i) % 2 == 0 else 1) * 128, 62), true])

func _draw_rat(b: float, pulse: float) -> void:
	var c := world
	_calc_fists(b)
	var p := boss_pos()
	var ph := 0
	if boss_hit < 0.45 or boss_dead > 0:
		ph = 1
	elif (fists[0][2] or fists[1][2]) and fposmod(b, 2.0) < 1.0:
		ph = 2
	var hit := maxf(0.0, 1.0 - boss_hit / 0.4)
	var off := Vector2(randf_range(-1, 1), randf_range(-1, 1)) * hit * 9
	if boss_dead > 0:            # affonda nella melma
		off += Vector2(sin(boss_dead * 50) * 7, boss_dead * boss_dead * 330)
		if int(boss_dead * 60) % 4 == 0:
			_emit(Vector2(_vx() + (p.x + randf_range(-90, 90) - ox()) / TS, randf_range(1, 6)), 7, [0, 1, 4][randi() % 3], [Color("8ae04a"), Color.WHITE, Color.WHITE][randi() % 3], 9.0)
	var s := 1.0 + pulse * 0.015
	c.draw_set_transform(p + off, sin(b * PI * 0.25) * 0.03, Vector2(s, s))
	c.draw_texture_rect(Art.t("bigrat%d" % ph), Rect2(-194, -140, 384, 312), false, Color.WHITE if hit <= 0 else Color(1.0, 0.62, 0.6))
	c.draw_set_transform(Vector2.ZERO)
	if ph != 1:                  # occhi che brillano
		for x in [-42, 42]:
			c.draw_texture_rect(Art.t("glow"), Rect2(p + off + Vector2(x - 36, -72), Vector2(72, 72)), false, Color(1, 0.25, 0.1, 0.35 + pulse * 0.3))
	for f in fists:              # braccia pelose
		var a: Vector2 = f[1] + off
		var e: Vector2 = f[0] + off
		var mid := (a + e) / 2 + Vector2(signf(a.x - p.x) * 34, 26)
		for q in 24:              # braccio: palle di pelo fitte
			var u := q / 23.0
			var w := a.lerp(mid, u).lerp(mid.lerp(e, u), u)
			var z := 1.5 - 0.55 * u
			c.draw_texture_rect(Art.t("ratarm"), Rect2(w - Vector2(24, 24) * z, Vector2(48, 48) * z), false)

func _draw_fists(b: float) -> void:
	var c := world
	# bersagli a terra: dove arriva il pugno
	for q in range(sim.lo, lv.objs.size()):
		var o := lv.objs[q]
		if o.x > sim.px + 20:
			break
		if o.t == Sim.BALL and not o.gone and b < o.bm - 0.9 and o.y < 0.8:
			var p := scr(Vector2(o.x, 0.04))
			var k := 0.5 + 0.5 * sin(b * TAU)
			c.draw_set_transform(p, 0, Vector2(1, 0.32))
			c.draw_circle(Vector2.ZERO, 27, Color(1, 0.2, 0.1, 0.28 + 0.2 * k), true, -1, true)
			c.draw_arc(Vector2.ZERO, 27, 0, TAU, 32, Color(1, 0.35, 0.2, 0.95), 4, true)
			c.draw_arc(Vector2.ZERO, 27 + 14 * (1.0 - fposmod(b * 2, 1.0)), 0, TAU, 32, Color(1, 0.8, 0.3, 0.6), 2.5, true)
			c.draw_set_transform(Vector2.ZERO)
	if not boss_on() or boss_dead > 0:
		return
	for f in fists:
		var fl := _floor(_vx() + (f[0].x - ox()) / TS, 1.0)
		if fl > -9 and f[2]:
			_shadow(Vector2(f[0].x, gy() + 1), 40, clampf(0.65 - (gy() - f[0].y) / 320.0, 0.1, 0.6))
		c.draw_texture_rect(Art.t("fist"), Rect2(f[0].x - 42, f[0].y - 35, 84, 72), false)

func _draw_boss(b: float, pulse: float) -> void:
	var c := world
	var X := _vx()
	var g := gy()
	var p := boss_pos()
	var ph := 0
	if boss_hit < 0.45 or boss_dead > 0:
		ph = 1
	elif fposmod(b, 2.0) < 0.6:
		ph = 2
	var s := (0.95 if rat else 1.0) + pulse * 0.05
	var rot := sin(b * PI * 0.5) * (0.05 if rat else 0.12)
	if boss_dead > 0:
		s = 1.0 + boss_dead * 0.35 + sin(boss_dead * 40) * 0.06
		rot = boss_dead * 5
		p += Vector2(-boss_dead * 60, -sin(boss_dead * PI) * 60)
		if int(boss_dead * 60) % 5 == 0:
			_emit(Vector2(X + (p.x - ox()) / TS, (g - p.y) / TS), 6, [1, 2, 4][randi() % 3], Color.WHITE, 9.0)
	c.draw_set_transform(p, rot, Vector2(s, s))
	c.draw_texture_rect(Art.t("boss%d" % ph), Rect2(-92, -102, 184, 184), false, Color.WHITE if boss_hit > 0.2 else Color(1, 0.6, 0.55))
	c.draw_set_transform(Vector2.ZERO)

# ------------------------------------------------------------ cinematica: er topo esce dalla fogna
func snack() -> Vector2:          # er suppli' caduto ar topo: toccalo!
	return Vector2(vs().x - 44 - UI.inset(vs().x), gy() - 14)

func _start_intro() -> void:
	state = "intro"; intro_t = 0.0; intro_n = 0
	hudc.visible = false
	Snd.stop()
	skip_b = UI.button(hud, "SALTA", Rect2(vs().x - 114 - UI.inset(vs().x), 34, 96, 40), _end_intro, 16, "btn_d")

func _end_intro() -> void:
	if state != "intro":
		return
	attempt -= 1
	Save.d.attempts[info.id] = int(Save.d.attempts.get(info.id, 1)) - 1
	flash = 0.9; flash_c = Color("8ae04a")
	restart()

func _intro(dt: float) -> void:
	var was := intro_t
	intro_t += dt
	var at := func(x: float) -> bool: return was < x and intro_t >= x
	var hole := Vector2(sim.px + (vs().x * 0.5 + 24 - ox()) / TS, 0.4)
	if intro_t < 1.1 and int(intro_t * 5) != int(was * 5):
		Snd.play("click", 0.6)
	if at.call(1.35):
		Snd.play("pad", 0.4)
	for q in [1.9, 2.25, 2.55, 2.8, 3.0]:
		if at.call(q):
			Snd.play("kick", 0.55 + q * 0.1); shake = 0.25 + q * 0.12
			_emit(hole, 6, 0, Color("8ae04a"), 4.0 + q)
	if at.call(3.2):
		Snd.play("boom"); Snd.play("death", 0.6)
		shake = 1.8; flash = 0.7; flash_c = Color("8ae04a")
		for q in 3:
			_emit(hole + Vector2(q - 1, 0.5), 26, [0, 4, 0][q], [Color("8ae04a"), Color.WHITE, Color("4a7a2a")][q], 13.0)
	if at.call(3.83):
		Snd.play("kick", 0.5); Snd.play("boom", 1.3); shake = 1.4
		for q in [-1, 1]:
			_emit(Vector2(sim.px + (vs().x * 0.5 + 24 + q * 172 - ox()) / TS, 0.2), 12, 0, Color("8ae04a"), 8.0)
	if at.call(4.3) or at.call(4.55) or at.call(4.8) or at.call(5.05):
		Snd.play("orb", randf_range(1.7, 2.3))
	if at.call(5.6):
		Snd.play("boom", 0.8); shake = 1.0; flash = 0.4; flash_c = Color.WHITE
	if intro_t >= INTRO_T:
		_end_intro()

func _talk(p: Vector2, s: String, k: float, tip: Vector2) -> void:
	var c := world
	var n := clampi(int(k), 0, s.length())
	if n <= 0:
		return
	var w := Art.title.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 28
	for q in 2:
		var e := 3.0 if q == 0 else 0.0
		var col := Color("1a0510") if q == 0 else Color.WHITE
		c.draw_colored_polygon(PackedVector2Array([Vector2(tip.x - 11 - e, p.y + 30), Vector2(tip.x + 11 + e, p.y + 30), tip + Vector2(0, e * 1.6)]), col)
		var sb := StyleBoxFlat.new()
		sb.bg_color = col; sb.set_corner_radius_all(14); sb.anti_aliasing = true
		c.draw_style_box(sb, Rect2(p.x - w / 2 - e, p.y - e, w + e * 2, 34 + e * 2))
	c.draw_string(Art.title, Vector2(p.x - w / 2 + 14, p.y + 23), s.left(n), HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("a3172b"))

func _draw_intro() -> void:
	var c := world
	var v := vs()
	var g := gy()
	var T := intro_t
	var hx := v.x * 0.5 + 24
	var up := 0.0
	if T > 3.2:
		var u := (T - 3.2) / 0.7
		up = minf(u, 1.0) + sin(clampf(u, 0, 1) * PI) * 0.12
	var talk := T > 4.2 and T < 5.4
	if T > 3.2:
		var p := Vector2(hx, g - 158 + 300 * (1.0 - up) + 3 * sin(T * 4))
		var fy := clampf((T - 3.65) / 0.18, 0, 1)
		for sd in [-1, 1]:
			var a := p + Vector2(sd * 128, 62)
			var e := Vector2(hx + sd * 172, lerpf(g - 230, g - 18, fy * fy))
			for q in 24:
				var u2 := q / 23.0
				var w := a.lerp((a + e) / 2 + Vector2(sd * 34, 0), u2).lerp(((a + e) / 2 + Vector2(sd * 34, 0)).lerp(e, u2), u2)
				var z := 1.5 - 0.55 * u2
				c.draw_texture_rect(Art.t("ratarm"), Rect2(w - Vector2(24, 24) * z, Vector2(48, 48) * z), false)
		c.draw_texture_rect(Art.t("bigrat%d" % (2 if (talk and int(T * 9) % 2 == 0) or T < 4.1 else 0)), Rect2(p + Vector2(-194, -140), Vector2(384, 312)), false)
		for x2 in [-42, 42]:
			c.draw_texture_rect(Art.t("glow"), Rect2(p + Vector2(x2 - 44, -80), Vector2(88, 88)), false, Color(1, 0.25, 0.1, 0.5))
	elif T > 1.3:                # due occhi enormi nel buio
		var o := clampf((T - 1.3) / 0.3, 0, 1) * (0.1 if fposmod(T, 0.9) < 0.07 else 1.0)
		for x2 in [-42, 42]:
			var e := Vector2(hx + x2, g - 130 + 4 * sin(T * 3))
			c.draw_texture_rect(Art.t("glow"), Rect2(e - Vector2(60, 60), Vector2(120, 120)), false, Color(1, 0.15, 0.05, 0.7 * o))
			c.draw_set_transform(e, 0, Vector2(1, o))
			for r2 in [[25.0, "5a0808"], [21.0, "ff3a1a"], [13.0, "ffb02a"]]:
				c.draw_circle(Vector2.ZERO, r2[0], Color(r2[1]), true, -1, true)
			c.draw_set_transform(e, 0, Vector2(0.26, o))
			c.draw_circle(Vector2.ZERO, 13, Color("0c070f"), true, -1, true)
			c.draw_set_transform(Vector2.ZERO)
	_ground(-20, v.x + 20, Art.t("ground9"), true, g)
	if T > 3.65:
		for sd in [-1, 1]:
			c.draw_texture_rect(Art.t("fist"), Rect2(hx + sd * 172 - 42, lerpf(g - 265, g - 47, minf(1.0, (T - 3.65) / 0.18)), 84, 72), false)
	if not snack_got:
		var sk := snack() + Vector2(0, -absf(sin(T * 6)) * 3)
		c.draw_texture_rect(Art.t("glow"), Rect2(sk - Vector2(24, 24), Vector2(48, 48)), false, Color(1, 0.7, 0.2, 0.25 + 0.2 * sin(T * 6)))
		Art.guy(c, Art.t("totti_suppli"), 0, Rect2(sk - Vector2(26, 33), Vector2(52, 52)))
	# Totti arriva di corsa e si ferma
	var x := lerpf(-40, minf(ox(), hx - 230), clampf(T / 1.0, 0, 1))
	var f := int(T * 22) % 12 if T < 1.0 else (12 if T > 3.2 and T < 3.6 else 24)
	var y := g - 16.0 - (26.0 * sin(clampf((T - 3.2) / 0.4, 0, 1) * PI) if T > 3.2 else 0.0)
	c.draw_set_transform(Vector2(x, y), 0, Vector2(1.5, 1.5))
	if T < 1.0 or f == 12:
		Art.guy(c, Art.t("totti_" + skin.id), f, Rect2(-32, -47, 64, 64))
	else:
		Art.big(c, Art.t("big_" + skin.id), 10, Rect2(-32, -47, 64, 64))
	c.draw_set_transform(Vector2.ZERO)
	if T > 1.2 and T < 2.9:
		_talk(Vector2(maxf(x + 40, 150), g - 130), "MA CHE E' STA PUZZA?", (T - 1.2) * 26, Vector2(x + 14, g - 66))
	if T > 4.2 and T < 5.7:
		_talk(Vector2(hx, 34), "SQUIT! QUA SOTTO COMANNO IO!", (T - 4.2) * 30, Vector2(hx + 4, 80))
	_draw_parts()
	# bande da cinema e cartello col nome
	var bh := 26.0 * clampf(T / 0.4, 0, 1)
	c.draw_rect(Rect2(-20, -20, v.x + 40, bh + 20), Color.BLACK); c.draw_rect(Rect2(-20, v.y - bh, v.x + 40, bh + 40), Color.BLACK)
	if T > 5.6:
		var k := 1.0 + 1.6 * pow(maxf(0.0, 1.0 - (T - 5.6) / 0.16), 2)
		c.draw_rect(Rect2(-20, v.y * 0.5 - 40, v.x + 40, 74), Color(0.04, 0.02, 0.06, 0.82))
		c.draw_rect(Rect2(-20, v.y * 0.5 - 40, v.x + 40, 4), Color("7cc4f0")); c.draw_rect(Rect2(-20, v.y * 0.5 + 30, v.x + 40, 4), Color.WHITE)
		c.draw_set_transform(Vector2(v.x / 2, v.y * 0.5 + 8), 0, Vector2(k, k))
		for q in 2:
			var tx: String = ["ER TOPO LAZIALE", "RE DELLE FOGNE, TERRORE DE ROMA"][q]
			var fz: int = [46, 15][q]
			c.draw_string_outline(Art.title, Vector2(-300, [0, 19][q]), tx, HORIZONTAL_ALIGNMENT_CENTER, 600, fz, 12 if q == 0 else 6, Color("1a0510"))
			c.draw_string(Art.title, Vector2(-300, [0, 19][q]), tx, HORIZONTAL_ALIGNMENT_CENTER, 600, fz, [Color("7cc4f0"), Color.WHITE][q])
		c.draw_set_transform(Vector2.ZERO)
	if flash > 0:
		c.draw_rect(Rect2(-20, -20, v.x + 40, v.y + 40), Color(flash_c.r, flash_c.g, flash_c.b, flash * 0.6))

func _draw_world() -> void:
	var c := world
	if state == "intro":
		_draw_intro()
		return
	var v := vs()
	var b := beat_now()
	var pulse := exp(-4.0 * fposmod(b, 1.0))
	var acc := Color(Art.ACC[theme])
	var X := _vx()
	var left := X - ox() / TS - 2.0
	var right := left + v.x / TS + 4.0
	var g := gy()
	var gt := Art.t("ground%d" % theme)
	if rat and boss_on():
		_draw_rat(b, pulse)
	# terreno con buche
	var a := -20.0
	for p in lv.pits:
		if p.y < left:
			continue
		if p.x > right:
			break
		var s0 := scr(Vector2(p.x, 0)).x
		var s1 := scr(Vector2(p.y, 0)).x
		_pit(s0, s1, g, b, pulse, p in lv.caves)
		_ground(a, min(s0, v.x + 20), gt, true, g)
		a = s1
	_ground(max(a, -20.0), v.x + 20, gt, true, g)
	for z in lv.zones:
		if z.y < left or z.x > right:
			continue
		_ground(max(scr(Vector2(z.x, 0)).x, -20.0), min(scr(Vector2(z.y, 0)).x, v.x + 20), gt, false, g - z.z * TS)
	# arrivo
	if lv.win_beat < 1e8:
		var gx := scr(Vector2(lv.x_at(lv.win_beat) + 5.0, 0))
		if gx.x < v.x + 200:
			_shadow(Vector2(gx.x + 60, g + 1), 92, 0.5)
			c.draw_texture_rect(Art.t("goal"), Rect2(gx.x - 38, g - 174, 208, 192), false)
			if state == "win":
				var k: float = clamp((b - lv.win_beat) * 0.9, 0.0, 1.0)
				var from := scr(Vector2(sim.px + 1, 0.5))
				var bp := from.lerp(Vector2(gx.x + 66, g - 60), k) - Vector2(0, sin(k * PI) * 70)
				if k >= 1.0:
					bp.y = minf(g - 13, g - 60 + 90 * pow((b - lv.win_beat) * 0.9 - 1.0, 2) * 3)
				for q in 6:
					if k < 1.0 and k > 0.05 * q:
						var kk := k - 0.05 * q
						var tp := from.lerp(Vector2(gx.x + 66, g - 60), kk) - Vector2(0, sin(kk * PI) * 70)
						c.draw_circle(tp, 11 - q * 1.5, Color(1, 1, 1, 0.22), true, -1, true)
				c.draw_set_transform(bp, b * 8 if k < 1.0 else 0.0)
				c.draw_texture_rect(Art.t("ball"), Rect2(-20, -20, 40, 40), false)
				c.draw_set_transform(Vector2.ZERO)
	# scritta tentativo
	if mode in ["level", "practice"] and X < 30 and state == "play":
		var tp := scr(Vector2(9, 4.3))
		Art.txt(c, tp, "TENTATIVO %d" % attempt, 30, Color("ffe066"), HORIZONTAL_ALIGNMENT_LEFT, -1, 9)
		info_l.text = ""
	if idx == 0 and mode == "level" and state == "play" and best0 < 25 and not bot:      # le prime volte: quando toccare
		for q in range(sim.lo, mini(sim.lo + 8, lv.objs.size())):
			var o := lv.objs[q]
			var d := o.x - X
			if o.t == Sim.SPIKE and d > 0.9 and d < 3.4 and sim.grounded:
				var near := d < 2.2
				var hp := scr(Vector2(X, sim.y)) + Vector2(0, -56)
				Art.txt(c, hp + Vector2(-80, 0), "TOCCA!" if near else "...", 26 if near else 20, Color("7dffa0") if near else Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, 160, 8)
				break
	# ombre per terra
	var j := sim.lo
	while j > 0 and lv.objs[j - 1].x + lv.objs[j - 1].w > left:
		j -= 1
	for q in range(j, lv.objs.size()):
		var o := lv.objs[q]
		if o.x > right:
			break
		if o.seen_gone or o.inv:
			continue
		if o.t == Sim.BLOCK:
			if o.y < 5:
				c.draw_texture_rect(Art.t("shadow"), Rect2(scr(Vector2(o.x, 0)).x - 12, g - 6, o.w * TS + 24, 14), false, Color(0, 0, 0.02, 0.55 if o.y < 0.1 else 0.30))
		elif o.t == Sim.SPIKE:
			var sp0 := scr(Vector2(o.x, o.y))
			_shadow(sp0 + Vector2(0, 1), 21, 0.55)
	# oggetti
	var bt := _block_style()
	var sp := Art.t("spike%d" % theme)
	var sw := Art.t("saw%d" % theme)
	for q in range(j, lv.objs.size()):
		var o := lv.objs[q]
		if o.x > right and o.t != Sim.BALL:
			if o.x > right + 24:
				break
			continue
		if o.seen_gone:
			continue
		var pop: float = clamp((right - 2.0 - o.x) / 2.5, 0.0, 1.0)      # entrano in scena salendo
		pop = 1.0 - (1.0 - pop) * (1.0 - pop)
		match o.t:
			Sim.BLOCK:
				var r := Rect2(scr(Vector2(o.x, o.y + o.h)), Vector2(o.w * TS, o.h * TS))
				c.draw_set_transform(r.position, 0, Vector2(0.25, 0.25))
				c.draw_style_box(bt, Rect2(Vector2.ZERO, r.size * 4))
				c.draw_set_transform(Vector2.ZERO)
			Sim.SPIKE:
				var p := scr(Vector2(o.x, o.y))
				var k := (1.0 + pulse * 0.07) * (0.6 + 0.4 * pop)
				if o.k == "fake":        # la spina finta ogni tanto "salta" come un vecchio videogioco
					if fposmod(b, 2.0) < 0.16:
						p.x += 5
						c.draw_texture_rect(sp, Rect2(p.x - 28, p.y - 36, 40, 40), false, Color(0.2, 1, 0.5, 0.7))
				c.draw_set_transform(p, 0, Vector2(1, -k if o.inv else k))
				c.draw_texture_rect(sp, Rect2(-20, -36, 40, 40), false)
				c.draw_set_transform(Vector2.ZERO)
			Sim.SAW:
				var p := scr(Sim.obj_pos(o, b))
				c.draw_set_transform(p, b * 4)
				c.draw_texture_rect(sw, Rect2(-28, -28, 56, 56), false)
				c.draw_set_transform(Vector2.ZERO)
			Sim.BALL:
				if rat:
					continue             # i pugni li disegna _draw_fists
				var p := scr(Sim.obj_pos(o, b))
				if p.x < v.x + 30 and p.x > -30 and (not boss_on() or p.x < boss_pos().x - 20):
					_shadow(Vector2(p.x, g + 1), 20, clampf(0.5 - (g - p.y) / 400.0, 0.08, 0.5))
					c.draw_set_transform(p, 0, Vector2.ONE)
					c.draw_texture_rect(Art.t("streak"), Rect2(66, -13, -76, 26), false, Color(1, 1, 1, 0.30))
					c.draw_set_transform(p, -b * 5, Vector2(0.95, 0.95))
					c.draw_texture_rect(Art.t("ball"), Rect2(-20, -20, 40, 40), false)
					c.draw_set_transform(Vector2.ZERO)
			Sim.PAD:
				var sq := 1.0 + (0.8 * exp(-(b - o.used_at) * 5) if o.used else pulse * 0.25)
				var p := scr(Vector2(o.x, o.y))
				_shadow(p + Vector2(0, 1), 24, 0.4)
				c.draw_set_transform(p, 0, Vector2(1, sq))
				c.draw_texture_rect(Art.t("pad"), Rect2(-24, -19, 48, 24), false)
				c.draw_set_transform(Vector2.ZERO)
			Sim.ORB, Sim.GORB:
				var k := 0.9 + pulse * 0.16
				if o.used:
					k = max(0.0, 1.0 - (b - o.used_at) * 3)
				if k <= 0.02:
					continue
				var p := scr(Vector2(o.x, o.y)) + Vector2(0, sin(b * PI + o.x) * 2.0)
				var bg := o.boss and o.t == Sim.ORB
				var z := k * (1.35 if o.boss else 1.0)
				if not o.used:
					c.draw_arc(p, 27 * z + 7 * (1.0 - fposmod(b, 1.0)), 0, TAU, 36, Color(1, 1, 1, 0.5 * fposmod(b, 1.0)), 2, true)
				c.draw_set_transform(p, b * (3.0 if bg else 0.0), Vector2(z, z))
				if bg:
					c.draw_texture_rect(Art.t("goldball"), Rect2(-20, -20, 40, 40), false)
				else:
					c.draw_texture_rect(Art.t("gorb" if o.t == Sim.GORB else "orb"), Rect2(-24, -24, 48, 48), false)
				c.draw_set_transform(Vector2.ZERO)
			Sim.EGG:
				if o.used and o.used_at > -50:
					continue
				var p := scr(Vector2(o.x, o.y)) + Vector2(0, sin(b * PI) * 3)
				var have: bool = Save.d.eggs.has(o.k)
				var in_spike: bool = o.k == "pixel"
				var al := (0.35 if have else 1.0) * (0.0 if in_spike else 1.0)
				c.draw_texture_rect(Art.t("glow"), Rect2(p - Vector2(34, 34), Vector2(68, 68)), false, Color(1, 0.8, 0.2, al * (0.3 + pulse * 0.3)))
				c.draw_texture_rect_region(Art.t("segreto"), Rect2(p - Vector2(15, 15), Vector2(30, 30)), Rect2(int(b * 5.0) % 12 * 112, 0, 112, 112), Color(1, 1, 1, al))
			Sim.ROPE:
				_rope(o, b, pulse, X)
			Sim.PORTAL:
				_portal(o, pulse, b, false)
	# checkpoint: bandierina del corner
	for cp in cps:
		var p := scr(Vector2(lv.x_at(cp.i * Sim.DT), cp.y - 0.5))
		if p.x > -20:
			c.draw_line(p, p - Vector2(0, 40), Color("0a2a14"), 4.5, true); c.draw_line(p, p - Vector2(0, 40), Color.WHITE, 2.2, true)
			var wv := sin(b * TAU) * 3
			c.draw_colored_polygon(PackedVector2Array([p - Vector2(0, 42), p + Vector2(24, -34 + wv), p - Vector2(0, 24)]), Color("0a2a14"))
			c.draw_colored_polygon(PackedVector2Array([p - Vector2(-1, 40), p + Vector2(21, -34 + wv), p - Vector2(-1, 27)]), Color("4fe07a"))
	if boss_on() and not rat:
		_draw_boss(b, pulse)
	if rat:
		_draw_fists(b)
	for q in shots:
		for m in 5:
			var tq := maxf(0.0, q.t - m * 0.035)
			var p: Vector2 = q.p.lerp(boss_pos(), tq) - Vector2(0, sin(tq * PI) * 50)
			if m > 0:
				c.draw_circle(p, 13.0 - m * 2.4, Color(1, 0.85, 0.3, 0.30), true, -1, true)
			else:
				c.draw_set_transform(p, q.t * 14)
				c.draw_texture_rect(Art.t("goldball"), Rect2(-20, -20, 40, 40), false)
				c.draw_set_transform(Vector2.ZERO)
	_draw_player(b)
	for q in range(j, lv.objs.size()):       # la meta' davanti dei portali copre Totti: ci passa dentro davvero
		var o := lv.objs[q]
		if o.x > right:
			break
		if o.t == Sim.PORTAL:
			_portal(o, pulse, b, true)
	for k in kicks:              # pallone lanciato (di fuoco se super)
		var p := scr(k.p)
		if k.fire:
			_flames(p, 1.3, 1.0)
		else:
			c.draw_texture_rect(Art.t("streak"), Rect2(p.x - 96, p.y - 15, 96, 30), false, Color(1, 0.95, 0.7, 0.75))
		c.draw_set_transform(p, dead_t + b * 20, Vector2(1.25, 1.25) if k.fire else Vector2.ONE)
		c.draw_texture_rect(Art.t("fireball" if k.fire else "goldball"), Rect2(-20, -20, 40, 40), false)
		c.draw_set_transform(Vector2.ZERO)
	_draw_parts()
	if flash > 0:
		c.draw_rect(Rect2(-40, -40, v.x + 80, v.y + 80), Color(flash_c.r, flash_c.g, flash_c.b, flash * 0.55))

## Portale: anello 3D diviso in due, dietro e davanti al giocatore.
func _portal(o, pulse: float, b: float, front: bool) -> void:
	var c := world
	var p := scr(Vector2(o.x, 2.6))
	if front:
		var tx := Art.t("portal_" + o.k)
		c.draw_set_transform(p, 0, Vector2(1.0 + pulse * 0.05, 1.0 + pulse * 0.015))
		c.draw_texture_rect_region(tx, Rect2(-32, -88, 64, 176), Rect2(192, 0, 192, 528))
		c.draw_set_transform(Vector2.ZERO)
		return
	_shadow(Vector2(p.x, gy() + 1), 34, 0.4)
	c.draw_set_transform(p, 0, Vector2(1.0 + pulse * 0.05, 1.0 + pulse * 0.015))
	c.draw_texture_rect_region(Art.t("portal_" + o.k), Rect2(-32, -88, 64, 176), Rect2(0, 0, 192, 528))
	c.draw_set_transform(Vector2.ZERO)
	var col := Art.por(o.k)
	for q in 7:                      # scintille risucchiate dentro
		var u := fposmod(b * 0.5 + q * 0.143, 1.0)
		var an := q * 2.4 + 0.5
		var pp := p + Vector2(cos(an) * 60, sin(an) * 92) * (1.0 - u)
		Art.bit(c, 6, Rect2(pp - Vector2(5, 5), Vector2(10, 10)), Color(col.r, col.g, col.b, sin(u * PI)))

func _rope(o, b: float, pulse: float, X: float) -> void:
	var c := world
	var on: bool = sim.rope == o and state != "dead"
	var tip := Vector2(X, sim.y + 0.55) if on else Sim.rope_end(o, b if not o.used or b < o.bm + 1.0 else o.bm + 1.0 + sin((b - o.bm - 1.0) * PI) * 0.25)
	var p0 := scr(Vector2(o.x, o.y))
	var p1 := scr(tip)
	var dr := (p1 - p0).normalized()
	var nr := Vector2(-dr.y, dr.x)
	c.draw_line(p0, p1, Color("2a1206"), 9, true)
	c.draw_line(p0, p1, Color("b97a38"), 6, true)
	c.draw_line(p0 - nr * 1.4, p1 - nr * 1.4, Color("e8b468"), 1.8, true)
	var n := int(p0.distance_to(p1) / 7.0)
	for m in n:
		var u := p0.lerp(p1, float(m) / n)
		c.draw_line(u + nr * 2.8 - dr * 2, u - nr * 2.8 + dr * 2, Color(0.35, 0.18, 0.06, 0.8), 1.3, true)
	c.draw_set_transform(p1, dr.angle() - PI / 2)
	c.draw_texture_rect(Art.t("ropeend"), Rect2(-14, -18, 28, 32), false)
	c.draw_set_transform(Vector2.ZERO)
	if not o.used:      # cerchio: tocca quando ci sei dentro
		c.draw_arc(p1, 22 + pulse * 5, 0, TAU, 32, Color(1, 0.9, 0.3, 0.7), 3, true)
	elif on:             # il cerchio si stringe: tocca quando diventa verde
		var near: float = clamp((X - sim.rope_x) / (o.x + o.a - sim.rope_x), 0.0, 1.2)
		c.draw_arc(scr(Vector2(X, sim.y)), 60 - 32 * minf(near, 1.0), 0, TAU, 40, Color("7dffa0") if near > 0.75 else Color(1, 0.9, 0.3, 0.8), 4, true)

func _draw_parts() -> void:
	var c := world
	for p in parts:
		var q := scr(p[0])
		var k: float = p[2] / p[3]
		var col: Color = p[5]
		if p[4] < 0:                 # polvere
			col.a *= k
			var z: float = 13.0 * p[6] * (1.9 - k)
			Art.bit(c, 0, Rect2(q - Vector2(z, z) / 2, Vector2(z, z)), col)
			continue
		col.a *= minf(1.0, k * 2)
		var sz: float = 17.0 * p[6] * (0.45 + 0.55 * k)
		c.draw_set_transform(q, p[1].x * 0.5 + (1.0 - k) * 5.0 if p[4] > 0 else 0.0)
		Art.bit(c, p[4], Rect2(-sz / 2, -sz / 2, sz, sz), col)
	c.draw_set_transform(Vector2.ZERO)

var _bs: StyleBoxTexture
func _block_style() -> StyleBoxTexture:
	if _bs == null:
		_bs = StyleBoxTexture.new()
		_bs.texture = Art.t("block%d" % theme)
		_bs.set_texture_margin_all(32)
		_bs.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_TILE_FIT
		_bs.axis_stretch_vertical = StyleBoxTexture.AXIS_STRETCH_MODE_TILE_FIT
	return _bs

func _flames(p: Vector2, k: float, back: float) -> void:
	var tm := Time.get_ticks_msec() / 1000.0
	for m in [[44.0, Color(0.85, 0.10, 0.08, 0.75)], [32.0, Color(1, 0.45, 0.08, 0.85)], [21.0, Color(1, 0.82, 0.2, 0.95)], [11.0, Color(1, 0.98, 0.82, 1)]]:
		for q in 7:
			var w := sin(tm * 26 + q * 2.1) * 3.0
			var off := Vector2(-q * 9.0 * back, w - q * (1.0 - back) * 7.0) * k
			var r: float = m[0] * k * (1.0 - q / 8.5)
			world.draw_texture_rect(Art.t("glow"), Rect2(p + off - Vector2(r, r), Vector2(r, r) * 2), false, m[1])

## Totti carica il tiro: disegno in grande dettaglio, la scena e' ingrandita.
func _draw_charge() -> void:
	var c := world
	var v := vs()
	var p := scr(Vector2(sim.px, sim.y))
	c.draw_rect(Rect2(-40, -40, v.x + 80, v.y + 80), Color(0.05, 0, 0.05, 0.6 * clampf(charge / 0.3, 0, 1) if not charge_done else 0.2))
	var e := clampf(charge / 1.65, 0, 1)
	var g := float(sim.grav)
	if not charge_done:
		c.draw_set_transform(p, charge * 0.9)
		c.draw_texture_rect(Art.t("rays"), Rect2(-130, -130, 260, 260), false, Color(1, 0.72, 0.2, 0.9 * e))
		c.draw_set_transform(Vector2.ZERO)
	var f := 4 if charge_done else 13
	var rot := (0.12 if charge_done else -0.42 * e + sin(charge * 60) * 0.03 * e) * g
	c.draw_set_transform(p + Vector2(-8 * e if not charge_done else 6.0, 0), rot, Vector2(1, g))
	Art.big(c, Art.t("big_" + skin.id), f, Rect2(-32, -42, 64, 64))
	c.draw_set_transform(Vector2.ZERO)
	if not charge_done:
		var bp := p + Vector2(24, 8 * g)
		if e > 0.3:
			_flames(bp, 0.35 + e * 0.75, 0.0)
		c.draw_set_transform(bp, charge * (4 + e * 40), Vector2(0.62, 0.62))
		c.draw_texture_rect(Art.t("fireball" if e > 0.55 else "ball"), Rect2(-20, -20, 40, 40), false)
		c.draw_set_transform(Vector2.ZERO)

## Scia: nastri di colore sfumati che seguono la corsa.
func _ribbon(ci: RID, cols: Array, al: float, hh: float) -> void:
	var n := hist.size()
	if n < 3 or cols.is_empty():
		return
	var tm := beat_now()
	for m in cols.size():
		var pts := PackedVector2Array()
		var cl := PackedColorArray()
		var ix := PackedInt32Array()
		var col := Color(cols[m])
		for q in n:
			var u := float(q) / (n - 1)
			var w := hh * (0.25 + 0.75 * u)
			var o := scr(hist[q]) + Vector2(-7, sin(q * 0.7 - tm * 8.0) * 2.4 * (1.0 - u))
			var d := hist[mini(q + 1, n - 1)] - hist[maxi(q - 1, 0)]
			var nr := (Vector2(d.y, d.x).normalized() * 0.55 + Vector2(0, 0.45)) if d.x > 0.001 else Vector2(0, 1)      # y dello schermo e' capovolta
			for e in 2:
				pts.append(o + nr * (float(m + e) / cols.size() - 0.5) * w)
				cl.append(Color(col.r, col.g, col.b, al * pow(u, 1.5)))
			if q < n - 1:
				ix.append_array([q * 2, q * 2 + 1, q * 2 + 2, q * 2 + 1, q * 2 + 3, q * 2 + 2])
		RenderingServer.canvas_item_add_triangle_array(ci, ix, pts, cl)

func _draw_player(b: float) -> void:
	var c := world
	if state == "charge":
		_draw_charge()
		return
	if state != "dead":
		_ribbon(c.get_canvas_item(), trail.col, 0.72, 27.0)
	var tx := Art.t("totti_" + skin.id)
	var f := 0
	var p := scr(Vector2(sim.px if state != "play" else _vx(), sim.y))
	var rot := 0.0
	var s := Vector2.ONE
	# ombra a terra
	var wp := dp if state == "dead" else Vector2(sim.px, sim.y)
	if sim.grav > 0 or state == "dead":
		var fl := _floor(wp.x, wp.y - 0.45)
		if fl > -9:
			var dist := maxf(0.0, wp.y - 0.5 - fl)
			_shadow(Vector2(scr(wp).x, gy() - fl * TS + 1), maxf(8.0, 21.0 - dist * 1.6), clampf(0.62 - dist * 0.08, 0.08, 0.62))
	if state == "dead":
		f = 22 if dp.y < 0.6 and absf(dv.y) < 3 and dead_t > 0.12 else 20 + int(dead_t * 14) % 2
		p = scr(dp)
		if f != 22:
			rot = dead_t * 13
		else:
			for q in 4:      # stelline che girano
				var an := dead_t * 6 + q * TAU / 4
				Art.bit(c, 1, Rect2(p + Vector2(cos(an) * 24 - 7, -30 + sin(an) * 7), Vector2(14, 14)), Color("ffe066"))
	elif state == "win":
		f = 24 + int(b * 2) % 4 if b > lv.win_beat + 1 else 12
		p.y -= absf(sin(b * PI)) * 14
	elif sim.ball:
		c.draw_set_transform(p, b * 5.5 * sim.grav, Vector2(0.86, 0.86))
		c.draw_texture_rect(Art.t("rollball"), Rect2(-24, -24, 48, 48), false)
		c.draw_set_transform(Vector2.ZERO)
		return
	elif sim.rope != null:
		f = 23
		var ang := clampf((sim.px - sim.rope.x) / 6.0, -0.5, 0.5)
		rot = -ang
		p.y += 10
	elif sim.fly:
		f = 16 + int(b * 6) % 4
		rot = clamp(-sim.vy * 0.09, -0.45, 0.45)
		c.draw_set_transform(p + Vector2(0, 11), rot)
		c.draw_texture_rect(Art.t("spoon"), Rect2(-44, -16, 88, 32), false)
		p.y -= 5
	elif sim.grounded:
		f = int(fposmod(b * 6.0, 12.0))
		if land_t < 0.16:
			var u := land_t / 0.16
			s = Vector2(1.0 + 0.2 * (1.0 - u), 1.0 - 0.22 * (1.0 - u))
	else:
		var vy: float = sim.vy * sim.grav
		f = 12 if vy > 6 else (13 if vy > 0 else (14 if vy > -7 else 15))
		s = Vector2(0.95, 1.07) if absf(vy) > 5 else Vector2.ONE
		match anim.id:
			"std": rot = clamp(-sim.vy * 0.02, -0.25, 0.25) * sim.grav
			"flip": rot = min(spin, 1.0) * TAU * sim.grav
			"spoon": rot = -sin(min(spin, 1.0) * PI) * 1.1 * sim.grav
			"twist": s.x = cos(min(spin, 1.0) * TAU) * 0.96
	if skin.id == "cubo" and state in ["play", "pause"]:      # il cubo rotola in aria e atterra sempre dritto
		s = Vector2.ONE
		if sim.grounded or sim.fly or sim.rope != null:
			cube_a = lerpf(cube_a, roundf(cube_a / TAU) * TAU, 0.35)
		else:
			cube_a += clampf(b - cube_b, 0.0, 0.2) * TAU * sim.grav
		rot = cube_a if not sim.fly else rot
		if sim.grounded:
			f = 0
		cube_b = b
	elif skin.id == "fantasma" and state == "play" and not sim.fly:      # il fantasma galleggia
		p.y -= (3.0 + 2.5 * sin(b * PI)) * sim.grav
	elif skin.id == "vulcano" and state == "play" and Engine.get_frames_drawn() % 5 == 0:
		_emit(Vector2(sim.px - 0.3, sim.y + 0.5 * sim.grav), 1, 6, [Color("ff7a1a"), Color("ffd24a")][randi() % 2], 1.6)
	if absf(s.x) < 0.08:
		s.x = 0.08
	var gv: float = sim.grav if state in ["play", "pause"] else 1
	p.y += 16.0 * (1.0 - s.y) * gv           # si schiaccia sui piedi, non sul centro
	s.y *= gv
	if sim.spider and state == "play":
		var zt := b - sim.jump_beat      # filo dello scatto
		if zt < 0.3:
			var q0 := scr(Vector2(sim.px, sim.jump_from))
			c.draw_line(q0, p, Color(0.72, 0.94, 0.24, 1.0 - zt / 0.3), 12 * (1.0 - zt / 0.3) + 1, true)
			c.draw_line(q0, p, Color(1, 1, 1, 1.0 - zt / 0.3), 3.5, true)
		var sg := float(sim.grav)
		for q in 4:                     # zampe meccaniche
			for side in [-1, 1]:
				var lift := maxf(0.0, sin(b * TAU + q * 1.7 + side)) * 5.0
				var k0 := p + Vector2(side * 3, (2 + q * 1.5) * sg)
				var k1 := p + Vector2(side * (13 + q * 3), (-10 + q * 4) * sg - lift * sg)
				var k2 := p + Vector2(side * (17 + q * 4), 15 * sg - lift * sg)
				for w in [[5.6, Color("14081f")], [3.2, Color("7a2ac8")], [1.2, Color("d8a0ff")]]:
					c.draw_line(k0, k1, w[1], w[0], true); c.draw_line(k1, k2, w[1], w[0] * 0.85, true)
				c.draw_circle(k1, 3.4, Color("14081f"), true, -1, true); c.draw_circle(k1, 2.2, Color("b8f03c"), true, -1, true)
	c.draw_set_transform(p, rot, s)
	Art.guy(c, tx, f)
	c.draw_set_transform(Vector2.ZERO)
	# conto alla rovescia dopo un checkpoint
	if state == "play" and sim.beat - b > 0.1 and not cps.is_empty():
		Art.txt(c, p + Vector2(-60, -48), str(int(ceil(sim.beat - b))), 34, Color("4fe07a"), HORIZONTAL_ALIGNMENT_CENTER, 120, 9)

## Luce sommata: portali, sfere, lava, anelli d'urto, fuoco, linee di velocita'.
func _draw_glow() -> void:
	if Save.d.lowfx or state == "intro":
		return
	var o := glow
	var gl := Art.t("glow")
	var b := beat_now()
	var pulse := exp(-4.0 * fposmod(b, 1.0))
	var v := vs()
	var X := _vx()
	var g := gy()
	var acc := Color(Art.ACC[theme])
	# filo di luce sul terreno e bordo dei blocchi, a tempo
	o.draw_texture_rect(gl, Rect2(-60, g - 11 - pulse * 5, v.x + 120, 22 + pulse * 10), false, Color(acc.r, acc.g, acc.b, 0.10 + 0.22 * pulse))
	for p in lv.pits:
		var s0 := scr(Vector2(p.x, 0)).x
		var s1 := scr(Vector2(p.y, 0)).x
		if s1 < -20 or s0 > v.x + 20:
			continue
		var pc := Color(PIT[theme])
		o.draw_texture_rect(gl, Rect2(s0 - 34, g - 46, s1 - s0 + 68, 130), false, Color(pc.r, pc.g, pc.b, 0.34 + 0.22 * pulse))
	var j := sim.lo
	while j < lv.objs.size() and lv.objs[j].x < X + v.x / TS:
		var q := lv.objs[j]
		j += 1
		if q.seen_gone:
			continue
		if q.t == Sim.BLOCK:
			var r := scr(Vector2(q.x, q.y + q.h))
			o.draw_texture_rect(gl, Rect2(r.x - 8, r.y - 5, q.w * TS + 16, 12), false, Color(acc.r, acc.g, acc.b, 0.12 + 0.5 * pulse))
		elif q.t in [Sim.ORB, Sim.GORB, Sim.PAD, Sim.PORTAL] and not (q.used and q.t != Sim.PORTAL):
			var col := Color("ffc93c")
			if q.t == Sim.GORB: col = Color("3cb4ff")
			if q.t == Sim.PORTAL: col = Art.por(q.k)
			var p := scr(Vector2(q.x, q.y if q.t != Sim.PORTAL else 2.6))
			if q.t == Sim.PORTAL:
				col.a = 0.34 + pulse * 0.22
				o.draw_texture_rect(gl, Rect2(p.x - 92, p.y - 128, 184, 256), false, col)
				col.a = 0.24
				o.draw_texture_rect(Art.t("beam"), Rect2(p.x - 46, p.y + 20, 92, -260), false, col)
			else:
				col.a = 0.42 + pulse * 0.3
				var r := 92.0 + pulse * 24
				o.draw_texture_rect(gl, Rect2(p - Vector2(r, r) / 2, Vector2(r, r)), false, col)
				o.draw_set_transform(p, b * 0.8 + q.x, Vector2.ONE)
				o.draw_texture_rect(Art.t("flare"), Rect2(-26, -26, 52, 52), false, Color(1, 1, 1, 0.5 + 0.4 * pulse))
				o.draw_set_transform(Vector2.ZERO)
	if state != "dead":
		var p := scr(Vector2(X, sim.y))
		var c := Color(trail.col[0]) if not trail.col.is_empty() else Color("ffd27a")
		c.a = 0.10 + pulse * 0.10
		o.draw_texture_rect(gl, Rect2(p - Vector2(56, 56), Vector2(112, 112)), false, c)
		if state == "play":
			_ribbon(o.get_canvas_item(), trail.col, 0.22, 50.0)
			var spd := (lv.x_at(maxf(b, 0.0) + 0.1) - lv.x_at(maxf(b, 0.0))) * 10.0      # linee di velocita'
			if spd > 5.4:
				var n := int((spd - 5.0) * 9.0)
				for q in mini(n, 22):
					var u := fposmod(q * 0.618 - b * (0.9 + 0.13 * (q % 5)), 1.0)
					o.draw_texture_rect(Art.t("streak"), Rect2(u * (v.x + 200) + 0, fposmod(q * 97.0, g - 20) + 6, -120, 2.4), false, Color(1, 1, 1, 0.30))
	for k in kicks:
		var p := scr(k.p)
		var r := 130.0 if k.fire else 80.0
		o.draw_texture_rect(gl, Rect2(p - Vector2(r, r) / 2, Vector2(r, r)), false, Color(1, 0.55, 0.15, 0.8) if k.fire else Color(1, 0.85, 0.3, 0.6))
	for q in rings:
		var u: float = q[1] / q[2]
		var r: float = q[3] * (1.0 - pow(1.0 - u, 2.6))
		var col: Color = q[4]
		col.a = 0.95 * pow(1.0 - u, 1.3)
		var p := scr(q[0])
		o.draw_texture_rect(Art.t("ring"), Rect2(p - Vector2(r, r), Vector2(r, r) * 2), false, col)
		if u < 0.35:
			col.a = 0.32 * (1.0 - u / 0.35)
			o.draw_texture_rect(gl, Rect2(p - Vector2(r, r) * 1.3, Vector2(r, r) * 2.6), false, col)
	if rat and boss_on() and boss_hit < 0.5:
		var p := boss_pos()
		o.draw_texture_rect(gl, Rect2(p - Vector2(220, 200), Vector2(440, 400)), false, Color(1, 0.7, 0.3, 0.5 * (1.0 - boss_hit / 0.5)))
