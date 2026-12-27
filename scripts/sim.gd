class_name Sim
extends RefCounted
## Simulazione deterministica del gioco. Il tempo e' misurato in BATTITI musicali:
## un salto dura esattamente 1 battito, quindi ostacoli e musica restano allineati.

const SPB := 64                  # passi di simulazione per battito
const DT := 1.0 / SPB
const JUMP_V := 8.8              # 4h/T  con h=2.2 caselle, T=1 battito
const JUMP_G := 17.6             # 8h/T^2
const DT_V := 12.8               # raddoppio: h=1.6, T=0.5
const DT_G := 51.2
const FLY_A := 11.0
const FLY_VMAX := 4.6
const CAVE_Y := -1.6             # pavimento dei passaggi sotterranei
const ROLL_G := 40.0             # modalita' palla: la gravita' si inverte in mezzo battito

enum {SPIKE, BLOCK, PAD, ORB, GORB, SAW, BALL, PORTAL, ROPE, EGG}

class Obj:
	var t := 0
	var x := 0.0      # sinistra (BLOCK) o centro
	var y := 0.0
	var w := 0.0
	var h := 0.0
	var k := ""
	var a := 0.0      # ampiezza / velocita'
	var bm := 0.0     # battito di incontro
	var inv := false
	var boss := false
	var used := false
	var i := 0             # numero del pugno (braccio destro/sinistro)
	var gone := false       # distrutto da un pallone (non colpisce piu')
	var seen_gone := false  # l'esplosione si e' gia' vista
	var used_at := -99.0

var lv: LevelData
var i := 0
var beat := 0.0
var px := 0.0
var y := 0.5
var vy := 0.0
var grav := 1
var fly := false
var ball := false       # palla: tocco = inverti gravita'
var spider := false     # ragno: tocco = teletrasporto sull'altra superficie
var rope: Obj = null    # corda a cui si e' appesi
var rope_l := 0.0        # altezza e x della presa
var rope_x := 0.0
var jump_from := 0.0    # per il disegno del filo
var jump_beat := -9.0
var dbl := false        # raddoppio
var dj := false         # doppio salto
var air := false        # secondo salto disponibile
var grounded := true
var since := 0          # passi da quando ha lasciato il suolo
var buf := 0
var dead := false
var won := false
var killer := ""
var kicks := 0
var lo := 0
var seg := 0
var pit_lo := 0
var zone_lo := 0
var events: Array[String] = []

func _init(l: LevelData) -> void:
	lv = l

func press() -> void:
	buf = 9

func snapshot() -> Dictionary:
	return {i = i, y = y, vy = vy, grav = grav, fly = fly, ball = ball, spider = spider, dbl = dbl, dj = dj, air = air, grounded = grounded, kicks = kicks}

func restore(s: Dictionary) -> void:
	i = s.i; y = s.y; vy = s.vy; grav = s.grav; fly = s.fly; ball = s.ball; spider = s.spider; rope = null; dbl = s.dbl; dj = s.dj; air = s.air
	grounded = s.grounded; kicks = s.kicks
	since = 0; buf = 0; dead = false; won = false; lo = 0; seg = 0; pit_lo = 0; zone_lo = 0
	beat = i * DT
	px = lv.x_at(beat)
	for o in lv.objs:
		o.used = o.t == PORTAL and o.x <= px
		o.used_at = -99.0
	events.clear()

func ceiling() -> float:
	while zone_lo < lv.zones.size() and lv.zones[zone_lo].y < px - 0.4:
		zone_lo += 1
	if zone_lo < lv.zones.size() and lv.zones[zone_lo].x <= px + 0.4:
		return lv.zones[zone_lo].z
	return -1.0

func over_pit() -> bool:
	while pit_lo < lv.pits.size() and lv.pits[pit_lo].y < px - 0.4:
		pit_lo += 1
	return pit_lo < lv.pits.size() and lv.pits[pit_lo].x < px - 0.4 and lv.pits[pit_lo].y > px + 0.4

static func obj_pos(o: Obj, b: float) -> Vector2:
	if o.t == SAW:
		return Vector2(o.x, o.y + o.a * (1.0 - cos(PI * (b - o.bm))) * 0.5)
	if o.t == BALL and o.k == "slam":        # pugno: cala dall'alto, resta a terra, si rialza
		var z := 0.0
		if b < o.bm - 1.0:
			z = clampf((o.bm - 1.0 - b) / 0.3, 0.0, 1.0)
		elif b > o.bm + 0.4:
			z = clampf((b - o.bm - 0.4) / 0.35, 0.0, 1.0)
		return Vector2(o.x, o.y + z * z * 9.0)
	if o.t == BALL:
		return Vector2(o.x - o.a * (b - o.bm), o.y)
	return Vector2(o.x, o.y)

## Punta della corda: oscilla a tempo, a sinistra sul battito in cui va presa.
static func rope_end(o: Obj, b: float) -> Vector2:
	var dx := -o.a * cos(PI * maxf(0.0, b - o.bm))      # aspetta ferma, poi dondola
	var l2 := o.a * o.a + (o.y - o.h) * (o.y - o.h)
	return Vector2(o.x + dx, o.y - sqrt(l2 - dx * dx))

