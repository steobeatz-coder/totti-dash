class_name Looks
extends RefCounted
## Catalogo delle personalizzazioni e condizioni di sblocco.

const ALL := {
	skin = [
		{id = "capitano", n = "ER CAPITANO", c = ["free"], u = ""},
		{id = "cubo", n = "ER CUBO", c = ["egg", "cubo"], u = "Segreto ne IL CAPITANO: una sfera che nun serve a gnente..."},
		{id = "pixel", n = "TOTTI 8-BIT", c = ["egg", "pixel"], u = "Segreto in DERBY ETERNO: nun tutte le spine so' vere"},
		{id = "gladiatore", n = "ER GLADIATORE", c = ["lvl", "l3"], u = "Completa SPQR"},
		{id = "robot", n = "TOTTI ROBOT", c = ["egg", "robot"], u = "Segreto in ER PUPONE: un portale verde, e poi su su su"},
		{id = "fantasma", n = "ER FANTASMA", c = ["egg", "fantasma"], u = "Segreto ne IL CUCCHIAIO: vola ndo' nun passa nessuno"},
		{id = "vulcano", n = "CORE DE LAVA", c = ["egg", "vulcano"], u = "Segreto in SPQR: sotto Roma c'e' n'artra Roma. Cascace!"},
		{id = "imperatore", n = "IMPERATORE", c = ["lvl", "l7"], u = "Completa ROMA CAPUT MUNDI"},
		{id = "oro", n = "TUTTO D'ORO", c = ["lvl", "l8"], u = "Completa TOTTI DASH 2027"},
		{id = "spaziale", n = "ER MARZIANO", c = ["secret"], u = "Easter egg: insisti cor Capitano ner menu..."},
		{id = "ragno", n = "RAGNO DE ROMA", c = ["lvl", "l9"], u = "Completa ER RAGNO"},
		{id = "suppli", n = "ER SUPPLI'", c = ["egg", "suppli"], u = "Segreto in ER TOPO LAZIALE: tocca lo spuntino ner filmato"},
	],
	trail = [
		{id = "gr", n = "GIALLOROSSA", c = ["free"], u = "", col = ["f7b41c", "c81e33"]},
		{id = "no", n = "NESSUNA", c = ["free"], u = "", col = []},
		{id = "tri", n = "TRICOLORE", c = ["lvl", "l2"], u = "Completa DERBY ETERNO", col = ["2aa84a", "ffffff", "e03a3a"]},
		{id = "neon", n = "NEON", c = ["jumps", 500], u = "Fai 500 salti", col = ["27e8ff", "ff2d8e"]},
		{id = "arco", n = "ARCOBALENO", c = ["lvl", "l5"], u = "Completa IL CUCCHIAIO", col = ["ff4a4a", "ff9f1c", "ffe03a", "4fe07a", "3cb4ff", "b45aff"]},
		{id = "oro", n = "ORO COLATO", c = ["surv", 500], u = "500 m in Sopravvivenza", col = ["fff6c0", "ffd93c", "d9971c"]},
	],
	part = [
		{id = "star", n = "STELLE", c = ["free"], u = "", i = 1},
		{id = "ball", n = "PALLONI", c = ["lvl", "l1"], u = "Completa IL CAPITANO", i = 2},
		{id = "pizza", n = "PIZZA AR TAJO", c = ["tries", 50], u = "Fai 50 tentativi", i = 4},
		{id = "heart", n = "CORE DE ROMA", c = ["tries", 150], u = "Fai 150 tentativi", i = 3},
		{id = "laurel", n = "ALLORO", c = ["lvl", "l3"], u = "Completa SPQR", i = 5},
		{id = "coin", n = "SESTERZI", c = ["surv", 250], u = "250 m in Sopravvivenza", i = 7},
	],
	anim = [
		{id = "std", n = "CLASSICO", c = ["free"], u = ""},
		{id = "flip", n = "CAPRIOLA", c = ["jumps", 150], u = "Fai 150 salti"},
		{id = "spoon", n = "CUCCHIAIO", c = ["lvl", "l5"], u = "Completa IL CUCCHIAIO"},
		{id = "twist", n = "AVVITAMENTO", c = ["lvl", "l4"], u = "Completa ER PUPONE"},
	],
}

## Skin aggiunte dal codice: quella segreta e le tre create dal giocatore.
static func list(cat: String) -> Array:
	var l: Array = ALL[cat].duplicate()
	if cat == "skin" and Save.d.dlc:
		l.append({id = "skater", n = "ER PISCHELLO", c = ["free"], u = ""})
		for q in Save.d.custom.size():
			l.append({id = "custom%d" % q, n = "SKIN MIA %d" % (q + 1), c = ["free"], u = ""})
	return l

static func cur(cat: String) -> Dictionary:
	var l: Array = list(cat)
	var e: Dictionary = l[clampi(int(Save.d[cat]), 0, l.size() - 1)]
	return e if Save.ok(e.c) else l[0]

const ORDER := ["capitano", "cubo", "pixel", "gladiatore", "robot", "fantasma", "vulcano", "imperatore", "oro", "spaziale", "ragno", "suppli", "skater"]
## Ritratto fermo (dal foglio leggero, senza caricare la skin intera).
static func portrait(o: CanvasItem, id: String, r: Rect2, col := Color.WHITE) -> void:
	var i := ORDER.find(id)
	if i >= 0:
		o.draw_texture_rect_region(Art.t("cards"), r, Rect2(i % 4 * 256, i / 4 * 256, 256, 256), col)
	else:
		Art.big(o, Art.t("big_" + id), 0, r, col)
