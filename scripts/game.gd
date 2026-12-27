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
var bar_fill: ColorRect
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
	add_child(bdrop)
	world.draw.connect(_draw_world)
	add_child(world)
	var m := CanvasItemMaterial.new()
	m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	glow.material = m
	glow.draw.connect(_draw_glow)
	add_child(glow)
	hud.layer = 10
	add_child(hud)
	hudc.set_anchors_preset(Control.PRESET_FULL_RECT)
	hudc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(hudc)
	_make_hud()
	get_viewport().size_changed.connect(_layout)
	if mode in ["level", "practice"]:
		for q in 2:
			var b := UI.button(hudc, "x1", Rect2(0, 0, 92, 46), func(): pass, 10, q == 1)
			b.icon = Art.t("fireball" if q == 1 else "ball")
			b.button_down.connect(use_super if q == 1 else use_ball)
			pw_btns.append(b)
		_pw_show()
	_layout()
	restart(true)
	if info.has("cine") and mode in ["level", "practice"] and not bot:
		_start_intro()

func vs() -> Vector2:
	return get_viewport().get_visible_rect().size

func gy() -> float:
	return vs().y - 70.0

# ------------------------------------------------------------ HUD
var bar_bg: ColorRect
var pause_b: Button
func _make_hud() -> void:
	bar_bg = ColorRect.new()
	bar_bg.color = Color(0.08, 0.01, 0.06, 0.8)
	bar_bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hudc.add_child(bar_bg)
	bar_fill = ColorRect.new()
	bar_fill.color = Color("f7b41c")
	bar_fill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hudc.add_child(bar_fill)
	pct_l = UI.label(hudc, "0%", Rect2(0, 0, 90, 16), 8, "ffffff", HORIZONTAL_ALIGNMENT_LEFT, true)
	joke_l = UI.label(hudc, "", Rect2(0, 0, 600, 60), 12, "ffe066", HORIZONTAL_ALIGNMENT_CENTER, true, true)
	info_l = UI.label(hudc, "", Rect2(0, 0, 600, 24), 18, "ffffff")
	boss_l = UI.label(hudc, "", Rect2(0, 0, 300, 16), 8, "ff5a4a", HORIZONTAL_ALIGNMENT_CENTER, true)
	pause_b = UI.button(hudc, "II", Rect2(0, 0, 40, 34), pause, 10)
	if mode == "practice":
		cp_btns = [UI.button(hudc, "SALVA", Rect2(0, 0, 70, 40), add_cp, 8, true), UI.button(hudc, "TOGLI", Rect2(0, 0, 70, 40), del_cp, 8)]

func _layout() -> void:
	var v := vs()
	var w := v.x * 0.42
	bar_bg.position = Vector2((v.x - w) / 2 - 2, 8); bar_bg.size = Vector2(w + 4, 10)
	bar_fill.position = Vector2((v.x - w) / 2, 10)
	pct_l.position = Vector2((v.x + w) / 2 + 8, 5)
	joke_l.size.x = v.x - 40; joke_l.position = Vector2(20, 84)
	info_l.size.x = v.x - 120; info_l.position = Vector2(60, 24)
	boss_l.position = Vector2((v.x - 300) / 2, v.y - 40 if rat else 50.0)
	pause_b.position = Vector2(v.x - 64 - UI.inset(v.x), 6)
	for q in cp_btns.size():
		cp_btns[q].position = Vector2(v.x / 2 - 74 + q * 78, v.y - 46)
	for q in pw_btns.size():
		pw_btns[q].position = Vector2(22 + UI.inset(v.x) + q * 100, v.y - 52)
	bdrop.ground_y = gy()

func set_bar(f: float) -> void:
	bar_fill.size = Vector2(vs().x * 0.42 * clamp(f, 0.0, 1.0), 6)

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
	hist.clear(); parts.clear(); shots.clear()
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
	bdrop.queue_redraw()
	world.queue_redraw()
	glow.queue_redraw()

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
	if hist.size() > 16:
		hist.pop_front()
	land_t += dt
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
			spin = 0.0
			Save.d.jumps += 1
			Snd.play("jump", 1.0 if e == "jump" else 1.35)
			_emit(p + Vector2(0, -0.45 * sim.grav), 5, part.i, Color.WHITE, 2.6)
		"land":
			land_t = 0.0
			_emit(p + Vector2(0, -0.45 * sim.grav), 3, 0, Color(1, 1, 1, 0.8), 1.8)
		"pad":
			spin = 0.0
			Snd.play("pad"); _emit(p, 10, 6, Color("ffd93c"), 5.0)
		"orb", "gorb":
			spin = 0.0
			Save.d.jumps += 1
			Snd.play("orb", 1.0 if e == "orb" else 0.75); _emit(p, 10, 6, Color("ffd93c") if e == "orb" else Color("3cb4ff"), 5.0)
		"kick":
			spin = 0.0
			Snd.play("kick"); _emit(p, 10, 6, Color("ffd93c"), 6.0)
			shots.append({p = scr(p), t = 0.0})
		"grab":
			spin = 0.0
			Snd.play("orb", 0.6); _emit(p, 6, 0, Color("d9a441"), 3.0)
		"roll":
			Snd.play("jump", 0.7); _emit(p, 4, part.i, Color.WHITE, 2.6); Save.d.jumps += 1
		"zip":
			Snd.play("orb", 1.7); Save.d.jumps += 1
			_emit(p, 8, 6, Color("b45aff"), 4.0)
			_emit(Vector2(sim.px, sim.jump_from), 5, 0, Color("b8f03c"), 3.0)
			hist.clear()
		"die": _die()
		"win": _win()
	if e.begins_with("egg:"):
		found_egg(e.substr(4))
	if e.begins_with("portal:"):
		Snd.play("portal")
		var k := e.substr(7)
		flash_c = {"grav": Color("ffd93c"), "norm": Color("3c9bff"), "fly": Color("ff9f1c"), "run": Color("4fe07a"), "dt": Color("ff4fc3"), "dj": Color("58f08a"), "fast": Color("ff5a2a"), "ball": Color("ff5a5a"), "spider": Color("b45aff")}.get(k, Color.WHITE)
		flash = 0.35
		_emit(p, 14, 1, flash_c, 6.0)

