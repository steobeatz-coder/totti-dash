class_name Codes
extends RefCounted
## I codici non sono scritti da nessuna parte: qui c'e' solo l'impronta (SHA-256 ripetuto).
const SALT := "er-cucchiaio-2027|"
const KNOWN := {"a065a0c9d85aa4a31761a70b187167a9dc5e8f3a4a6dd40b9ed76644f50384df": "dlc"}

static func check(s: String) -> String:
	var h := (SALT + s).to_utf8_buffer()
	var c := HashingContext.new()
	for q in 20000:
		c.start(HashingContext.HASH_SHA256)
		c.update(h)
		h = c.finish()
	return KNOWN.get(h.hex_encode(), "")
