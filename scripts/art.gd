class_name Art
extends RefCounted
static var c := {}
static func t(n: String) -> Texture2D:
	if not c.has(n) and n.contains("_custom"):
		c[n] = Painter.paint(Save.d.custom[int(n.right(1))], n.begins_with("big"))
	if not c.has(n):
		c[n] = load("res://assets/sprites/%s.png" % n)
	return c[n]
static func bg(n: String) -> Texture2D:
	var k := "bg/" + n
	if not c.has(k):
		c[k] = load("res://assets/bg/%s.png" % n)
	return c[k]
static var title: Font = load("res://assets/fonts/title.ttf")
static var body: Font = load("res://assets/fonts/body.ttf")
const ACC := ["ffffff", "f7b41c", "fff0c8", "ffe9a8", "ffd257", "9fd4ff", "ffc93c", "27e8ff", "b8f03c", "8ae04a"]
const AMB := ["ffffff", "ffcf5a", "fff0c0", "fff4e8", "f7b41c", "ffffff", "ff9a3c", "ff2d8e", "b8f03c", "8ae04a"]
