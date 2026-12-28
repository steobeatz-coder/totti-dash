class_name Backdrop
extends Node2D
## Fondale 3D a strati: cielo, nuvole, lontano, medio, vicino. Tutto si muove a tempo di musica.
## Ogni strato passa allo shader (nel colore dei vertici): sfocatura, luce, saturazione.
var theme := "menu"
var scroll := 0.0
var beat := 0.0
var ground_y := 290.0
var dim := 0.0
var pan := Vector2.ZERO           # la telecamera del gioco sposta appena anche il fondo
var game := false
var pts: Array[Vector3] = []
var lights := Node2D.new()
const P := 960.0
const CODE := "shader_type canvas_item;
varying vec4 p;
void vertex(){ p = COLOR; }
void fragment(){
	vec4 c = texture(TEXTURE, UV, p.r * 5.0);
	float l = dot(c.rgb, vec3(0.3, 0.59, 0.11));
	float k = p.g * 2.0;
	if (k > 0.02) k = mix(k, max(k, 1.0), smoothstep(0.82, 1.0, l));      // sole e lampade restano accesi
	c.rgb = mix(vec3(l), c.rgb, p.b * 2.0) * k;
	COLOR = vec4(c.rgb, c.a * p.a);
}"
static var sh: Shader
# luce, saturazione, sfocatura per: cielo, nuvole, lontano, medio, vicino
const LOOK := {
	"0": [[.80, .98, 0.], [.86, .95, .1], [.86, .84, .22], [.74, .84, .13], [.62, .85, .08]],
	"1": [[.90, .95, 0.], [.72, .60, .2], [.72, .80, .28], [.62, .82, .16], [.50, .8, .10]],
	"2": [[.88, .92, 0.], [.92, .9, .1], [.80, .80, .24], [.68, .82, .14], [.58, .8, .08]],
	"3": [[.90, .95, 0.], [.92, .9, .1], [.80, .80, .24], [.66, .82, .14], [.58, .8, .08]],
	"4": [[1.25, 1.0, 0.], [1.0, 1.0, 0.], [1.5, 1.0, .16], [1.25, .95, .08], [.8, .9, .06]],
	"5": [[1.1, 1.0, 0.], [1.0, 1.0, 0.], [1.2, .95, .16], [1.0, .92, .08], [.8, .9, .06]],
	"6": [[.95, .95, 0.], [.85, .85, .1], [.90, .90, .16], [.76, .88, .08], [.6, .85, .06]],
	"7": [[1.05, 1.0, 0.], [1.0, 1.0, 0.], [.95, .92, .16], [.85, .9, .08], [.7, .9, .06]],
	"8": [[1.15, 1.0, 0.], [1.0, 1.0, 0.], [1.2, .92, .16], [1.02, .92, .08], [.7, .85, .06]],
	"9": [[1.1, .95, 0.], [1.0, 1.0, 0.], [1.1, .9, .16], [.95, .9, .08], [.7, .85, .06]],
	"menu": [[1.0, 1.0, 0.], [1.0, .95, .1], [.95, .92, .22], [.86, .92, .12], [.70, .9, .08]]}

func _ready() -> void:
	for q in 34:
		pts.append(Vector3(randf(), randf(), randf_range(0.4, 1.0)))
	if sh == null:
		sh = Shader.new()
		sh.code = CODE
	var m := ShaderMaterial.new()
	m.shader = sh
	material = m
	var a := CanvasItemMaterial.new()
	a.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	lights.material = a
	lights.draw.connect(_draw_lights)
	add_child(lights)

func set_theme(t: String) -> void:
	theme = t
	queue_redraw()

func _process(_dt: float) -> void:
	lights.queue_redraw()

func _par(l: Array, a := 1.0) -> Color:
	return Color(l[2], l[0] * 0.5, l[1] * 0.5, a)