## Distrugge i prossimi n ostacoli. Spine attaccate e varchi del volo contano uno.
func smash(n: int) -> Array:
	var groups := []
	var last: Obj = null
	for q in range(lo, lv.objs.size()):
		var o := lv.objs[q]
		if o.gone or o.k in ["fake", "safe"] or not o.t in [SPIKE, BLOCK, SAW, BALL] or o.x + o.w < px + 0.8:
			continue
		var same := last != null and ((o.t == SPIKE and last.t == SPIKE and o.inv == last.inv and o.x - last.x < 1.1) or (o.t == BLOCK and last.t == BLOCK and absf(o.x - last.x) < 0.05))
		if not same:
			if groups.size() >= n:
				break
			groups.append([])
		groups[-1].append(o)
		o.gone = true
		last = o
	for g in groups:             # cio' che poggia su un blocco distrutto cade con lui
		for b in g.duplicate():
			if b.t == BLOCK:
				for o in lv.objs:
					if not o.gone and o.t == SPIKE and o.y > 0.1 and o.x > b.x - 0.5 and o.x < b.x + b.w + 0.5 and (absf(o.y - b.y - b.h) < 0.1 or absf(o.y - b.y) < 0.1):
						o.gone = true
						g.append(o)
	return groups

func die(why: String) -> void:
	if not dead:
		dead = true
		killer = why
		events.append("die")

