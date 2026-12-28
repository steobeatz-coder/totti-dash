extends Node
## Progressi, record, skin e impostazioni (user://totti_dash.cfg).

var path := "user://totti_dash.cfg"
var d := {}

const DEF := {
	best = {}, practice = {}, done = {}, attempts = {}, jumps = 0, deaths = 0, survival = [], secret = false, dlc = false, custom = [], eggs = {}, ver = 1, last = 0, seen = [], medals = {},
	skin = 0, trail = 0, part = 0, anim = 0,
	music = 0.8, sfx = 0.9, offset = 0, shake = true, lowfx = false, fast = false, vibra = true}

func _ready() -> void:
	if Demo.on:
		path = "user://totti_dash_demo.cfg"
	load_all()

func load_all() -> void:
	d = DEF.duplicate(true)
	var c := ConfigFile.new()
	if c.load(path) == OK:
		for k in DEF:
			var val = c.get_value("s", k, null)
			if val != null and (typeof(val) == typeof(DEF[k]) or (typeof(val) in [TYPE_INT, TYPE_FLOAT] and typeof(DEF[k]) in [TYPE_INT, TYPE_FLOAT])):
				d[k] = val
	if d.ver < 2:                  # 1.4: nuova maglia in elenco, le skin del codice slittano di uno
		if d.dlc and int(d.skin) >= 11:
			d.skin = int(d.skin) + 1
		d.ver = 2

func save_all() -> void:
	var c := ConfigFile.new()
	for k in d:
		c.set_value("s", k, d[k])
	c.save(path)

func best(id: String, practice := false) -> int:
	return int((d.practice if practice else d.best).get(id, 0))

func report(id: String, pct: int, practice: bool) -> bool:
	var t: Dictionary = d.practice if practice else d.best
	var rec := pct > int(t.get(id, 0))
	if rec:
		t[id] = pct
	if pct >= 100 and not practice:
		d.done[id] = true
	return rec

func add_survival(m: int) -> int:
	var l: Array = d.survival
	var e := {m = m, day = Time.get_date_string_from_system()}
	var pos := 0
	while pos < l.size() and int(l[pos].m) >= m:
		pos += 1
	l.insert(pos, e)
	if l.size() > 10:
		l.resize(10)
	save_all()
	return pos if pos < 10 else -1

func survival_best() -> int:
	return int(d.survival[0].m) if d.survival.size() > 0 else 0

func total_attempts() -> int:
	var s := 0
	for k in d.attempts:
		s += int(d.attempts[k])
	return s

func ok(c: Array) -> bool:
	match c[0]:
		"free": return true
		"lvl": return d.done.has(c[1])
		"all":
			return d.done.size() >= 8
		"tries": return total_attempts() >= c[1]
		"jumps": return d.jumps >= c[1]
		"surv": return survival_best() >= c[1]
		"secret": return d.secret
		"egg": return d.eggs.has(c[1])
	return false

func new_unlocks() -> Array:
	var r := []
	for cat in Looks.ALL:
		for e in Looks.ALL[cat]:
			var key: String = cat + e.id
			if e.c[0] != "free" and ok(e.c) and not d.seen.has(key):
				d.seen.append(key)
				r.append(e.n)
	return r