func _strip(n: String, off: float, y: float, h: float, w: float, col: Color) -> void:
	var tx := Art.bg(n)
	if tx == null:
		return
	var x := -fposmod(off, P)
	while x < w:
		draw_texture_rect(tx, Rect2(x, y, P, h), false, col)
		x += P

func crowd() -> bool:
	return theme in ["0", "4", "5", "menu"]

func _draw() -> void:
	var v := get_viewport_rect().size
	var L: Array = LOOK[theme]
	var g := ground_y + pan.y
	var k := v.y - 70.0 + 14.0
	var pulse := exp(-4.0 * fposmod(beat, 1.0))
	draw_texture_rect(Art.bg(theme + "_sky"), Rect2(-20, -20, v.x + 40, maxf(k, 304.0) + 40), false, _par(L[0]))
	if theme == "7":
		draw_texture_rect(Art.bg("planet"), Rect2(v.x * 0.66 - scroll * 0.004, 6 + sin(beat * 0.2) * 3, 260, 170), false, Color(0.0, 0.5, 0.5, 1))
	_strip(theme + "_clouds", scroll * 0.03 + beat * 1.2 + pan.x * 0.2, maxf(4.0, g - 280.0) + pan.y * 0.3, 140, v.x, _par(L[1], 0.9))
	var c := crowd()
	var st := int(floor(beat)) % 2
	var jump := absf(sin(beat * PI)) * 1.5 if c else 0.0
	_strip(theme + ("_far" + ["0", "2"][st] if c else "_far"), scroll * 0.08 + pan.x * 0.3, g + 6 - 270 - jump, 270, v.x, _par(L[2]))
	if game:                          # aria: separa i piani
		var am := Color(Art.AMB[int(theme)]) if theme != "menu" else Color("f7b41c")
		_haze(v, g, am)
	_strip(theme + ("_mid" + ["0", "1", "2", "1"][int(floor(beat * 2.0)) % 4] if c else "_mid"), scroll * 0.2 + pan.x * 0.5, g + 6 - 270, 270, v.x, _par(L[3]))
	_strip(theme + "_near", scroll * 0.42 + pan.x * 0.8, g + 6 - 110, 110, v.x, _par(L[4]))
	if game:                          # velo: gli ostacoli devono staccare sempre dal fondo
		var gr := Art.t("grad")
		draw_texture_rect(gr, Rect2(-20, g - 230, v.x + 40, 236), false, Color(0, 0.0, 0.5, 0.52))
		if dim > 0:
			draw_texture_rect(gr, Rect2(-20, -v.y * 6, v.x + 40, v.y * 7.2), false, Color(0, 0.0, 0.5, dim))

func _haze(v: Vector2, g: float, _am: Color) -> void:
	draw_texture_rect(Art.t("grad"), Rect2(-20, g - 180, v.x + 40, 186), false, Color(0, 0.0, 0.5, 0.18))

