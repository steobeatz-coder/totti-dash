class_name Jokes
extends RefCounted
## Battute originali: a parlare e' la voce della curva (non citazioni di persone reali).

const GEN := ["AO, MA DOVE VAI?", "ER CAPITANO NON MOLLA!", "TE SEI MANGIATO ER SALTO!", "UN ALTRO TENTATIVO E SE VINCE!",
	"IL NUMERO 10 NON SBAGLIA... QUASI MAI.", "SALTAVI MEJO DA PISCHELLO!", "MANCO MI' NONNO COR DEAMBULATORE!", "ARBITRO! ERA SALTO NETTO!",
	"ER VAR CONFERMA: SEI MORTO.", "T'HA MARCATO STRETTO, EH?", "RIMETTI ER PALLONE AR CENTRO, DAJE!", "CHE FAI, DORMI IN PIEDI?",
	"ER MISTER STA A GUARDA'...", "SE SENTE L'ARIA DE PANCHINA.", "MO' SPIEGAJELO TE ALLA CURVA.", "ANNAMO! CHE ER SUPPLI' SE FREDDA!",
	"E' ER CAMPO CH'E' PESANTE, VE'?", "ANCHE ER COLOSSEO E' MEZZO ROTTO, MA STA IN PIEDI.", "NUN E' UN TUFFO, E' UN'INTERPRETAZIONE.", "ER MAGAZZINIERE HA FINITO LE MAJETTE."]
const BY := {
	"spina": ["HAI PRESO LA PUNTA... MA NO QUELLA D'ATTACCO.", "AHIA! LI' NUN C'ERANO I PARASTINCHI.", "ER CONO: 1 - TE: 0"],
	"muro": ["HAI PRESO ER PALO. DE FACCIA.", "LA BARRIERA NUN SE SFONDA DE CAPOCCIA!", "ER MURO NUN S'E' SPOSTATO, STRANO."],
	"buca": ["BUCA PRESA! COME SU LA TANGENZIALE.", "T'HA INGHIOTTITO ROMA SOTTERRANEA.", "HAI TROVATO NA CATACOMBA!"],
	"lama": ["TACKLE DA ROSSO DIRETTO!", "ENTRATA A GAMBA TESA... LA SUA.", "TAGLIO DE CAPELLI GRATIS!"],
	"pallone": ["ER PALLONE ANDAVA CARCIATO, NO ABBRACCIATO!", "STOP DE FACCIA. COMPLIMENTI.", "PALLONATA! CHIAMATE ER MASSAGGIATORE."],
	"topo": ["CAZZOTTO IN FACCIA! KO TECNICO.", "SQUIT! UNO A ZERO PE' ER TOPO.", "MANCO LA DERATTIZZAZIONE TE SARVA!", "ER TOPO STA A BALLA'. BRUTTA SCENA.", "PIJATE 'N GATTO, DAMME RETTA."],
	"cielo": ["E' FINITO IN CURVA SUD!"]}
const HIGH := ["ALL'ULTIMO MINUTO! COME AR SOLITO!", "ERA FATTA! GIA' STAVANO A STAPPA'!", "PALO INTERNO. DOLORE ESTERNO.", "SO' COSE CHE FANNO MALE AR CORE."]
const EARLY := ["GIA'?! ER PUBBLICO S'E' APPENA SEDUTO!", "NUN HAI MANCO SCALDATO I MUSCOLI!", "SOSTITUZIONE AR PRIMO MINUTO!"]
const SPECIAL := {10: "TENTATIVO 10: ER NUMERO GIUSTO!", 17: "TENTATIVO 17: PURE LA SFIGA CE SE METTE!", 28: "28 TENTATIVI. DA LACRIMONI.",
	50: "50! PRESENZA FISSA, COMPLIMENTI!", 100: "100 PRESENZE! TARGA E ABBRACCIO!", 307: "307! COME I GOL DER CAPITANO!", 786: "786! COME LE SUE PRESENZE. SEI UNA BANDIERA!"}
const WIN := ["E' FINITAAA! TUTTI SOTTO LA CURVA!", "ROBA DA FASCIA AR BRACCIO!", "GIRO DE CAMPO MERITATO!", "STASERA CARBONARA PE' TUTTI!"]
const FACTS := ["28 marzo 1993: l'esordio in Serie A, a 16 anni.", "307 gol e 786 presenze con la stessa maglia.", "17 giugno 2001: il giorno dello scudetto.",
	"Euro 2000, semifinale: rigore a cucchiaio.", "2006: campione del mondo a Berlino.", "2006-07: 26 gol e Scarpa d'Oro.",
	"28 maggio 2017: l'ultima partita all'Olimpico.", "25 stagioni, una sola squadra di club."]

static var last := ""
static func pick(l: Array) -> String:
	var s: String = l[randi() % l.size()]
	if s == last and l.size() > 1:
		s = l[(l.find(s) + 1) % l.size()]
	last = s
	return s

static func death(why: String, pct: int, att: int) -> String:
	if SPECIAL.has(att):
		return SPECIAL[att]
	if pct >= 85:
		return pick(HIGH)
	if pct <= 4 and randf() < 0.6:
		return pick(EARLY)
	if BY.has(why) and randf() < (0.8 if why == "topo" else 0.45):
		return pick(BY[why])
	return pick(GEN)
