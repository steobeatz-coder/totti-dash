class_name LevelData
extends RefCounted
## Costruisce un livello a partire dallo "spartito" (data/levels.json).
## Ogni simbolo vale una battuta (4 battiti): vedi README per la legenda.

var objs: Array[Sim.Obj] = []
var pits: Array[Vector2] = []          # x0, x1
var zones: Array[Vector3] = []         # x0, x1, altezza soffitto
var speeds: Array[Vector3] = []        # battito, x, caselle/battito
var taps: Array[float] = []            # tocchi previsti (battiti)
var path: Array[Vector2] = []          # battito, altezza (volo)
var caves: Array[Vector2] = []         # buche con un passaggio segreto sotto
var boss_from := -1.0
var boss_to := -1.0
var beats := 0.0
var win_beat := 1e9
var cb := 0.0                          # cursore: battito
var cx := 0.0                          # cursore: x
var v := 4.0
var hp := 0
var rat := false        # i palloni del boss diventano pugni
var punch := 0

const GH := 7.0
const FH := 8.0

static func from_bars(bars: Array, is_rat := false) -> LevelData:
	var l := LevelData.new()
	l.rat = is_rat
	l.speeds.append(Vector3(0, 0, 4))
	for t in bars:
		l.add(t)
	l.finish()
	return l

func finish() -> void:
	beats = cb
	win_beat = beats - 1.5
	sort()

func sort() -> void:
	objs.sort_custom(func(a, b): return a.x < b.x)

func x_at(b: float) -> float:
	var s := speeds[0]
	for q in speeds:
		if q.x <= b:
			s = q
		else:
			break
	return s.y + (b - s.x) * s.z

func fly_target(b: float) -> float:
	for j in path.size():
		if path[j].x >= b:
			if j == 0:
				return path[0].y
			var p := path[j - 1]
			var q := path[j]
			return lerpf(p.y, q.y, smoothstep(0.0, 1.0, (b - p.x) / (q.x - p.x)))
	return 1.5

func in_cave(x: float) -> bool:
	for c in caves:
		if x > c.x and x < c.y:
			return true
	return false

# ---- mattoncini
func _o(t: int, bo: float, y: float) -> Sim.Obj:
	var o := Sim.Obj.new()
	o.t = t; o.x = cx + bo * v; o.y = y
	objs.append(o)
	return o

func spikes(bo: float, n: int, y := 0.0, inv := false) -> void:
	for q in n:
		var o := _o(Sim.SPIKE, bo, y)
		o.x += q - (n - 1) * 0.5
		o.inv = inv

func spike_row(b0: float, b1: float, y := 0.0, inv := false) -> void:
	var n := int((b1 - b0) * v)
	spikes((b0 + b1) * 0.5, n, y, inv)

func block(b0: float, b1: float, y: float, h: float) -> void:
	var o := _o(Sim.BLOCK, b0, y)
	o.w = (b1 - b0) * v; o.h = h

func pit(b0: float, b1: float) -> void:
	pits.append(Vector2(cx + b0 * v, cx + b1 * v))

func portal(bo: float, k: String) -> void:
	_o(Sim.PORTAL, bo, 0).k = k

func saw(bo: float, y: float, a: float) -> void:
	var o := _o(Sim.SAW, bo, y)
	o.a = a; o.bm = cb + bo

var balls_air := false
func ball(bo: float, y := 0.5, vel := 3.0) -> void:
	var o := _o(Sim.BALL, bo, y)
	o.a = vel; o.bm = cb + bo
	if rat:
		o.k = "slam" if punch % 3 != 2 or y > 1.0 or balls_air else "hook"
		o.i = punch
		if o.k == "hook":
			o.a = 3.5
		punch += 1

func orb(bo: float, y: float, boss := false, t := Sim.ORB) -> void:
	var o := _o(t, bo, y)
	o.boss = boss
	if boss:
		hp += 1

func tap(l: Array) -> void:
	for b in l:
		taps.append(cb + b)

func digits(s: String, off: float, y := 0.0, inv := false) -> void:
	for q in s.length():
		if s[q] in "123":
			tap([off + q])
			spikes(off + q + 0.5, int(s[q]), y, inv)

func zone(b0: float, b1: float, h: float) -> void:
	zones.append(Vector3(cx + b0 * v, cx + b1 * v, h))

func adv(b: float) -> void:
	cb += b
	cx += b * v