func step(hold: bool) -> void:
	if dead or won:
		return
	i += 1
	beat = i * DT
	while seg + 1 < lv.speeds.size() and lv.speeds[seg + 1].x <= beat:
		seg += 1
	var sp: Vector3 = lv.speeds[seg]
	px = sp.y + (beat - sp.x) * sp.z
	if beat >= lv.win_beat:
		won = true
		events.append("win")
		return
	var ceil_h := ceiling()
	# --- moto
	var g := DT_G if dbl else (ROLL_G if ball else JUMP_G)
	if rope != null:
		var dx := px - rope.x
		var k := clampf((px - rope_x) / max(0.5, rope.x + rope.a - rope_x), 0.0, 1.0)
		y = lerpf(rope_l, rope.h, k) - sin(PI * k) * 1.35      # dondolo profondo
		vy = 0.0
		if dx > rope.a + 1.5:      # troppo tardi: la corda finisce
			rope = null; since = 99; air = false
	elif fly:
		var a := FLY_A if hold else -FLY_A
		var nv: float = clamp(vy + a * DT, -FLY_VMAX, FLY_VMAX)
		y += (vy + nv) * 0.5 * DT
		vy = nv
	else:
		y += vy * DT - 0.5 * g * grav * DT * DT
		vy -= g * grav * DT
		if vy * grav < -16.0:
			vy = -16.0 * grav
	# --- superfici
	var was := grounded
	grounded = false
	if fly:
		if y < 0.5:
			y = 0.5; vy = max(vy, 0.0); grounded = true
		if ceil_h > 0.0 and y > ceil_h - 0.5:
			y = ceil_h - 0.5; vy = min(vy, 0.0)
	elif grav == 1:
		if y - 0.5 <= 0.0001:
			if not over_pit():
				if y - 0.5 > -0.35 and vy <= 0.0:
					_land(0.5)
				elif y - 0.5 <= -0.35:
					die("buca")
			elif lv.in_cave(px):        # sotto Roma: un pavimento segreto
				if y - 0.5 <= CAVE_Y and vy <= 0.0:
					_land(CAVE_Y + 0.5)
			elif y < -1.2:
				die("buca")
	else:
		if ceil_h > 0.0:
			if y + 0.5 >= ceil_h - 0.0001 and vy >= 0.0:
				_land(ceil_h - 0.5)
		elif y > 13.0:
			die("cielo")
	if dead:
		return
	# --- oggetti
	var objs := lv.objs
	while lo < objs.size() and objs[lo].x + objs[lo].w < px - 8.0:
		lo += 1
	var j := lo
	var n := objs.size()
	var lim := px + 4.0
	var orb: Obj = null
	var grab: Obj = null
	while j < n:
		var o := objs[j]
		j += 1
		if o.x > lim:
			break
		if o.gone:
			continue
		match o.t:
			BLOCK:
				if px + 0.4 > o.x and px - 0.4 < o.x + o.w:
					var top := o.y + o.h
					if fly:
						if y - 0.5 < top and y - 0.5 > top - 0.35 and vy <= 0.0:
							y = top + 0.5; vy = 0.0; grounded = true
						elif y + 0.5 > o.y and y + 0.5 < o.y + 0.35 and vy >= 0.0:
							y = o.y - 0.5; vy = 0.0
					elif grav == 1:
						if y - 0.5 <= top + 0.0001 and y - 0.5 > top - 0.35 and vy <= 0.0:
							_land(top + 0.5)
					else:
						if y + 0.5 >= o.y - 0.0001 and y + 0.5 < o.y + 0.35 and vy >= 0.0:
							_land(o.y - 0.5)
					if px + 0.3 > o.x and px - 0.3 < o.x + o.w and y + 0.28 > o.y and y - 0.28 < top:
						die("muro")
			SPIKE:
				if o.k != "fake" and absf(o.x - px) < 0.52:
					var y0 := o.y - 0.7 if o.inv else o.y
					if y + 0.42 > y0 and y - 0.42 < y0 + 0.7:
						die("spina")
			SAW, BALL:
				var p := obj_pos(o, beat)
				if absf(p.x - px) < 1.2:
					var dx: float = max(absf(p.x - px) - 0.34, 0.0)
					var dy: float = max(absf(p.y - y) - 0.42, 0.0)
					var r := 0.55 if o.t == SAW or o.k != "" else 0.42
					if dx * dx + dy * dy < r * r:
						die("lama" if o.t == SAW else "pallone")
			PAD:
				if not o.used and absf(o.x - px) < 0.7 and absf((y - 0.5) - o.y) < 0.4:
					o.used = true; o.used_at = beat
					# lancio calcolato dal centro del pad: atterraggio sempre a tempo
					vy = JUMP_V * 1.5; grounded = false; since = 99; air = true
					events.append("pad")
			ORB, GORB:
				if not o.used and absf(o.x - px) < 1.0 and absf(o.y - y) < 1.25:
					if orb == null or absf(orb.x - px) > absf(o.x - px):
						orb = o
			EGG:
				if not o.used and absf(o.x - px) < 0.75 and absf(o.y - y) < 0.95:
					o.used = true; o.used_at = beat
					events.append("egg:" + o.k)
			ROPE:
				if not o.used and rope == null and not grounded:
					var e := rope_end(o, beat)
					if absf(e.x - px) < 1.15 and absf(e.y - y) < 2.4:
						grab = o
			PORTAL:
				if not o.used and o.x <= px:
					o.used = true; o.used_at = beat
					_portal(o.k)
	if dead:
		return
	# --- comandi
	if grounded:
		since = 0
		air = true
		if not was:
			events.append("land")
	else:
		since += 1
	if rope != null:
		if buf > 0 and beat - rope.used_at < 0.3:
			buf = 0                 # tocco dato mentre la si prendeva: ignorato
		elif buf > 0:
			rope = null; buf = 0; since = 99; grounded = false; air = true
			vy = JUMP_V
			events.append("jump")
	elif grab != null:              # la corda si prende da sola
		rope = grab; grab.used = true; grab.used_at = beat; buf = 0
		rope_l = y; rope_x = px
		vy = 0.0
		events.append("grab")
	elif ball or spider:
		if buf > 0 and grounded:
			buf = 0; grav = -grav; vy = 0.0
			if spider:
				jump_from = y; jump_beat = beat
				y = ceil_h - 0.5 if grav == -1 and ceil_h > 0.0 else 0.5
				events.append("zip")
			else:
				grounded = false; since = 99
				events.append("roll")
	elif buf > 0 and orb != null:
		orb.used = true; orb.used_at = beat; buf = 0; grounded = false; since = 99; air = true
		if orb.t == GORB:
			grav = -grav; vy = 0.0
			events.append("gorb")
		else:
			vy = JUMP_V * grav
			if orb.boss:
				kicks += 1
				events.append("kick")
			else:
				events.append("orb")
	elif not fly:
		if (buf > 0 or hold) and (grounded or (since <= 4 and vy * grav <= 0.0 and buf > 0)):
			vy = (DT_V if dbl else JUMP_V) * grav
			grounded = false; since = 99; buf = 0
			events.append("jump")
		elif buf > 0 and dj and air and not grounded:
			vy = JUMP_V * grav
			air = false; buf = 0; since = 99
			events.append("jump2")
	if buf > 0:
		buf -= 1

func _land(ny: float) -> void:
	y = ny
	vy = 0.0
	grounded = true

func _portal(k: String) -> void:
	events.append("portal:" + k)
	match k:
		"grav": grav = -1; vy = 0.0
		"norm": grav = 1; vy = 0.0
		"fly": fly = true; vy = 3.0; grav = 1; dbl = false
		"ball": ball = true; spider = false; dbl = false
		"spider": spider = true; ball = false; dbl = false
		"run":
			if ball or spider:
				grav = 1; vy = 0.0
			fly = false; ball = false; spider = false; vy = min(vy, 0.0)
		"dj": dj = true
		"djoff": dj = false
		"dt": dbl = true
		"dtoff": dbl = false

## Pilota automatico: suona i tocchi "perfetti" previsti dallo spartito del livello.
var tap_i := 0
func autoplay(shift := 0.0) -> bool:
	var b := (i + 1) * DT
	if fly:
		return y + vy * 0.23 < lv.fly_target(b + 0.12)
	while tap_i < lv.taps.size() and lv.taps[tap_i] + shift < b - 0.0001:
		press()
		tap_i += 1
	return false
