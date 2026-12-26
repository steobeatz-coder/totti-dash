class_name Roller
extends Control
## Rullino orizzontale: si trascina col dito, scatta sulla scheda piu' vicina, si tocca per scegliere.
signal changed(i: int)
signal chosen(i: int)
var count := 1
var gap := 150.0
var shrink := 0.3
var item: Callable            # item.call(rullino, indice, 0..1 vicinanza al centro)
var pos := 0.0
var target := 0
var cur := 0
var drag := false
var start_x := 0.0
var moved := 0.0
var vel := 0.0

static func make(parent: Node, r: Rect2, n: int, g: float, first: int, cb: Callable) -> Roller:
	var o := Roller.new()
	o.position = r.position; o.size = r.size
	o.count = n; o.gap = g; o.item = cb
	o.target = clampi(first, 0, n - 1); o.cur = o.target
	o.pos = o.target + 0.6       # entra scorrendo
	o.clip_contents = false
	o.mouse_filter = Control.MOUSE_FILTER_STOP
	parent.add_child(o)
	return o

func go(i: int) -> void:
	target = clampi(i, 0, count - 1)

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_LEFT:
			if e.pressed:
				drag = true; moved = 0.0; vel = 0.0
			elif drag:
				drag = false
				if absf(moved) < 10:
					var k := roundi((e.position.x - size.x / 2) / gap)
					if k == 0:
						chosen.emit(cur)
					else:
						go(cur + clampi(k, -3, 3))
				else:
					go(roundi(pos - vel * 0.12))
			accept_event()
		elif e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_DOWN, MOUSE_BUTTON_WHEEL_UP]:
			go(target + (1 if e.button_index == MOUSE_BUTTON_WHEEL_DOWN else -1))
	elif e is InputEventMouseMotion and drag:
		moved += e.relative.x
		vel = lerpf(vel, e.velocity.x / gap, 0.5)
		pos = clampf(pos - e.relative.x / gap, -0.4, count - 0.6)

func _process(dt: float) -> void:
	if not drag:
		pos = lerpf(pos, target, 1.0 - exp(-13.0 * dt))
	var c := clampi(roundi(pos), 0, count - 1)
	if c != cur:
		cur = c
		Snd.play("click", 1.5)
		changed.emit(cur)
	queue_redraw()

func _draw() -> void:
	var o := []
	for i in count:
		if absf(i - pos) < size.x / gap / 2 + 1.2:
			o.append(i)
	o.sort_custom(func(a, b): return absf(a - pos) > absf(b - pos))
	for i in o:
		var d: float = i - pos
		var near := clampf(1.0 - absf(d), 0.0, 1.0)
		var k := 1.0 - shrink * minf(absf(d), 1.0) - 0.05 * maxf(0.0, absf(d) - 1.0)
		draw_set_transform(Vector2(size.x / 2 + d * gap, size.y / 2 + absf(d) * 3.0), 0, Vector2(k, k))
		item.call(self, i, near)
	draw_set_transform(Vector2.ZERO)