func add(t: String) -> void:
	if t[0] == ">" or t[0] == "<":
		v = float(t.substr(1))
		speeds.append(Vector3(cb, cx, v))
		portal(0.0, "fast" if t[0] == ">" else "slow")
		return
	if t == "BOSS":
		boss_from = cb; return
	if t == "ENDBOSS":
		boss_to = cb; return
	if t.begins_with("8:"):
		portal(0.0, "dt")
		var s := t.substr(2)
		for q in s.length():
			if s[q] == "1":
				tap([q * 0.5]); spikes(q * 0.5 + 0.25, 1)
		portal(3.75, "dtoff")
		adv(4); return
	if t.begins_with("G:"):
		portal(0.2, "grav")
		zone(-0.3, 7.6, GH)
		digits(t.substr(2), 2.0, GH, true)
		spike_row(1.6, 6.0)
		portal(6.2, "norm")
		adv(8); return
	if t.begins_with("CO"):      # corde sopra un buco gigante: n corde
		var n := int(t.substr(2))
		var old := v
		v = minf(v * 1.25, 7.0)      # sulle corde si accelera
		speeds.append(Vector3(cb, cx, v))
		var len_b: float = 4.0 * ceil((2.0 * n + 1.3) / 4.0)
		tap([0]); pit(0.2, 2.0 * n + 0.45)
		for q in n:
			tap([1.5 + 2 * q])
			var o := _o(Sim.ROPE, 1.0 + 2 * q, 8.6)
			o.a = v * 0.5; o.h = 2.7; o.bm = cb + 0.5 + 2 * q
		if len_b - (2.0 * n + 0.7) > 1.2:
			tap([len_b - 1.0]); spikes(len_b - 0.5, 1)
		adv(len_b)
		v = old
		speeds.append(Vector3(cb, cx, v))
		return
	if t.begins_with("P:") or t.begins_with("S:"):      # palla (1 segno = 1 battito) e ragno (1 segno = mezzo)
		var sp := t[0] == "S"
		var s := t.substr(2)
		var u := 0.5 if sp else 1.0
		var tot := s.length() * u
		var at: Array[float] = []
		for q in s.length():
			if s[q] == "1":
				at.append(q * u)
		portal(0.0, "spider" if sp else "ball")
		zone(-0.3, tot - 0.9, GH)
		tap(at)
		var up := false
		for q in at.size():
			var stop: float = at[q + 1] + (-0.2 if sp else 0.3) if q + 1 < at.size() else tot - 1.7
			var from: float = at[q] + 0.27
			if stop - from < 1.3 / v:
				spikes((from + stop) * 0.5, 1, GH if up else 0.0, up)
			else:
				spike_row(from, stop, GH if up else 0.0, up)
			up = not up
		portal(tot - 1.2, "run")
		adv(tot); return
	if t.begins_with("F"):
		_fly(t); return
	if t[0] == "X":              # battute con un segreto: Xu Xf Xp Xd + ":" + premio
		var id := t.substr(3)
		match t[1]:
			"u":                 # sfera che sembra inutile -> strada alta sopra il livello
				tap([0, 3, 5]); spikes(0.5, 1); spikes(3.5, 1); spikes(5.5, 1)
				orb(2.0, 2.7)
				block(2.5, 5.4, 3.3, 0.5); objs[-1].k = "safe"
				_o(Sim.EGG, 4.5, 4.8).k = id
				adv(8)
			"f":                 # spina finta: il premio e' dentro
				tap([0, 2]); spikes(0.5, 1); spikes(2.5, 1); objs[-1].k = "fake"
				_o(Sim.EGG, 2.5, 0.5).k = id
				adv(4)
			"p":                 # isolotti: chi cade trova un passaggio sotterraneo
				tap([0, 1, 2, 3, 6]); pit(0.18, 3.82); caves.append(pits[-1])
				for q in 3:
					block(q + 0.82, q + 1.18, -0.5, 0.5); objs[-1].k = "safe"
				_o(Sim.EGG, 2.0, Sim.CAVE_Y + 0.5).k = id
				_o(Sim.PAD, 3.46, Sim.CAVE_Y)
				spikes(6.5, 1)
				adv(8)
			"d":                 # doppio salto dove non serve: il premio e' in cielo
				tap([0]); spikes(0.5, 1); portal(1.0, "dj"); _o(Sim.EGG, 2.5, 4.7).k = id; portal(3.4, "djoff")
				adv(4)
		return
	match t:
		"B":
			tap([0, 2]); block(0.5, 1.4, 0, 1); spikes(2.5, 1)
		"ST":
			tap([0, 1, 3]); block(0.5, 1.5, 0, 1); block(1.5, 2.25, 0, 2); spikes(3.5, 1)
		"PIT":
			tap([0, 2]); pit(0.18, 0.82); pit(2.18, 2.82)
		"PL":
			tap([0, 1, 2, 3])
			for q in 4:
				pit(q + 0.18, q + 0.82)
		"OR":
			tap([0, 1, 3]); pit(0.2, 1.8); orb(1, 0.6); spikes(3.5, 1)
		"OR2":
			tap([0, 1, 2]); pit(0.2, 2.8); orb(1, 0.6); orb(2, 0.6)
		"PD":
			_o(Sim.PAD, 0.5, 0); block(1.02, 1.45, 0, 3); tap([3]); spikes(3.5, 1)
		"PP":
			_o(Sim.PAD, 0.5, 0); block(1.3, 2.9, 0, 3); tap([2]); spikes(2.5, 1, 3.0)
		"BL":
			tap([0, 2]); ball(0.5); ball(2.5)
		"BL4":
			tap([0, 1, 2, 3])
			for q in 4:
				ball(q + 0.5)
		"SW":
			tap([1, 3]); saw(1.5, 0.45, 2.4); saw(3.5, 0.45, 2.4)
		"SU":
			saw(1.0, 3.5, -2.7); saw(1.6, 3.5, -2.7); tap([2]); spikes(2.5, 1); saw(3.6, 3.5, -2.7)
		"CR":
			block(0.3, 2.6, 2.7, 1); spike_row(0.4, 2.5, 2.7, true); tap([3]); spikes(3.5, 1)
		"DJ":
			portal(0.0, "dj"); tap([1, 1.5, 3]); block(1.82, 2.15, 0, 3); portal(2.85, "djoff"); spikes(3.5, 1)
		"GO":
			tap([0, 1, 2, 3]); zone(-0.3, 4.0, GH)
			orb(0, 0.5, false, Sim.GORB); orb(1, GH - 0.5, false, Sim.GORB); orb(2, 0.5, false, Sim.GORB); orb(3, GH - 0.5, false, Sim.GORB)
			spike_row(0.6, 1.5); spike_row(1.6, 2.5, GH, true); spike_row(2.6, 3.5)
		"BB":
			tap([0, 1, 3]); ball(0.5, 0.5, 4); ball(1.5, 0.5, 4); ball(3.5, 0.5, 4)
		"BB2":
			tap([0, 1, 2, 3])
			for q in 4:
				ball(q + 0.5, 0.5, 4 if q % 2 else 5)
		"K":
			tap([0, 1, 3]); pit(0.2, 1.8); orb(1, 0.6, true); ball(3.5, 0.5, 4)
		"KK":
			tap([0, 1, 2]); pit(0.2, 2.8); orb(1, 0.6, true); orb(2, 0.6, true)
		"KKK":
			tap([0, 1, 2, 3]); pit(0.2, 3.8)
			for q in 3:
				orb(q + 1, 0.6, true)
		_:
			digits(t, 0.0)
	adv(4)

