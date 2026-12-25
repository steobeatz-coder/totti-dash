# TOTTI DASH 2027 su iPhone

Apple permette di compilare app per iPhone solo con Xcode, che gira solo su Mac. Due strade:

## A. Hai (o ti prestano) un Mac
1. Installa Xcode dall'App Store. Estrai `TottiDash2027-iPhone-Xcode.zip` e apri `TottiDash2027.xcodeproj`.
2. Xcode > Settings > Accounts: aggiungi il tuo Apple ID (anche gratuito).
3. Clic sul progetto > *Signing & Capabilities* > scegli il tuo *Team*. Se il Bundle Identifier risulta occupato, cambialo (es. `it.tuonome.tottidash`).
4. Collega l'iPhone, attiva *Impostazioni > Privacy e sicurezza > Modalità sviluppatore*, selezionalo in alto e premi Run.
5. Al primo avvio: *Impostazioni > Generali > VPN e gestione dispositivo* > autorizza il tuo Apple ID.

## B. Solo PC Windows
1. Su github.com crea un repository e carica `TottiDash2027-progetto-Godot.zip` così com'è, senza estrarlo.
2. *Add file > Create new file*, nome esatto `.github/workflows/ios.yml`, incolla il contenuto di `ios.yml`, *Commit*.
3. Scheda *Actions*: a compilazione finita apri l'esecuzione e scarica `TottiDash2027-iPhone`: dentro c'è il file .ipa.
4. Sul PC installa Sideloadly (sideloadly.io), collega l'iPhone, trascina il .ipa, inserisci il tuo Apple ID, *Start*.
5. Attiva la Modalità sviluppatore e autorizza il profilo (punti A4 e A5).

Con un Apple ID gratuito l'app scade dopo 7 giorni e va reinstallata; con l'Apple Developer Program a pagamento dura un anno.
