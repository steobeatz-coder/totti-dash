extends SceneTree
## I livelli restano completabili dopo aver distrutto ostacoli in qualunque punto.
func _init() -> void:
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/levels.json"))
	var bad := 0; var tot := 0
	for l in j.levels:
		for n in [3, 15]:
			for at in range(2, 230, 7):
				var s := Sim.new(LevelData.from_bars(l.bars, l.get("boss", "") == "rat"))
				var done := false
				while not s.dead and not s.won:
					if not done and s.beat >= at:
						done = true
						var g := s.smash(n)
						if g.size() > n: bad += 1
					s.step(s.autoplay())
				tot += 1
				if s.dead: bad += 1; print("KO ", l.id, " n=", n, " at=", at, " morte ", s.beat, " ", s.killer)
	print("PROVE ", tot, " FALLITE ", bad)
	quit()
