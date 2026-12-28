# TOTTI DASH 2027 (Godot 4.4.1)

![Menu](docs/home.jpg)
![Er Topo](docs/topo.jpg)

Rhythm-platformer con grafica 3D pre-renderizzata, completamente offline. Un tocco = un salto, e un salto dura **un battito** della musica.

## Aprire il progetto
Godot 4.4 o successivo -> Importa -> `project.godot` -> F5. Su PC: Spazio o clic per saltare, Esc pausa, Z/X salva/togli checkpoint.

## Esportare l'APK
1. In Godot: *Editor > Gestisci template di esportazione > Scarica*.
2. Installa JDK 17 e Android SDK (build-tools 34, platform-tools); indica i percorsi in *Impostazioni editor > Export > Android*.
3. *Progetto > Esporta > Android > Esporta progetto*. Il preset e' gia' pronto (arm64 + armv7).

La chiave di firma non e' inclusa nel repository: creane una tua (`keytool -genkeypair`) e indicala nel preset.
Google Play richiede inoltre un file AAB, una targetSdk aggiornata e i diritti su nome e immagine di Totti.

## Struttura
- `data/levels.json` spartiti dei livelli, allenamento e sopravvivenza
- `scripts/sim.gd` fisica e collisioni (64 passi per battito) / `level_data.gd` costruzione livelli
- `scripts/game.gd` partita / `menu.gd` menu / `save.gd` salvataggi / `looks.gd` sblocchi / `jokes.gd` battute
- `scripts/backdrop.gd` fondali a strati / `fx.gd` effetti a tutto schermo e qualita' automatica / `ui.gd` pulsanti e pannelli / `painter.gd` skin create dal giocatore
- `assets/` sprite, fondali, musiche, effetti, font / `tools/` generatori Python (numpy, scipy, Pillow, ffmpeg)
- `tools/blender/` modelli 3D di personaggi, ostacoli, boss, fondali, logo e icona (Python + modulo `bpy`, renderer Cycles)

## Spartito: ogni simbolo = 1 battuta (4 battiti)
`1.2.` tocco sul battito, con 1-3 spine / `B` porta / `ST` scala / `PIT` buche / `PL` colonne / `OR` `OR2` sfere / `PD` `PP` pad /
`BL` `BL4` palloni / `SW` `SU` lame mobili / `CR` corridoio / `DJ` doppio salto / `G:1.1.` gravita' (2 battute) / `GO` sfere gravita' /
`CO3` corde (3) su buco gigante / `P:.1.1.1..` palla (1 segno = 1 battito) / `S:..1...1.` ragno (1 segno = mezzo battito) /
`8:.1.1.1..` raddoppio / `F:4 5 3;3.2` volo (altezze; apertura) / `>5` `<4` velocita' / `BOSS K KK KKK BB BB2 FB:` boss.
Se cambi la lunghezza di un livello aggiorna `struct` e rigenera la musica: `python3 tools/gen_audio.py l1`.

## Test
- `godot --headless -s tests/test_sim.gd` verifica che ogni livello sia completabile con tocchi sul battito
- `godot -- --test` gioca livelli, menu e salvataggi con un pilota automatico (immagini in /tmp/shots)