## Luci sommate al fondo: fari, lucciole, scintille, fuochi d'artificio, stelle cadenti.
func _draw_lights() -> void:
	if Save.d.lowfx:
		return
	var o := lights
	var v := get_viewport_rect().size
	var g := ground_y + pan.y
	var pulse := exp(-4.0 * fposmod(beat, 1.0))
	var am := Color(Art.AMB[int(theme)]) if theme != "menu" else Color("ffd27a")
	var night := theme in ["4", "5", "menu", "7"]
	if night or theme == "0":          # fari dello stadio a tempo
		var b := Art.t("beam")
		for q in 5:
			var x := v.x * (0.08 + 0.21 * q)
			var a := sin(beat * 0.35 + q * 1.9) * 0.42
			var col := am if q % 2 == 0 or theme != "7" else Color("27e8ff")
			col.a = (0.15 if night else 0.06) * (0.55 + 0.45 * (pulse if int(beat) % 2 == q % 2 else 0.2)) * (1.0 if game else 1.25)
			o.draw_set_transform(Vector2(x, -16), a, Vector2.ONE)
			o.draw_texture_rect(b, Rect2(-62, 0, 124, 330), false, col)
		o.draw_set_transform(Vector2.ZERO)
	if theme in ["4", "5", "menu"]:    # fuochi d'artificio
		for q in 3:
			var per := 6.0
			var u := beat / per + q * 0.37
			var cyc := floorf(u)
			var f := (u - cyc) * per
			var sd := fposmod(sin(cyc * 12.9898 + q * 78.233) * 43758.5453, 1.0)
			var c0 := Vector2(v.x * (0.1 + 0.8 * sd), 26 + 70 * fposmod(sd * 7.7, 1.0))
			var col := [Color("ffd24a"), Color("ff4a5a") if theme != "5" else Color("6adcff"), Color("8affb0") if theme == "5" else Color("ffffff")][int(sd * 30) % 3] as Color
			if f < 0.6:
				o.draw_texture_rect(Art.t("glow"), Rect2(Vector2(c0.x, lerpf(g, c0.y, sqrt(f / 0.6))) - Vector2(5, 9), Vector2(10, 18)), false, col)
			elif f < 2.6:
				var e := (f - 0.6) / 2.0
				var rr := 46.0 * (1.0 - pow(1.0 - e, 3.0)) * (0.7 + 0.5 * sd)
				col.a = pow(1.0 - e, 1.4)
				if e < 0.12:
					o.draw_texture_rect(Art.t("glow"), Rect2(c0 - Vector2(70, 70), Vector2(140, 140)), false, Color(col.r, col.g, col.b, 0.8 * (1.0 - e / 0.12)))
				for n in 18:
					var an := n * TAU / 18 + sd * 6
					var rk := rr * (1.0 if n % 2 == 0 else 0.68)
					var pp := c0 + Vector2(cos(an), sin(an)) * rk + Vector2(0, e * e * 26)
					o.draw_texture_rect(Art.t("glow"), Rect2(pp - Vector2(5, 5), Vector2(10, 10)), false, col)
	if theme == "7" and fposmod(beat, 7.0) < 1.0:      # stella cadente
		var f := fposmod(beat, 7.0)
		var s0 := Vector2(v.x * (0.15 + 0.1 * (int(beat / 7.0) % 5)), 20) + Vector2(260, 90) * f
		o.draw_set_transform(s0, 0.333, Vector2.ONE)
		o.draw_texture_rect(Art.t("streak"), Rect2(-90, -2, 90, 4), false, Color(1, 1, 1, sin(f * PI)))
		o.draw_set_transform(Vector2.ZERO)
	var gl := Art.t("glow")
	for q in pts.size():               # pulviscolo, braci, lucciole, gocce
		var p := pts[q]
		var fall := {"6": -20.0, "1": -5.0, "9": 34.0, "4": 9.0, "5": 9.0, "menu": 9.0, "8": -4.0}.get(theme, 3.0) as float
		var x := fposmod(p.x * v.x - scroll * 0.3 * p.z + sin(beat * 0.5 + q) * 12.0, v.x + 20) - 10
		var y := fposmod(p.y * g + beat * fall * p.z, g)
		var c := am
		if theme in ["4", "menu"] and q % 2 == 0:
			c = Color("ff5a5a")
		var tw := 0.5 + 0.5 * sin(beat * (1.3 if theme != "1" else 0.8) + q * 2.4)
		c.a = 0.55 * p.z * (0.35 + 0.65 * tw)
		var s := (3.0 + p.z * 4.0) * (1.4 if theme in ["1", "6", "8"] else 1.0)
		if theme == "9":
			o.draw_texture_rect(gl, Rect2(x, y, 2.4, 9 * p.z + 3), false, c)
		else:
			o.draw_texture_rect(gl, Rect2(x - s, y - s, s * 2, s * 2), false, c)
	if game:                           # il fondo respira col colpo di cassa
		var a := am
		a.a = 0.10 * pulse
		o.draw_texture_rect(Art.t("grad"), Rect2(-20, g - 150, v.x + 40, 156), false, a)