func _fly(t: String) -> void:
	var balls := t.begins_with("FB")
	var parts := t.split(":")[1].split(";")
	var c := parts[0].split(" ")
	var gap := float(parts[1]) if parts.size() > 1 else 3.2
	var n := c.size() + 2
	portal(0.0, "fly")
	zone(-0.2, n - 0.9, FH)
	path.append(Vector2(cb, 0.5))
	for q in c.size():
		if c[q].begins_with("*"):    # premio fuori rotta: *altezza,nome
			var eg := c[q].substr(1).split(",")
			_o(Sim.EGG, q + 1.0, float(eg[0])).k = eg[1]
			continue
		if c[q] == "-":
			continue
		var y := float(c[q])
		var b := q + 1.0
		path.append(Vector2(cb + b, y))
		if balls:
			balls_air = true
			ball(b, y - 2.1, 2.0); ball(b, y + 2.1, 2.0)
			balls_air = false
		else:
			var hw := 0.5 / v
			if y - gap * 0.5 > 0.05:
				block(b - hw, b + hw, 0, y - gap * 0.5)
			if y + gap * 0.5 < FH - 0.05:
				block(b - hw, b + hw, y + gap * 0.5, FH - y - gap * 0.5)
	path.append(Vector2(cb + n - 1.3, 1.6))
	portal(n - 1.3, "run")
	adv(n)
