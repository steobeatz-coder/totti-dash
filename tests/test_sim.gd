extends SceneTree
## godot --headless -s tests/test_sim.gd   -> verifica livelli con pilota automatico
func run(l: LevelData, shift: float) -> Sim:
	var s := Sim.new(l)
	for o in l.objs: o.used = false
	while not s.dead and not s.won and s.beat < l.beats + 2:
		s.step(s.autoplay(shift))
	return s
func _init() -> void:
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/levels.json"))
	var bad := 0
	var lists := []
	for l in j.levels: lists.append([l.id, l.bars, l.bpm, l.get("boss", "") == "rat"])
	for d in j.drills: lists.append(["drill " + d.name, d.bars, 112])
	for tier in j.survival:
		for c in tier:
			for sp in ["<4", ">5", ">6"]:
				lists.append(["chunk %s %s" % [c, sp], ["....", sp, c, c, "....", "...."], 140])
	for e in lists:
		var l := LevelData.from_bars(e[1], e.size() > 3 and e[3])
		var s := run(l, 0.0)
		if not s.won:
			bad += 1
			print("KO  ", e[0], " battito ", snappedf(s.beat, 0.01), " battuta ", int(s.beat / 4), " causa ", s.killer, " y=", snappedf(s.y, 0.01), " tpb=", l.speeds[s.seg].z)
		elif not e[0].begins_with("chunk"):
			var w := [0, 0]
			for dir in 2:
				for ms in range(5, 200, 5):
					if not run(l, (ms if dir else -ms) / 1000.0 * e[2] / 60.0).won: break
					w[dir] = ms
			print("OK  ", e[0], "  battiti ", l.beats, "  tocchi ", l.taps.size(), "  tolleranza -", w[0], "/+", w[1], " ms  boss hp ", l.hp, " calci ", s.kicks)
	print("FALLITI: ", bad)
	quit(bad)
