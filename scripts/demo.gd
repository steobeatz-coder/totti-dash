class_name Demo
extends RefCounted
## Versione demo: si attiva con la caratteristica "demo" nel preset di esportazione.
const LEVELS := [0, 1, 4]
const DRILLS := 5
const MSG := "NEL GIOCO COMPLETO, DAL 30 DICEMBRE!"
static var on: bool = OS.has_feature("demo") or OS.get_cmdline_user_args().has("--demo")
static func level_ok(i: int) -> bool:
	return not on or i in LEVELS
static func next(i: int) -> int:
	for l in LEVELS:
		if l > i:
			return l
	return -1
