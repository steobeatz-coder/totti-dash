extends Node
## Musica ed effetti sonori.
var music := AudioStreamPlayer.new()
var pool: Array[AudioStreamPlayer] = []
var fx := {}
var pi := 0
var cur := ""

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(music)
	for n in ["jump", "pad", "orb", "portal", "death", "fail", "win", "click", "unlock", "check", "kick", "boom", "whistle"]:
		fx[n] = load("res://assets/sfx/%s.wav" % n)
	for q in 8:
		var p := AudioStreamPlayer.new()
		add_child(p)
		pool.append(p)
	volumes()

func volumes() -> void:
	music.volume_db = linear_to_db(max(Save.d.music, 0.0001))
	for p in pool:
		p.volume_db = linear_to_db(max(Save.d.sfx, 0.0001))

func play(n: String, pitch := 1.0) -> void:
	if Save.d.sfx <= 0.001:
		return
	var p := pool[pi]
	pi = (pi + 1) % pool.size()
	p.stream = fx[n]
	p.pitch_scale = pitch
	p.play()

func song(n: String, from := 0.0, pitch := 1.0, loop := false) -> void:
	if cur != n:
		music.stream = load("res://assets/music/%s.ogg" % n)
		cur = n
	(music.stream as AudioStreamOggVorbis).loop = loop
	music.pitch_scale = pitch
	music.stream_paused = false
	music.play(from)

func menu() -> void:
	if cur == "menu" and music.playing and not music.stream_paused:
		return
	song("menu", 0.0, 1.0, true)

func stop() -> void:
	music.stop()
