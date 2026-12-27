extends SceneTree
## godot --headless -s tests/test_secrets.gd -> ogni segreto si raggiunge e si torna vivi sul livello
func play(l: LevelData, taps: Array, skip: Array, target: String, flyto := {}) -> String:
	var s := Sim.new(l)
	for o in l.objs: o.used = false
	var got := -1.0
	var t: Array = l.taps.filter(func(b): return not skip.any(func(r): return b > r.x - 0.01 and b < r.y))
	t.append_array(taps); t.sort()
	var n := 0
	while not s.dead and not s.won:
		var b := (s.i + 1) * Sim.DT
		var hold := false
		if s.fly:
			var y: float = l.fly_target(b + 0.12)
			if flyto.has("b") and b > flyto.b - flyto.w and b < flyto.b: y = flyto.y
			hold = s.y + s.vy * 0.23 < y
		while n < t.size() and t[n] < b - 0.0001:
			if not s.fly: s.press()
			n += 1
		s.step(hold)
		for e in s.events:
			if e == "egg:" + target: got = s.beat
		s.events.clear()
		if got > 0 and s.beat > got + 12: break
	return "PRESO a %.1f" % got if got > 0 and not s.dead else "FALLITO preso=%.1f morto=%s a %.2f y=%.2f" % [got, s.killer, s.beat, s.y]
func _init() -> void:
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/levels.json"))
	var bad := 0
	for lv in j.levels:
		var l := LevelData.from_bars(lv.bars, lv.get("boss", "") == "rat")
		for o in l.objs:
			if o.t != Sim.EGG: continue
			var b := 0.0
			for q in 40000:
				b = q * 0.01
				if l.x_at(b) >= o.x: break
			var r := ""
			var base := 0
			match o.k:
				"cubo":
					b = roundf(b - 4.5); r = play(l, [b + 1.5, b + 2.0], [], o.k)
				"pixel":
					b = roundf(b - 2.5); r = play(l, [], [Vector2(b + 2, b + 2.1)], o.k)
				"vulcano":
					b = roundf(b - 2.0); r = play(l, [], [Vector2(b, b + 3.5)], o.k)
				"robot":
					b = roundf(b - 2.5); r = play(l, [b + 1.5, b + 2.0], [], o.k)
				"fantasma":
					r = "FALLITO"
					for w in [0.5, 0.6, 0.7, 0.8, 0.9]:
						for y in [6.8, 7.2, 7.5]:
							for d in [-0.1, 0.0, 0.1]:
								var z := play(l, [], [], o.k, {b = b + d, w = w, y = y})
								if z.begins_with("PRESO"): r = z; base += 1
					r += " (%d modi su 45)" % base
			# e chi gioca normale non lo prende per sbaglio
			var n := Sim.new(l)
			for p in l.objs: p.used = false
			var acc := false
			while not n.dead and not n.won:
				n.step(n.autoplay()); acc = acc or n.events.has("egg:" + o.k)
			if not r.begins_with("PRESO") or acc or not n.won: bad += 1
			print(lv.id, " ", o.k, " ", r, "  preso per sbaglio: ", acc)
	print("SEGRETI FALLITI: ", bad)
	quit(bad)
