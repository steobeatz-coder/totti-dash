extends Node
## godot -- --test        gioca davvero tutto con il pilota automatico, tocca i menu, verifica salvataggi
var m: Node
var fails := 0
var out := "/tmp/shots/"
func chk(n: String, ok: bool) -> void:
	print("PASS " if ok else "FAIL ", n)
	if not ok: fails += 1
func wait(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout
func shot(n: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out + n + ".png")
func tap(p: Vector2, hold := 0.05) -> void:
	var tr := get_viewport().get_screen_transform()
	for d in [true, false]:
		var e := InputEventScreenTouch.new()
		e.position = tr * p; e.pressed = d; e.index = 0
		Input.parse_input_event(e)
		await wait(hold)
func find_btn(n: Node, txt: String) -> Button:
	if n is Button and n.text.begins_with(txt) and n.is_visible_in_tree(): return n
	for c in n.get_children():
		var r := find_btn(c, txt)
		if r: return r
	return null
func press(txt: String) -> bool:
	var b := find_btn(m.screen, txt)
	if b == null:
		print("  manca pulsante ", txt); return false
	await tap(b.get_global_rect().get_center())
	await wait(0.15)
	return true
func _ready() -> void:
	m = get_parent()
	DirAccess.make_dir_recursive_absolute(out)
	Save.path = "user://test.cfg"
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test.cfg"))
	Save.load_all()
	run()
func run() -> void:
	await wait(1.0)
	await shot("home")
	for q in Menu.CARDS.size():
		var id: String = Menu.CARDS[q][1]
		if id == "surv": continue
		m.screen.rol.go(q); await wait(0.45)
		var r: Roller = m.screen.rol
		await tap(r.global_position + r.size / 2); await wait(0.3)
		chk("menu " + id, m.screen.page == ("levels" if id == "practice" else id))
		await shot("page_" + id)
		m.screen.back(); await wait(0.25)
		chk("indietro da " + id, m.screen.page == "home")
	# trascinamento
	var r2: Roller = m.screen.rol
	r2.go(0); await wait(0.4)
	for st in 8:
		var e: InputEventMouse = InputEventMouseMotion.new() if st > 0 and st < 7 else InputEventMouseButton.new()
		e.position = get_viewport().get_screen_transform() * (r2.global_position + Vector2(r2.size.x / 2 + 60 - st * 30, 50))
		if e is InputEventMouseMotion: e.set("relative", Vector2(-30, 0) * get_viewport().get_screen_transform().get_scale()); e.button_mask = 1
		else: e.set("button_index", 1); e.set("pressed", st == 0)
		Input.parse_input_event(e); await wait(0.03)
	await wait(0.5)
	chk("rullino trascinabile (scheda %d)" % r2.cur, r2.cur > 0)
	# codici
	m.screen.show_page("codes"); await wait(0.3)
	m.screen.typed = "12345"; m.screen._try_code()
	chk("codice sbagliato rifiutato", not Save.d.dlc)
	m.screen.show_page("looks"); await wait(0.3)
	chk("skin segreta nascosta senza codice", Looks.list("skin").size() == Looks.ALL.skin.size() and find_btn(m.screen, "CREA") == null)
	var code := OS.get_environment("TOTTI_CODE")      # mai scritto nel progetto
	if code != "":
		m.screen.show_page("codes"); await wait(0.3)
		for ch in code: await press(ch)
		await press("OK")
		chk("codice giusto accettato", Save.d.dlc)
		await shot("code_ok")
		await press("VAI"); await wait(0.6); await shot("looks_secret")
		await press("CREA"); await wait(0.3)
		m.screen.work = {shirt = 14, trim = 6, shorts = 20, socks = 10, hair = 5, skin = 23, acc = 4}
		m.screen.show_page("maker"); await wait(0.6); await shot("maker")
		await press("SALVA"); await wait(0.6); await shot("looks_custom")
		chk("skin creata e indossata", Looks.cur("skin").id == "custom0")
		Save.save_all(); Save.load_all()
		chk("skin creata salvata su disco", Save.d.custom.size() == 1 and int(Save.d.custom[0].shirt) == 14 and Save.d.dlc)
	m.screen.show_page("home"); await wait(0.3)
	for q in 10:
		await tap(m.screen.hero_p - Vector2(0, 60), 0.03)
	chk("easter egg skin marziano", Save.d.secret)
	# tocco reale: salto, morte, riavvio
	await press("GIOCA")
	await wait(1.2)
	var g: Game = m.screen
	chk("PLAY avvia il livello 1", g is Game and g.idx == 0)
	await wait(0.1)
	await tap(Vector2(400, 200))
	print("  stato ", g.state, " salti ", Save.d.jumps, " battito ", g.sim.beat, " orologio ", g.t)
	chk("tocco = salto", Save.d.jumps >= 1)
	var a := g.attempt
	var t0 := Time.get_ticks_msec()
	while g.state != "dead" and Time.get_ticks_msec() - t0 < 15000: await get_tree().process_frame
	chk("morte sugli ostacoli", g.state == "dead")
	await wait(0.35); await shot("death")
	await wait(1.2)
	chk("riavvio automatico", g.attempt == a + 1 and g.state == "play")
	await press("II"); chk("pausa", g.state == "pause"); await shot("pause")
	await press("RIPRENDI"); chk("riprendi", g.state == "play")
	# sincronia con l'audio reale
	Game.bot = true
	g._replay()
	var worst := 0.0
	var mean := 0.0
	for q in 200:
		await get_tree().process_frame
		if q > 60:
			var au: float = g.audio_time()
			mean += (au - g.t) / 139.0
			worst = max(worst, absf(au - g.t))
	print("  scarto massimo orologio/musica: %.1f ms, medio %.1f ms, latenza %.1f, fps %d" % [worst * 1000, mean * 1000, AudioServer.get_output_latency() * 1000, Engine.get_frames_per_second()])
	chk("musica e gioco sincronizzati (<45 ms)", worst < 0.045)
	if OS.get_cmdline_user_args().has("--quick"):
		get_tree().quit(fails); return
	# tutti i livelli
	Game.sync = false
	Engine.time_scale = 5.0
	for l in 10:
		m.busy = false
		m.play("level", l)
		await wait(0.9)
		g = m.screen
		g._replay()
		var n := 0
		t0 = Time.get_ticks_msec()
		while g.state == "play" and Time.get_ticks_msec() - t0 < 60000:
			await get_tree().process_frame
			if g.sim.beat > [22, 50, 82, 118, 150, 186, 212, 999][n]:
				await shot("l%d_%d" % [l + 1, n]); n += 1
		chk("livello %d completato al 100%% (%s)" % [l + 1, g.sim.killer], g.state == "win" and Save.best(g.info.id) == 100)
		await wait(0.12); await shot("win%d" % (l + 1))
		if l == 9: chk("boss sconfitto 10/10", g.sim.kicks == 10)
		if l == 8: chk("topo sconfitto %d/%d" % [g.sim.kicks, g.lv.hp], g.sim.kicks == g.lv.hp)
		await wait(0.8)
		if l in [0, 8, 9]: await shot("panel%d" % (l + 1))
	# pratica
	Engine.time_scale = 3.0
	m.busy = false
	m.play("practice", 1); await wait(0.8)
	g = m.screen; g._replay()
	while g.sim.beat < 14: await get_tree().process_frame
	await tap(g.cp_btns[0].get_global_rect().get_center(), 0.02)
	await wait(0.1)
	chk("checkpoint manuale", g.cps.size() == 1)
	while g.sim.beat < 26 and g.state == "play": await get_tree().process_frame
	await shot("practice")
	chk("checkpoint automatico", g.cps.size() == 2)
	var cb: float = g.cps[-1].i * Sim.DT
	g.sim.die("muro"); g.sim.step(false)
	g._event("die")
	await wait(1.2)
	chk("ripartenza dal checkpoint", g.state == "play" and g.sim.beat >= cb and g.sim.beat < cb + 12)
	await tap(g.cp_btns[1].get_global_rect().get_center(), 0.02)
	# allenamento
	for q in 10:
		Engine.time_scale = 4.0
		m.busy = false; m.play("drill", q); await wait(0.8)
		g = m.screen; g._replay(); t0 = Time.get_ticks_msec()
		var s := false
		while g.state == "play" and Time.get_ticks_msec() - t0 < 30000:
			await get_tree().process_frame
			if g.sim.beat > 13 and not s: s = true; await shot("drill%d" % q)
		chk("allenamento " + g.info.name, g.state == "win")
		await wait(0.1)
	# sopravvivenza
	for q in 3:
		Engine.time_scale = 6.0
		m.busy = false; m.play("survival", 0); await wait(0.8)
		g = m.screen; g._replay(); t0 = Time.get_ticks_msec()
		while g.state == "play" and g.sim.px < 2500 and Time.get_ticks_msec() - t0 < 90000: await get_tree().process_frame
		chk("sopravvivenza %d: %d m (%s)" % [q, g.sim.px, g.sim.killer], g.sim.px >= 2500)
		if g.state == "play": g.sim.die("spina"); g._event("die")
		await wait(0.7)
		if q == 0: await shot("surv")
	chk("classifica locale", Save.d.survival.size() == 3)
	# salvataggio su disco
	Engine.time_scale = 1.0
	Save.d.skin = 3; Save.save_all(); Save.d = {}; Save.load_all()
	chk("salvataggi: livelli, record, skin", Save.d.done.size() == 10 and Save.survival_best() >= 2500 and Save.d.skin == 3 and Save.ok(["lvl", "l3"]))
	m.busy = false; m.menu("looks"); await wait(1.0); await shot("looks2")
	for c in ["trail", "part", "anim"]:
		m.screen.cat = c; m.screen.show_page("looks"); await wait(0.1); await shot("looks_" + c)
	m.screen.show_page("scores"); await wait(0.1); await shot("scores2")
	get_window().size = Vector2i(1560, 720); await wait(0.3); m.screen.show_page("home"); await wait(0.3); await shot("wide_home")
	get_window().size = Vector2i(1024, 768); await wait(0.3); await shot("tablet_home")
	print("FALLITI: ", fails)
	get_tree().quit(fails)