## Segreto trovato: la skin si sblocca subito, anche se poi si muore.
func found_egg(id: String) -> void:
	var fresh: bool = not Save.d.eggs.has(id)
	var p := Vector2(sim.px, sim.y)
	for q in 3:
		_emit(p, 12, [1, 6, part.i][q], [Color("ffd93c"), Color.WHITE, Color("ff9f1c")][q], 7.0)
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
	box.position = Vector2(vs().x / 2 - 150, -80)
	hud.add_child(box)
	UI.panel(box, Rect2(0, 0, 300, 62)).mouse_filter = Control.MOUSE_FILTER_IGNORE
	var pic := Control.new()
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(pic)
	pic.draw.connect(func(): pic.draw_texture_rect_region(Art.t("big_" + id), Rect2(8, 3, 56, 56), Rect2(0, 0, 144, 144)))
	UI.label(box, "SEGRETO TROVATO! NUOVA SKIN:", Rect2(66, 10, 226, 16), 7, "ffffff", HORIZONTAL_ALIGNMENT_CENTER, true)
	UI.label(box, nm, Rect2(66, 28, 226, 24), 13, "ffe066", HORIZONTAL_ALIGNMENT_CENTER, true)
	var tw := box.create_tween()
	tw.tween_property(box, "position:y", 46.0, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(2.6)
	tw.tween_property(box, "position:y", -90.0, 0.3)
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
	shake = 1.0
	dp = Vector2(sim.px, sim.y)
	dv = Vector2(randf_range(-3, 2), 11)
	_emit(dp, 26, part.i, Color.WHITE, 9.0)
	_emit(dp, 14, 0, Color("f7b41c"), 7.0)
	_emit(dp, 14, 0, Color("c81e33"), 7.0)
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
	create_tween().tween_property(joke_l, "modulate:a", 1.0, 0.12)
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
	flash = 0.6; flash_c = Color.WHITE
	for q in 6:
		_emit(Vector2(sim.px + randf_range(-6, 10), randf_range(2, 7)), 14, [1, 0, part.i][q % 3], [Color("f7b41c"), Color("c81e33"), Color.WHITE][q % 3], 7.0)
	var unlocked := []
	if mode in ["level", "practice"]:
		Save.report(info.id, 100, mode == "practice")
	unlocked = Save.new_unlocks()
	Save.save_all()
	pause_b.visible = false
	set_bar(1.0); pct_l.text = "100%"
	joke_l.text = "GOOOOL!"
	await get_tree().create_timer(1.7).timeout
	if state != "win":
		return
	joke_l.text = ""
	var ti: String = {"drill": "BRAVO!", "practice": "PRATICA COMPLETATA!"}.get(mode, "LIVELLO COMPLETATO!")
	var sub: String = "Tentativi: %d" % attempt
	var extra: String = Jokes.pick(Jokes.WIN) if mode != "drill" else "Sei pronto pe' la partita vera."
	if not unlocked.is_empty():
		extra = "SBLOCCATO: " + ", ".join(unlocked)
		Snd.play("unlock")
	if mode == "level":
		extra += "\n" + Jokes.pick(Jokes.FACTS)
	if Demo.on and mode == "level" and Demo.next(idx) < 0:
		ti = "DEMO FINITA!"
		sub = "Il gioco completo esce il 30 dicembre su itch.io"
		extra = "10 livelli, due boss, er ragno, le corde, la sopravvivenza..."
	_end_panel(ti, sub, extra, true)

func _end_panel(title: String, sub: String, extra: String, won: bool) -> void:
	_clear_overlay()
	overlay = Control.new()
	overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	hud.add_child(overlay)
	var v := vs()
	var x := (v.x - 440) / 2
	var y := (v.y - 210) / 2
	UI.panel(overlay, Rect2(x, y, 440, 210))
	UI.label(overlay, title, Rect2(x + 10, y + 14, 420, 24), 16, "ffd257", HORIZONTAL_ALIGNMENT_CENTER, true)
	UI.label(overlay, sub, Rect2(x + 10, y + 44, 420, 22), 18, "ffffff")
	UI.label(overlay, extra, Rect2(x + 20, y + 70, 400, 70), 16, "fff3d0", HORIZONTAL_ALIGNMENT_CENTER, false, true)
	UI.button(overlay, "RIGIOCA", Rect2(x + 20, y + 152, 124, 42), _replay)
	if won and mode == "level" and Demo.on:
		if Demo.next(idx) > 0:
			UI.button(overlay, "PROSSIMO", Rect2(x + 158, y + 152, 124, 42), func(): main.play("level", Demo.next(idx)), 10, true)
	elif won and mode == "level" and idx < 9:
		UI.button(overlay, "PROSSIMO", Rect2(x + 158, y + 152, 124, 42), func(): main.play("level", idx + 1), 10, true)
	UI.button(overlay, "MENU", Rect2(x + 296, y + 152, 124, 42), leave)
	overlay.scale = Vector2(0.9, 0.9); overlay.pivot_offset = v / 2
	create_tween().tween_property(overlay, "scale", Vector2.ONE, 0.2).set_trans(Tween.TRANS_BACK)

func _clear_overlay() -> void:
	if overlay:
		overlay.queue_free()
		overlay = null

func _replay() -> void:
	_clear_overlay()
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
	r.color = Color(0, 0, 0, 0.5)
	r.set_anchors_preset(Control.PRESET_FULL_RECT)
	overlay.add_child(r)
	var x := (v.x - 300) / 2
	var y := (v.y - 230) / 2
	UI.panel(overlay, Rect2(x, y, 300, 230))
	UI.label(overlay, "INTERVALLO", Rect2(x, y + 14, 300, 24), 16, "ffd257", HORIZONTAL_ALIGNMENT_CENTER, true)
	UI.label(overlay, info.name, Rect2(x, y + 38, 300, 20), 16)
	UI.button(overlay, "RIPRENDI", Rect2(x + 50, y + 64, 200, 44), resume, 12, true)
	UI.button(overlay, "DA CAPO", Rect2(x + 50, y + 114, 200, 44), _replay)
	UI.button(overlay, "ESCI", Rect2(x + 50, y + 164, 200, 44), leave)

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
		if parts.size() > 140:
			return
		var a := randf() * TAU
		var l := randf_range(0.3, 0.85)
		parts.append([p, Vector2(cos(a), sin(a)) * sp * randf_range(0.3, 1.0) + Vector2(0, sp * 0.3), l, l, ix, col, randf_range(0.5, 1.1)])

func _fx(dt: float) -> void:
	_fly_kicks(dt)
	var k := parts.size() - 1
	while k >= 0:
		var p: Array = parts[k]
		p[2] -= dt
		if p[2] <= 0:
			parts.remove_at(k)
		else:
			p[1].y -= 14 * dt
			p[0] += p[1] * dt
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
			shake = 0.6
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
	# x0,x1 in pixel schermo; allineato al mondo
	if x1 <= x0:
		return
	var off := fposmod(_vx() * TS - ox() + x0, 64.0)
	var x := x0
	while x < x1:
		var w: float = min(64.0 - off, x1 - x)
		if up:
			world.draw_texture_rect_region(tex, Rect2(x, y, w, 128), Rect2(off, 0, w, 128))
		else:
			world.draw_set_transform(Vector2(0, y), 0, Vector2(1, -1))
			world.draw_texture_rect_region(tex, Rect2(x, 0, w, 128), Rect2(off, 0, w, 128))
			world.draw_set_transform(Vector2.ZERO)
		x += w
		off = 0.0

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
	c.draw_texture(Art.t("bigrat%d" % ph), Vector2(-182, -134), Color(0.86, 0.84, 0.9) if hit <= 0 else Color(1.5, 0.9, 0.9))
	c.draw_set_transform(Vector2.ZERO)
	if ph != 1:                  # occhi che brillano
		for x in [-42, 42]:
			c.draw_texture_rect(Art.t("glow"), Rect2(p + off + Vector2(x - 36, -72), Vector2(72, 72)), false, Color(1, 0.25, 0.1, 0.35 + pulse * 0.3))
	for f in fists:              # braccia pelose
		var a: Vector2 = f[1] + off
		var e: Vector2 = f[0] + off
		var mid := (a + e) / 2 + Vector2(signf(a.x - p.x) * 34, 26)
		for q in 11:
			var u := q / 10.0
			var w := a.lerp(mid, u).lerp(mid.lerp(e, u), u)
			var z := 1.5 - 0.55 * u
			c.draw_texture_rect(Art.t("ratarm"), Rect2(w - Vector2(20, 20) * z, Vector2(40, 40) * z), false, Color(0.8, 0.8, 0.86))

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
			c.draw_circle(Vector2.ZERO, 25, Color(1, 0.2, 0.1, 0.28 + 0.2 * k))
			c.draw_arc(Vector2.ZERO, 25, 0, TAU, 24, Color(1, 0.35, 0.2, 0.9), 4)
			c.draw_set_transform(Vector2.ZERO)
	if not boss_on() or boss_dead > 0:
		return
	for f in fists:
		c.draw_texture(Art.t("fist"), f[0] + Vector2(-34, -32))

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
	c.draw_texture(Art.t(("rat%d" if rat else "boss%d") % ph), Vector2(-88, -94) if rat else Vector2(-82, -82))
	c.draw_set_transform(Vector2.ZERO)

# ------------------------------------------------------------ cinematica: er topo esce dalla fogna
func snack() -> Vector2:          # er suppli' caduto ar topo: toccalo!
	return Vector2(vs().x - 44 - UI.inset(vs().x), gy() - 14)

func _start_intro() -> void:
	state = "intro"; intro_t = 0.0; intro_n = 0
	hudc.visible = false
	Snd.stop()
	skip_b = UI.button(hud, "SALTA >>", Rect2(vs().x - 124 - UI.inset(vs().x), 10, 104, 34), _end_intro, 9)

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
	var w := Art.title.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x + 24
	for q in 2:
		var e := 3.0 if q == 0 else 0.0
		var col := Color("1a0510") if q == 0 else Color.WHITE
		c.draw_rect(Rect2(p.x - w / 2 - e, p.y - e, w + e * 2, 30 + e * 2), col)
		c.draw_colored_polygon(PackedVector2Array([Vector2(tip.x - 10 - e, p.y + 29), Vector2(tip.x + 10 + e, p.y + 29), tip + Vector2(0, e * 1.6)]), col)
	c.draw_string(Art.title, Vector2(p.x - w / 2 + 12, p.y + 20), s.left(n), HORIZONTAL_ALIGNMENT_LEFT, -1, 10, Color("a3172b"))

func _draw_intro() -> void:
	var c := world
	var v := vs()
	var g := gy()
	var T := intro_t
	c.position = Vector2(randf_range(-1, 1), randf_range(-1, 1)) * shake * 7 if Save.d.shake and shake > 0 else Vector2.ZERO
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
			for q in 11:
				var u2 := q / 10.0
				var w := a.lerp((a + e) / 2 + Vector2(sd * 34, 0), u2).lerp(((a + e) / 2 + Vector2(sd * 34, 0)).lerp(e, u2), u2)
				var z := 1.5 - 0.55 * u2
				c.draw_texture_rect(Art.t("ratarm"), Rect2(w - Vector2(20, 20) * z, Vector2(40, 40) * z), false)
		c.draw_texture(Art.t("bigrat%d" % (2 if (talk and int(T * 9) % 2 == 0) or T < 4.1 else 0)), p + Vector2(-182, -134))
		for x2 in [-42, 42]:
			c.draw_texture_rect(Art.t("glow"), Rect2(p + Vector2(x2 - 44, -80), Vector2(88, 88)), false, Color(1, 0.25, 0.1, 0.5))
	elif T > 1.3:                # due occhi enormi nel buio
		var o := clampf((T - 1.3) / 0.3, 0, 1) * (0.1 if fposmod(T, 0.9) < 0.07 else 1.0)
		for x2 in [-42, 42]:
			var e := Vector2(hx + x2, g - 130 + 4 * sin(T * 3))
			c.draw_texture_rect(Art.t("glow"), Rect2(e - Vector2(60, 60), Vector2(120, 120)), false, Color(1, 0.15, 0.05, 0.7 * o))
			c.draw_set_transform(e, 0, Vector2(1, o))
			c.draw_circle(Vector2.ZERO, 18, Color("8a1010")); c.draw_circle(Vector2.ZERO, 15, Color("ff3a1a")); c.draw_circle(Vector2.ZERO, 10, Color("ffb02a"))
			c.draw_rect(Rect2(-2.5, -9, 5, 18), Color("0c070f"))
			c.draw_set_transform(Vector2.ZERO)
	_ground(-20, v.x + 20, Art.t("ground9"), true, g)
	if T > 3.65:
		for sd in [-1, 1]:
			c.draw_texture(Art.t("fist"), Vector2(hx + sd * 172 - 34, lerpf(g - 262, g - 44, minf(1.0, (T - 3.65) / 0.18))))
	if not snack_got:
		var sk := snack() + Vector2(0, -absf(sin(T * 6)) * 3)
		c.draw_texture_rect(Art.t("glow"), Rect2(sk - Vector2(24, 24), Vector2(48, 48)), false, Color(1, 0.7, 0.2, 0.25 + 0.2 * sin(T * 6)))
		c.draw_texture_rect_region(Art.t("totti_suppli"), Rect2(sk - Vector2(20, 22), Vector2(38, 38)), Rect2(0, 0, 48, 48))
	# Totti arriva di corsa e si ferma
	var x := lerpf(-40, minf(ox(), hx - 230), clampf(T / 1.0, 0, 1))
	var f := int(T * 14) % 6 if T < 1.0 else (6 if T > 3.2 and T < 3.6 else 14)
	var y := g - 16.0 - (26.0 * sin(clampf((T - 3.2) / 0.4, 0, 1) * PI) if T > 3.2 else 0.0)
	c.draw_set_transform(Vector2(x, y), 0, Vector2(1.5, 1.5))
	if T < 1.0 or f == 6:
		c.draw_texture_rect_region(Art.t("totti_" + skin.id), Rect2(-24, -36, 48, 48), Rect2(f * 48, 0, 48, 48))
	else:
		c.draw_texture_rect_region(Art.t("big_" + skin.id), Rect2(-24, -36, 48, 48), Rect2(5 * 144, 0, 144, 144))
	c.draw_set_transform(Vector2.ZERO)
	if T > 1.2 and T < 2.9:
		_talk(Vector2(maxf(x + 40, 150), g - 130), "MA CHE E' STA PUZZA?", (T - 1.2) * 26, Vector2(x + 14, g - 66))
	if T > 4.2 and T < 5.7:
		_talk(Vector2(hx, 34), "SQUIT! QUA SOTTO COMANNO IO!", (T - 4.2) * 30, Vector2(hx + 4, 80))
	var pt := Art.t("parts")
	for p in parts:
		var s := scr(p[0])
		var sz: float = 16.0 * p[6]
		c.draw_texture_rect_region(pt, Rect2(s - Vector2(sz, sz) / 2, Vector2(sz, sz)), Rect2(p[4] * 12, 0, 12, 12), p[5])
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
			var fz: int = [26, 9][q]
			c.draw_string_outline(Art.title, Vector2(-300, [0, 17][q]), tx, HORIZONTAL_ALIGNMENT_CENTER, 600, fz, 8, Color("1a0510"))
			c.draw_string(Art.title, Vector2(-300, [0, 17][q]), tx, HORIZONTAL_ALIGNMENT_CENTER, 600, fz, [Color("7cc4f0"), Color.WHITE][q])
		c.draw_set_transform(Vector2.ZERO)
	if flash > 0:
		c.draw_rect(Rect2(-20, -20, v.x + 40, v.y + 40), Color(flash_c.r, flash_c.g, flash_c.b, flash * 0.6))

func _draw_world() -> void:
	var c := world
	if state == "intro":
		_draw_intro()
		return
	var v := vs()
	if Save.d.shake and shake > 0:
		c.position = Vector2(randf_range(-1, 1), randf_range(-1, 1)) * shake * 7
	else:
		c.position = Vector2.ZERO
	glow.position = c.position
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
		_ground(a, min(s0, v.x + 20), gt, true, g)
		c.draw_rect(Rect2(s0, g + 6, s1 - s0, 80), Color(0.06, 0.0, 0.05, 0.92))
		c.draw_rect(Rect2(s0, g + 34 - pulse * 4, s1 - s0, 60), Color(0.9, 0.15, 0.1, 0.35 + pulse * 0.25) if theme != 9 else Color(0.45, 0.85, 0.15, 0.6 + pulse * 0.25))
		if p in lv.caves:        # passaggio sotterraneo
			var fy := g - Sim.CAVE_Y * TS
			c.draw_rect(Rect2(s0, g, s1 - s0, 80), Color(0.10, 0.03, 0.05))
			for q in range(int(s0 / 40) - 1, int(s1 / 40) + 1):
				var lx := s0 + fposmod(q * 73.0, maxf(1.0, s1 - s0))
				c.draw_rect(Rect2(lx, g + 12 + (q * 17) % 24, 12, 4), Color(0.22, 0.08, 0.08))
			c.draw_rect(Rect2(s0, fy, s1 - s0, 60), Color(0.30, 0.10, 0.07)); c.draw_rect(Rect2(s0, fy, s1 - s0, 3), Color(1, 0.45, 0.1, 0.6 + pulse * 0.4))
		c.draw_rect(Rect2(s0, g, 3, 80), acc.darkened(0.4)); c.draw_rect(Rect2(s1 - 3, g, 3, 80), acc.darkened(0.4))
		a = s1
	_ground(max(a, -20.0), v.x + 20, gt, true, g)
	c.draw_rect(Rect2(-20, g - 1, v.x + 40, 1 + pulse * 2), Color(acc.r, acc.g, acc.b, 0.35 * pulse))
	for z in lv.zones:
		if z.y < left or z.x > right:
			continue
		_ground(max(scr(Vector2(z.x, 0)).x, -20.0), min(scr(Vector2(z.y, 0)).x, v.x + 20), gt, false, g - z.z * TS)
	# arrivo
	if lv.win_beat < 1e8:
		var gx := scr(Vector2(lv.x_at(lv.win_beat) + 5.0, 0))
		if gx.x < v.x + 200:
			c.draw_texture_rect(Art.t("goal"), Rect2(gx.x - 20, g - 170, 172, 172), false)
			if state == "win":
				var k: float = clamp((b - lv.win_beat) * 0.9, 0.0, 1.0)
				var from := scr(Vector2(sim.px + 1, 0.5))
				var bp := from.lerp(Vector2(gx.x + 60, g - 60), k) - Vector2(0, sin(k * PI) * 70)
				c.draw_set_transform(bp, b * 8)
				c.draw_texture(Art.t("ball"), Vector2(-16, -16))
				c.draw_set_transform(Vector2.ZERO)
	# scritta tentativo
	if mode in ["level", "practice"] and X < 26 and state == "play":
		var tp := scr(Vector2(7, 5.4))
		var s := "TENTATIVO %d" % attempt
		c.draw_string_outline(Art.title, tp, s, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, 6, Color("1a0510"))
		c.draw_string(Art.title, tp, s, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("ffe066"))
		info_l.text = ""
	# oggetti
	var j := sim.lo
	while j > 0 and lv.objs[j - 1].x + lv.objs[j - 1].w > left:
		j -= 1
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
				c.draw_style_box(bt, r)
				c.draw_rect(Rect2(r.position.x + 2, r.position.y + 1, r.size.x - 4, 2), Color(acc.r, acc.g, acc.b, pulse * 0.8))
			Sim.SPIKE:
				var p := scr(Vector2(o.x, o.y))
				var k := (1.0 + pulse * 0.07) * (0.6 + 0.4 * pop)
				if o.k == "fake":        # la spina finta ogni tanto "salta" come un vecchio videogioco
					if fposmod(b, 2.0) < 0.16:
						p.x += 5
						c.draw_texture(sp, p + Vector2(-26, -32), Color(0.2, 1, 0.5, 0.7))
				c.draw_set_transform(p, 0, Vector2(1, -k if o.inv else k))
				c.draw_texture(sp, Vector2(-18, -32))
				c.draw_set_transform(Vector2.ZERO)
			Sim.SAW:
				c.draw_set_transform(scr(Sim.obj_pos(o, b)), b * 4)
				c.draw_texture(sw, Vector2(-24, -24))
				c.draw_set_transform(Vector2.ZERO)
			Sim.BALL:
				if rat:
					continue             # i pugni li disegna _draw_fists
				var p := scr(Sim.obj_pos(o, b))
				if p.x < v.x + 30 and p.x > -30 and (not boss_on() or p.x < boss_pos().x - 20):
					c.draw_set_transform(p, -b * 5, Vector2(0.95, 0.95))
					c.draw_texture(Art.t("ball"), Vector2(-17, -17))
					c.draw_set_transform(Vector2.ZERO)
			Sim.PAD:
				var sq := 1.0 + (0.8 * exp(-(b - o.used_at) * 5) if o.used else pulse * 0.25)
				c.draw_set_transform(scr(Vector2(o.x, o.y)), 0, Vector2(1, sq))
				c.draw_texture(Art.t("pad"), Vector2(-18, -15))
				c.draw_set_transform(Vector2.ZERO)
			Sim.ORB, Sim.GORB:
				var k := 0.85 + pulse * 0.2
				if o.used:
					k = max(0.0, 1.0 - (b - o.used_at) * 3)
				var tx := Art.t("gorb" if o.t == Sim.GORB else ("goldball" if o.boss else "orb"))
				c.draw_set_transform(scr(Vector2(o.x, o.y)), b * 1.5, Vector2(k, k) * (1.25 if o.boss else 1.0))
				c.draw_texture(tx, -tx.get_size() / 2)
				c.draw_set_transform(Vector2.ZERO)
			Sim.EGG:
				if o.used and o.used_at > -50:
					continue
				var p := scr(Vector2(o.x, o.y)) + Vector2(0, sin(b * PI) * 3)
				var have: bool = Save.d.eggs.has(o.k)
				var in_spike: bool = o.k == "pixel"
				var al := (0.35 if have else 1.0) * (0.0 if in_spike else 1.0)
				c.draw_texture_rect(Art.t("glow"), Rect2(p - Vector2(30, 30), Vector2(60, 60)), false, Color(1, 0.8, 0.2, al * (0.3 + pulse * 0.3)))
				var sx := cos(b * PI * 0.5)
				c.draw_set_transform(p, 0, Vector2(sx if absf(sx) > 0.12 else 0.12, 1))
				c.draw_texture(Art.t("segreto"), Vector2(-14, -14), Color(1, 1, 1, al))
				c.draw_set_transform(Vector2.ZERO)
			Sim.ROPE:
				var on := sim.rope == o and state != "dead"
				var tip := Vector2(X, sim.y + 0.55) if on else Sim.rope_end(o, b if not o.used or b < o.bm + 1.0 else o.bm + 1.0 + sin((b - o.bm - 1.0) * PI) * 0.25)
				var p0 := scr(Vector2(o.x, o.y))
				var p1 := scr(tip)
				c.draw_line(p0, p1, Color("3a1c0a"), 8)
				c.draw_line(p0, p1, Color("c98f4a"), 5)
				var n := int(p0.distance_to(p1) / 14.0)
				for m in n:
					var u := p0.lerp(p1, float(m) / n)
					c.draw_line(u + Vector2(-2, -2), u + Vector2(2, 2), Color("7a4a1a"), 1.5)
				c.draw_texture(Art.t("ropeend"), p1 + Vector2(-10, -8))
				if not o.used:      # cerchio: tocca quando ci sei dentro
					c.draw_arc(p1, 20 + pulse * 5, 0, TAU, 20, Color(1, 0.9, 0.3, 0.5), 2.5)
				elif on:             # il cerchio si stringe: tocca quando diventa verde
					var near: float = clamp((X - sim.rope_x) / (o.x + o.a - sim.rope_x), 0.0, 1.2)
					c.draw_arc(scr(Vector2(X, sim.y)), 58 - 32 * minf(near, 1.0), 0, TAU, 24, Color("7dffa0") if near > 0.75 else Color(1, 0.9, 0.3, 0.7), 3.5)
			Sim.PORTAL:
				var tx := Art.t("portal_" + o.k)
				var hgt := 2.6
				c.draw_set_transform(scr(Vector2(o.x, hgt)), 0, Vector2(1 + pulse * 0.08, 1.45))
				c.draw_texture(tx, Vector2(-24, -56))
				c.draw_set_transform(Vector2.ZERO)
	# checkpoint
	for cp in cps:
		var p := scr(Vector2(lv.x_at(cp.i * Sim.DT), cp.y))
		if p.x > -20:
			c.draw_set_transform(p, PI / 4, Vector2.ONE)
			c.draw_rect(Rect2(-7, -7, 14, 14), Color("0a3a1a")); c.draw_rect(Rect2(-5, -5, 10, 10), Color("4fe07a"))
			c.draw_set_transform(Vector2.ZERO)
	# boss
	if boss_on() and rat:
		var lw := 220.0
		var f := float(lv.hp - sim.kicks) / lv.hp
		c.draw_rect(Rect2(v.x / 2 - lw / 2 - 3, v.y - 22, lw + 6, 14), Color("14060e"))
		c.draw_rect(Rect2(v.x / 2 - lw / 2, v.y - 19, lw * f, 8), Color("7cc4f0") if f > 0.34 else Color("ff5a4a"))
		c.draw_rect(Rect2(v.x / 2 - lw / 2, v.y - 19, lw * f, 3), Color(1, 1, 1, 0.45))
	if boss_on() and not rat:
		for q in lv.hp:      # energia: un pallone per ogni colpo
			c.draw_texture_rect_region(Art.t("parts"), Rect2(v.x / 2 - lv.hp * 9 + q * 18, 68, 16, 16), Rect2(24, 0, 12, 12), Color.WHITE if q < lv.hp - sim.kicks else Color(0.3, 0.1, 0.2, 0.6))
		_draw_boss(b, pulse)
	if rat:
		_draw_fists(b)
	for q in shots:
		var p: Vector2 = q.p.lerp(boss_pos(), q.t) - Vector2(0, sin(q.t * PI) * 50)
		c.draw_set_transform(p, q.t * 14)
		c.draw_texture(Art.t("goldball"), Vector2(-16, -16))
		c.draw_set_transform(Vector2.ZERO)
	_draw_player(b)
	for k in kicks:              # pallone lanciato (di fuoco se super)
		var p := scr(k.p)
		if k.fire:
			_flames(p, 1.25, 1.0)
		else:
			c.draw_line(p, p - Vector2(60, 0), Color(1, 1, 1, 0.5), 12)
		c.draw_set_transform(p, dead_t + b * 20, Vector2(1.25, 1.25) if k.fire else Vector2.ONE)
		c.draw_texture(Art.t("fireball" if k.fire else "goldball"), Vector2(-16, -16))
		c.draw_set_transform(Vector2.ZERO)
	# particelle
	var pt := Art.t("parts")
	for p in parts:
		var s := scr(p[0])
		var k: float = p[2] / p[3]
		var col: Color = p[5]
		col.a *= min(1.0, k * 2)
		var sz: float = 14.0 * p[6] * (0.5 + 0.5 * k)
		c.draw_texture_rect_region(pt, Rect2(s - Vector2(sz, sz) / 2, Vector2(sz, sz)), Rect2(p[4] * 12, 0, 12, 12), col)
	if flash > 0:
		c.draw_rect(Rect2(-20, -20, v.x + 40, v.y + 40), Color(flash_c.r, flash_c.g, flash_c.b, flash * 0.6))

var _bs: StyleBoxTexture
func _block_style() -> StyleBoxTexture:
	if _bs == null:
		_bs = StyleBoxTexture.new()
		_bs.texture = Art.t("block%d" % theme)
		_bs.set_texture_margin_all(8)
		_bs.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_TILE
		_bs.axis_stretch_vertical = StyleBoxTexture.AXIS_STRETCH_MODE_TILE
	return _bs

func _flames(p: Vector2, k: float, back: float) -> void:
	var tm := Time.get_ticks_msec() / 1000.0
	for m in [[15.0, Color("c81e1e")], [11.0, Color("ff7a1c")], [7.0, Color("ffd93c")], [3.5, Color("fff6d0")]]:
		for q in 7:
			var w := sin(tm * 26 + q * 2.1) * 3.0
			var off := Vector2(-q * 9.0 * back, w - q * (1.0 - back) * 7.0) * k
			world.draw_circle(p + off, m[0] * k * (1.0 - q / 8.5), m[1])

## Totti carica il tiro: disegno in grande dettaglio, la scena e' ingrandita.
func _draw_charge() -> void:
	var c := world
	var v := vs()
	var p := scr(Vector2(sim.px, sim.y))
	c.draw_rect(Rect2(-40, -40, v.x + 80, v.y + 80), Color(0.05, 0, 0.05, 0.6 * clampf(charge / 0.3, 0, 1) if not charge_done else 0.2))
	var e := clampf(charge / 1.65, 0, 1)
	var g := float(sim.grav)
	if not charge_done:
		for q in 12:                # raggi d'energia
			var a := q * TAU / 12 + charge * 1.5
			c.draw_line(p + Vector2(cos(a), sin(a)) * (34 + 10 * sin(charge * 20 + q)), p + Vector2(cos(a), sin(a)) * (60 + 60 * e), Color(1, 0.75, 0.2, 0.5 * e), 2.5)
	var f := 2 if charge_done else 5
	var rot := (0.12 if charge_done else -0.42 * e + sin(charge * 60) * 0.03 * e) * g
	c.draw_set_transform(p + Vector2(-8 * e if not charge_done else 6, 0), rot, Vector2(1, g))
	c.draw_texture_rect_region(Art.t("big_" + skin.id), Rect2(-24, -31, 48, 48), Rect2(f * 144, 0, 144, 144))
	c.draw_set_transform(Vector2.ZERO)
	if not charge_done:
		var bp := p + Vector2(24, 8 * g)
		if e > 0.3:
			_flames(bp, 0.35 + e * 0.75, 0.0)
		c.draw_set_transform(bp, charge * (4 + e * 40), Vector2(0.62, 0.62))
		c.draw_texture(Art.t("fireball" if e > 0.55 else "ball"), Vector2(-16, -16))
		c.draw_set_transform(Vector2.ZERO)

func _draw_player(b: float) -> void:
	var c := world
	if state == "charge":
		_draw_charge()
		return
	# scia
	var cols: Array = trail.col
	if not cols.is_empty() and state != "dead" and hist.size() > 1:
		var n := cols.size()
		var hh := 26.0 / n
		for q in range(1, hist.size()):
			var p0 := scr(hist[q - 1])
			var p1 := scr(hist[q])
			var al := float(q) / hist.size()
			for m in n:
				var col := Color(cols[m])
				col.a = al * 0.6
				var dy := (m - (n - 1) * 0.5) * hh
				c.draw_line(p0 + Vector2(-8, dy), p1 + Vector2(-8, dy), col, hh * (0.4 + 0.6 * al))
	var tx := Art.t("totti_" + skin.id)
	var f := 0
	var p := scr(Vector2(sim.px if state != "play" else _vx(), sim.y))
	var rot := 0.0
	var s := Vector2.ONE
	if state == "dead":
		f = 10 if dead_t < 0.12 else (13 if dp.y < 0.6 and absf(dv.y) < 3 else 10)
		p = scr(dp)
		if f == 10:
			rot = dead_t * 13
		if f == 13:
			for q in 3:      # stelline che girano
				var an := dead_t * 6 + q * TAU / 3
				c.draw_texture_rect_region(Art.t("parts"), Rect2(p + Vector2(cos(an) * 20 - 6, -22 + sin(an) * 6), Vector2(12, 12)), Rect2(12, 0, 12, 12), Color("ffe066"))
	elif state == "win":
		f = 14 + int(b * 2) % 4 if b > lv.win_beat + 1 else 6
		p.y -= absf(sin(b * PI)) * 14
	elif sim.ball:
		c.draw_set_transform(p, b * 5.5 * sim.grav, Vector2(0.86, 0.86))
		c.draw_texture(Art.t("rollball"), Vector2(-22, -22))
		c.draw_set_transform(Vector2.ZERO)
		return
	elif sim.rope != null:
		f = 8
		var ang := clampf((sim.px - sim.rope.x) / 6.0, -0.5, 0.5)
		rot = -ang
		p.y += 10
	elif sim.fly:
		f = 8 + int(b * 4) % 2
		rot = clamp(-sim.vy * 0.09, -0.45, 0.45)
		c.draw_set_transform(p + Vector2(0, 10), rot)
		c.draw_texture(Art.t("spoon"), Vector2(-38, -6))
		p.y -= 6
	elif sim.grounded:
		f = int(fposmod(b * 3.0, 6.0))
		if land_t < 0.1:
			s = Vector2(1.15, 0.85)
	else:
		f = 6 if sim.vy * sim.grav > 0 else 7
		s = Vector2(0.94, 1.08)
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
		_emit(Vector2(sim.px - 0.3, sim.y + 0.5 * sim.grav), 1, 0, [Color("ff7a1a"), Color("ffd24a")][randi() % 2], 1.6)
	if absf(s.x) < 0.08:
		s.x = 0.08
	s.y *= sim.grav if state in ["play", "pause"] else 1
	if sim.spider and state == "play":
		var zt := b - sim.jump_beat      # filo dello scatto
		if zt < 0.3:
			var q0 := scr(Vector2(sim.px, sim.jump_from))
			c.draw_line(q0, p, Color(0.72, 0.94, 0.24, 1.0 - zt / 0.3), 10 * (1.0 - zt / 0.3) + 1)
			c.draw_line(q0, p, Color(1, 1, 1, 1.0 - zt / 0.3), 3)
		var sg := float(sim.grav)
		for q in 4:                     # zampe meccaniche
			for side in [-1, 1]:
				var lift := maxf(0.0, sin(b * TAU + q * 1.7 + side)) * 5.0
				var k0 := p + Vector2(side * 3, (2 + q * 1.5) * sg)
				var k1 := p + Vector2(side * (13 + q * 3), (-10 + q * 4) * sg - lift * sg)
				var k2 := p + Vector2(side * (17 + q * 4), 15 * sg - lift * sg)
				for w in [[5.0, Color("14081f")], [2.5, Color("b45aff")]]:
					c.draw_line(k0, k1, w[1], w[0]); c.draw_line(k1, k2, w[1], w[0])
	c.draw_set_transform(p, rot, s)
	c.draw_texture_rect_region(tx, Rect2(-24, -31, 48, 48), Rect2(f * 48, 0, 48, 48))
	c.draw_set_transform(Vector2.ZERO)
	# conto alla rovescia dopo un checkpoint
	if state == "play" and sim.beat - b > 0.1 and not cps.is_empty():
		var k := str(int(ceil(sim.beat - b)))
		c.draw_string_outline(Art.title, p + Vector2(-8, -44), k, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, 6, Color("1a0510"))
		c.draw_string(Art.title, p + Vector2(-8, -44), k, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("4fe07a"))

func _draw_glow() -> void:
	if Save.d.lowfx or state == "intro":
		return
	var gl := Art.t("glow")
	var pulse := exp(-4.0 * fposmod(beat_now(), 1.0))
	var v := vs()
	var X := _vx()
	var j := sim.lo
	while j < lv.objs.size() and lv.objs[j].x < X + v.x / TS:
		var o := lv.objs[j]
		j += 1
		if o.t in [Sim.ORB, Sim.GORB, Sim.PAD, Sim.PORTAL] and not (o.used and o.t != Sim.PORTAL):
			var col := Color("ffc93c")
			if o.t == Sim.GORB: col = Color("3cb4ff")
			if o.t == Sim.PORTAL: col = {"grav": Color("ffd93c"), "norm": Color("3c9bff"), "run": Color("4fe07a"), "dt": Color("ff4fc3"), "dj": Color("58f08a"), "fast": Color("ff5a2a"), "fly": Color("ff9f1c"), "ball": Color("ff5a5a"), "spider": Color("b45aff")}.get(o.k, Color("8888aa"))
			col.a = 0.35 + pulse * 0.3
			var r := 90.0 + pulse * 22 if o.t != Sim.PORTAL else 170.0
			var p := scr(Vector2(o.x, o.y if o.t != Sim.PORTAL else 2.6))
			glow.draw_texture_rect(gl, Rect2(p - Vector2(r, r) / 2, Vector2(r, r)), false, col)
	if state != "dead":
		var p := scr(Vector2(X, sim.y))
		var c := Color(trail.col[0]) if not trail.col.is_empty() else Color("f7b41c")
		c.a = 0.22 + pulse * 0.15
		glow.draw_texture_rect(gl, Rect2(p - Vector2(50, 50), Vector2(100, 100)), false, c)
