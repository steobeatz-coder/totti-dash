extends SceneTree
## tolleranza di ogni singolo tocco sulle corde
func _init() -> void:
	for n in [1, 3, 5]:
		for sp in ["<4", ">5", ">6"]:
			var bars := ["....", sp, "CO%d" % n, "....", "....", "...."]
			var base := LevelData.from_bars(bars)
			var r := ""
			for k in base.taps.size():
				var lo := 0; var hi := 0
				for dir in [-1, 1]:
					for q in range(1, 40):
						var l := LevelData.from_bars(bars)
						l.taps[k] += dir * q * 0.02
						var s := Sim.new(l)
						while not s.dead and not s.won: s.step(s.autoplay())
						if s.dead: break
						if dir < 0: lo = q
						else: hi = q
				r += " -%d/+%d" % [lo * 0.02 * 60000 / 155, hi * 0.02 * 60000 / 155]
			print("CO", n, " ", sp, " ms:", r)
	quit()
