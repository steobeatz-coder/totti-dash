extends Node
## Giro fotografico: godot --path . --fixed-fps 60 -- --tour <cartella> <voce> [voce...]
## voci: menu:<pagina>[:indice]  lv:<indice>:<battito,battito,...>[:skin]  die:<indice>:<battito>  win:<indice>  pause:<indice>
var m: Node
var out := "/tmp/tour"
func _ready() -> void:
	m = get_parent()
	Save.path = "user://tour.cfg"
	Save.d = Save.DEF.duplicate(true)
	var a := OS.get_cmdline_user_args()
	out = a[1]
	DirAccess.make_dir_recursive_absolute(out)
	Game.sync = false
	await frames(5)
	for q in range(2, a.size()):
		var p := a[q].split(":")
		match p[0]:
			"prog":        # progressi finti per vedere i menu "vissuti"
				for l in 10:
					Save.d.best["l%d" % (l + 1)] = [100, 100, 87, 64, 100, 41, 22, 8, 100, 55][l]
					Save.d.practice["l%d" % (l + 1)] = [100, 100, 100, 100, 60, 70, 40, 30, 0, 100][l]
					Save.d.attempts["l%d" % (l + 1)] = [6, 14, 61, 38, 22, 90, 33, 12, 48, 77][l]
				for k in ["l1", "l2", "l5", "l9"]: Save.d.done[k] = true
				Save.d.eggs = {cubo = true, fantasma = true}
				Save.d.jumps = 3412; Save.d.deaths = 287
				Save.d.survival = [{m = 812, day = "2026-12-26"}, {m = 540, day = "2026-12-25"}, {m = 233, day = "2026-12-25"}]
			"menu": await menu(p)
			"lv": await level(p)
			"die": await die(p)
			"win": await win(p)
			"pause": await pause(p)
			"set": Save.d[p[1]] = p[2] == "1"; Save.new_unlocks(); Fx.quality()
			"intro": await intro(p)
	get_tree().quit()
func frames(n: int) -> void:
	for q in n: await get_tree().process_frame
func shot(n: String) -> void:
	RenderingServer.render_loop_enabled = true
	for q in 4: await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, n])
	RenderingServer.render_loop_enabled = false     # con --fixed-fps il gioco avanza lo stesso, senza disegnare
func open(mode: String, i: int) -> Game:
	m.busy = false
	m.play(mode, i)
	await frames(24)
	while not m.screen is Game: await frames(1)
	return m.screen
func menu(p: PackedStringArray) -> void:
	m.busy = false
	m.menu(p[1], int(p[2]) if p.size() > 2 else 0)
	await frames(70)
	if p.size() > 2 and m.screen.rol: m.screen.rol.go(int(p[2]) % 100)
	await frames(60)
	await shot("menu_%s%s" % [p[1], p[2] if p.size() > 2 else ""])
func skin(id: String) -> void:
	Save.d.dlc = true
	for q in Looks.ALL.skin.size():
		if Looks.ALL.skin[q].id == id:
			Save.d.skin = q
			Save.d.eggs[id] = true
	for l in 10: Save.d.done["l%d" % (l + 1)] = true
func level(p: PackedStringArray) -> void:
	if p.size() > 3: skin(p[3])
	Game.bot = true
	var g := await open("level", int(p[1]))
	if g.state == "intro": g._end_intro()
	for s in p[2].split(","):
		var b := float(s)
		while g.state == "play" and g.sim.beat < b: await frames(1)
		await shot("lv%s_%s" % [p[1], s])
func die(p: PackedStringArray) -> void:
	Game.bot = true
	var g := await open("level", int(p[1]))
	if g.state == "intro": g._end_intro()
	while g.sim.beat < float(p[2]): await frames(1)
	g.sim.die("spina"); g.sim.events.clear(); g._event("die")
	for q in [2, 10, 24, 44]:
		while g.dead_t * 60 < q and g.state == "dead": await frames(1)
		await shot("die%s_%d" % [p[1], q])
func win(p: PackedStringArray) -> void:
	Game.bot = true
	var g := await open("level", int(p[1]))
	if g.state == "intro": g._end_intro()
	Engine.max_fps = 0
	while g.state == "play": await frames(1)
	print("fine ", g.state)
	for q in [12, 50, 90, 200]:
		await frames(q)
		await shot("win%s_%d" % [p[1], q])
func pause(p: PackedStringArray) -> void:
	Game.bot = true
	var g := await open("level", int(p[1]))
	if g.state == "intro": g._end_intro()
	while g.sim.beat < 20: await frames(1)
	g.pause(); await frames(20)
	await shot("pause%s" % p[1])
func intro(p: PackedStringArray) -> void:
	Game.bot = false
	var g := await open("level", int(p[1]))
	for q in p[2].split(","):
		while g.state == "intro" and g.intro_t < float(q): await frames(1)
		await shot("intro_%s" % q)
