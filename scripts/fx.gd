class_name Fx
extends CanvasLayer
## Effetti a tutto schermo: bagliori, bordi scuri, colori, sbandata dell'immagine nei colpi.
## Con "effetti ridotti" (o se il telefono arranca) non viene usato.
const CODE := "shader_type canvas_item;
render_mode unshaded;
uniform sampler2D scr : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform float bloom = 0.5;
uniform float ab = 0.0;
uniform float grey = 0.0;
uniform float vig = 0.30;
uniform float zoomb = 0.0;
uniform vec3 tint = vec3(1.0);
void fragment() {
	vec2 uv = SCREEN_UV;
	vec2 d = uv - 0.5;
	vec3 c;
	if (ab > 0.002) {
		c = vec3(textureLod(scr, uv + d * ab * 0.045, 0.0).r, textureLod(scr, uv, 0.0).g, textureLod(scr, uv - d * ab * 0.045, 0.0).b);
	} else {
		c = textureLod(scr, uv, 0.0).rgb;
	}
	if (zoomb > 0.01) {
		c = mix(c, (textureLod(scr, uv - d * zoomb * 0.05, 1.5).rgb + textureLod(scr, uv - d * zoomb * 0.10, 2.0).rgb + textureLod(scr, uv - d * zoomb * 0.16, 2.5).rgb) / 3.0, min(1.0, dot(d, d) * 5.0));
	}
	vec3 b = textureLod(scr, uv, 3.0).rgb * 0.5 + textureLod(scr, uv, 4.5).rgb * 0.35 + textureLod(scr, uv, 6.0).rgb * 0.25;
	float m = max(b.r, max(b.g, b.b));
	c += b * smoothstep(0.55, 1.05, m) * bloom;
	c = mix(c, c * c * (3.0 - 2.0 * c), 0.28);
	float l = dot(c, vec3(0.3, 0.59, 0.11));
	c = mix(mix(vec3(l), c, 1.07), vec3(l) * vec3(1.0, 0.86, 0.88), grey);
	c *= tint * (1.0 - vig * smoothstep(0.16, 0.62, dot(d, d) * 1.35));
	COLOR = vec4(c, 1.0);
}"
var rect := ColorRect.new()
var mt := ShaderMaterial.new()
static var slow := false          # scende da solo se i fotogrammi calano
var acc := 0.0
var n := 0
var bad := 0
signal eased
static func on() -> bool:
	return not Save.d.lowfx and not Save.d.fast and not slow
func _init(l := 5) -> void:
	layer = l
	rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sh := Shader.new()
	sh.code = CODE
	mt.shader = sh
	rect.material = mt
	add_child(rect)
func _ready() -> void:
	refresh()
func refresh() -> void:
	visible = on()
func put(k: String, v: Variant) -> void:
	mt.set_shader_parameter(k, v)
## Se per due secondi i fotogrammi sono pochi spegne gli effetti pesanti e abbassa la risoluzione.
func watch(dt: float) -> void:
	if not visible or OS.has_feature("editor") or Engine.time_scale != 1.0:
		return
	if dt < 0.25:
		acc += dt; n += 1
	if acc > 2.0:
		bad = bad + 1 if n / acc < 45.0 else 0
		if bad >= 2:                  # quattro secondi di fila lenti: non e' un caso
			slow = true
			Save.d.fast = true
			refresh()
			quality()
			eased.emit()
		acc = 0.0; n = 0
## Risoluzione di disegno: piena, oppure 720p allargata quando si vuole andare veloci.
static func quality() -> void:
	var w := (Engine.get_main_loop() as SceneTree).root
	var low: bool = Save.d.fast or slow
	if low and w.size.y > 800:
		w.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
		w.content_scale_size = Vector2i(1280, 720)
		w.content_scale_factor = 2.0
	else:
		w.content_scale_mode = Window.CONTENT_SCALE_MODE_CANVAS_ITEMS
		w.content_scale_size = Vector2i(640, 360)
		w.content_scale_factor = 1.0
