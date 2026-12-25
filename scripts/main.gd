extends Node
## Gestione schermate e transizione a iride.
var screen: Node
var cover := ColorRect.new()
var busy := false

func _ready() -> void:
	get_tree().set_auto_accept_quit(true)
	Input.use_accumulated_input = false
	randomize()
	var cl := CanvasLayer.new()
	cl.layer = 100
	add_child(cl)
	cover.set_anchors_preset(Control.PRESET_FULL_RECT)
	cover.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sh := Shader.new()
	sh.code = "shader_type canvas_item;uniform float r=1.0;uniform vec2 s=vec2(640.,360.);void fragment(){vec2 p=(floor(UV*s/6.)*6.-s*.5);float a=atan(p.y,p.x);float d=length(p)/length(s*.5);float e=r+.05*cos(a*5.+r*6.)*step(.01,r);COLOR=vec4(mix(vec3(.64,.09,.17),vec3(.97,.7,.11),step(d,e+.06)),step(e,d));}"
	var m := ShaderMaterial.new()
	m.shader = sh
	cover.material = m
	cl.add_child(cover)
	_iris(1.2)
	show_screen(Menu.new())
	if OS.get_cmdline_user_args().has("--test"):       # solo sviluppo: i test non sono inclusi nell'APK
		add_child(load("res://tests/driver.gd").new())

func _iris(v: float) -> void:
	(cover.material as ShaderMaterial).set_shader_parameter("r", v)
	(cover.material as ShaderMaterial).set_shader_parameter("s", cover.size if cover.size.x > 0 else Vector2(640, 360))
	cover.visible = v < 1.19

func show_screen(n: Node) -> void:
	if screen:
		screen.queue_free()
	screen = n
	n.set("main", self)
	add_child(n)

func go(make: Callable) -> void:
	if busy:
		return
	busy = true
	var t := create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	t.tween_method(_iris, 1.2, 0.0, 0.26)
	t.tween_callback(func():
		get_tree().paused = false
		show_screen(make.call()))
	t.tween_interval(0.05)
	t.tween_method(_iris, 0.0, 1.2, 0.3)
	t.tween_callback(func(): busy = false)

func play(mode: String, idx: int) -> void:
	go(func():
		var g := Game.new()
		g.mode = mode
		g.idx = idx
		return g)

func menu(page := "home", arg := 0) -> void:
	go(func():
		var m := Menu.new()
		m.page = page
		m.arg = arg
		return m)

func _notification(w: int) -> void:
	if w == NOTIFICATION_WM_GO_BACK_REQUEST and screen and screen.has_method("back"):
		screen.back()
	elif w == NOTIFICATION_APPLICATION_PAUSED:
		Save.save_all()
		if screen and screen.has_method("app_paused"):
			screen.app_paused()

func _unhandled_key_input(e: InputEvent) -> void:
	if e.is_pressed() and not e.is_echo() and e.keycode == KEY_ESCAPE and screen.has_method("back"):
		screen.back()
