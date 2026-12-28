class_name Painter
extends RefCounted
## Skin create dal giocatore: una base bianca gia' illuminata + due maschere (3 zone ciascuna),
## colorate dalla scheda grafica. Gli accessori sono fogli a parte disegnati sopra.
const PARTS := ["shirt", "trim", "shorts", "socks", "hair", "skin"]
const NAMES := ["MAGLIA", "BORDI E 10", "PANTALONCINI", "CALZETTONI", "CAPELLI", "PELLE", "ACCESSORIO"]
const ACC := ["CERCHIETTO", "ELMO", "ALLORO", "CAPPELLO", "CORONA", "VISORE"]
const COLS := ["9b1426", "e0304a", "ff7a5a", "f07c1c", "f7b41c", "ffe066", "b8f03c", "4fe07a", "25b35b", "1a7a6a", "27e8ff", "3cb4ff", "1f63cf", "24307a", "8b5cf6", "5a1a9a", "ff4fc3", "f4efe6", "aab4c8", "5a5a6e", "24222e", "6b3f1d", "e8ab7c", "a86a44"]
const CODE := "shader_type canvas_item;
render_mode unshaded, blend_disabled;
uniform sampler2D m1 : filter_linear;
uniform sampler2D m2 : filter_linear;
uniform vec3 c0; uniform vec3 c1; uniform vec3 c2; uniform vec3 c3; uniform vec3 c4; uniform vec3 c5;
void fragment(){
	vec4 b = texture(TEXTURE, UV);
	vec3 a = texture(m1, UV).rgb;
	vec3 d = texture(m2, UV).rgb;
	float k = max(1.0, a.r + a.g + a.b + d.r + d.g + d.b);
	a /= k; d /= k;
	vec3 t = c0 * a.r + c1 * a.g + c2 * a.b + c3 * d.r + c4 * d.g + c5 * d.b + vec3(max(0.0, 1.0 - a.r - a.g - a.b - d.r - d.g - d.b));
	COLOR = vec4(b.rgb * t, b.a);
}"
static var sheets := {}      # "big_custom0" -> texture pronta

static func blank() -> Dictionary:
	return {shirt = 0, trim = 4, shorts = 17, socks = 0, hair = 21, skin = 22, acc = 0}

static func get_sheet(n: String) -> Texture2D:
	return sheets.get(n)

static func forget(i: int) -> void:
	for k in ["totti_custom%d" % i, "big_custom%d" % i]:
		sheets.erase(k); Art.c.erase(k)

## Costruisce la scena di colorazione dentro un viewport nascosto.
static func _view(c: Dictionary, kind: String, sz: Vector2i, cell := Rect2()) -> SubViewport:
	var v := SubViewport.new()
	v.transparent_bg = true
	v.disable_3d = true
	v.size = sz
	v.render_target_update_mode = SubViewport.UPDATE_ONCE
	var base := Art.t("mk_%s_a" % kind)
	var full := base.get_size() if cell.size == Vector2.ZERO else cell.size
	for q in 2:
		var s := Sprite2D.new()
		s.centered = false
		s.texture = base if q == 0 else Art.t("mk_%s_acc%d" % [kind, int(c.acc)])
		s.scale = Vector2(sz) / full
		s.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		if cell.size != Vector2.ZERO:
			s.region_enabled = true; s.region_rect = cell
		if q == 0:
			var m := ShaderMaterial.new()
			var sh := Shader.new()
			sh.code = CODE
			m.shader = sh
			m.set_shader_parameter("m1", Art.t("mk_%s_m1" % kind))
			m.set_shader_parameter("m2", Art.t("mk_%s_m2" % kind))
			for p in PARTS.size():
				var k := Color(COLS[int(c[PARTS[p]])])
				m.set_shader_parameter("c%d" % p, Vector3(k.r, k.g, k.b))
			s.material = m
		v.add_child(s)
	return v

## Anteprima al volo nell'editor (tutto il foglio grande, cosi' continua a palleggiare).
static func live(o: Node, c: Dictionary, done: Callable) -> void:
	var tx := await _bake(o, c, "big")
	if is_instance_valid(o) and tx:
		done.call(tx)

static func _bake(o: Node, c: Dictionary, kind: String) -> Texture2D:
	var v := _view(c, kind, Vector2i(Art.t("mk_%s_a" % kind).get_size()))
	o.get_tree().root.add_child(v)
	for q in 2:
		await RenderingServer.frame_post_draw
	var im := v.get_texture().get_image()
	v.queue_free()
	if im == null or im.is_empty():
		return null
	im.generate_mipmaps()
	return ImageTexture.create_from_image(im)

## Prepara i fogli della skin personalizzata in uso prima di giocare.
static func prepare(o: Node) -> void:
	var id: String = Looks.cur("skin").id
	if not id.begins_with("custom"):
		return
	var i := int(id.right(1))
	if i >= Save.d.custom.size():
		return
	for kind in ["run", "big"]:
		var k := ("totti_" if kind == "run" else "big_") + id
		if not sheets.has(k):
			var tx := await _bake(o, Save.d.custom[i], kind)
			if tx:
				sheets[k] = tx
				Art.c.erase(k)
