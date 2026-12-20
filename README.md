# Laboratorij pohrane i oporavka · 2.2.2

Zajednički nastavni laboratorij na hrvatskom za **RAID i dostupnost podataka**, **sigurnosne kopije i povrat** te **diskove i datotečne sustave**. Učenik prati mehanizam, predviđa ishod, uspoređuje uvjete i provjerava razumijevanje.

**Pokreni:** https://zljix.github.io/zljixRAID/  
**Izravno sigurnosne kopije:** https://zljix.github.io/zljixRAID/#kopije  
**Izravno diskovi i datotečni sustavi:** https://zljix.github.io/zljixRAID/#diskovi  
**Cijeli laboratorij za offline rad:** [Laboratorij_pohrane_i_oporavka.html](downloads/Laboratorij_pohrane_i_oporavka.html)  
**Samostalni simulator kopija:** [Sigurnosne_kopije_simulator.html](downloads/Sigurnosne_kopije_simulator.html)  
**Samostalni simulator diskova:** [Upravljanje_diskovima_simulator.html](downloads/Upravljanje_diskovima_simulator.html)  
**Sve aplikacije:** https://zljix.github.io/ · **zljixOS:** https://zljix.github.io/zljixOS/

Repozitorij i Pages adresa ostaju `zljixRAID` radi postojećih poveznica. Nova kartica dodana je u isti laboratorij, uz očuvane RAID i backup aktivnosti.

## Tri područja jedne aplikacije

| Područje | Istraživanje | Učenički rad |
| --- | --- | --- |
| RAID i dostupnost | RAID 0, 1, 5, 6 i 10; šest diskova; kapacitet, paritet, kvarovi i rekonstrukcija | 6 misija, do 600 XP; opažanja, prvi odgovori i JSON izvještaj |
| Sigurnosne kopije i povrat | Puna, inkrementalna i diferencijalna kopija; dnevne verzije, brisanje, izgubljena kopija, pohrana i ciljevi RPO/RTO | 6 misija, 16 uvjeta pokusa, do 600 XP; zaseban završni izazov /100, JSON izvoz i uvoz |
| Diskovi i datotečni sustavi | MBR/GPT, nealokirani prostor, particije i volumeni, FAT32/exFAT/NTFS, slova pogona, promjene veličine, kopiranje, premještanje i fragmentacija | 6 misija, 12 uvjeta A/B, do 600 XP, praktična misija /30, dva dodatna pokusa oporavka, JSON izvoz i uvoz te ispis |

Odabir područja je pri vrhu stranice. Prebacivanje ne pokreće ponovno otvoreni simulator i ne briše njegove radne odabire. Sva tri područja imaju vlastiti pregled **Moj rad**; bodovi se ne zbrajaju u zajedničku ocjenu i imena se ne spajaju automatski.

## Rad bez interneta

Gumb **Preuzmi cijeli laboratorij za offline rad** sprema cijeli laboratorij u jednu datoteku `Laboratorij_pohrane_i_oporavka.html`. Sav kod, izgled, objašnjenja i zadaci svih triju simulatora ugrađeni su u nju. Nisu potrebni poslužitelj, instalacija, mreža ni vanjske biblioteke. Vanjske poveznice na izvore trebaju mrežu.

Preuzimanje aplikacije sastavlja čisti izvor i prazno sučelje. Ne uključuje učenikovo ime, odgovore, rezultate ni umetnute dodatke preglednika. Učenički rad treba zasebno izvesti u JSON. Preuzeti HTML i mrežna inačica nemaju zajamčeno zajedničku lokalnu pohranu.

`index.html`, `downloads/Laboratorij_pohrane_i_oporavka.html` i povijesna poveznica `downloads/RAID_simulator.html` bajtno su jednake datoteke. Posljednja je kompatibilni naziv za ranije podijeljene poveznice. `downloads/Sigurnosne_kopije_simulator.html` sadrži samo samostalni simulator sigurnosnih kopija. `downloads/Upravljanje_diskovima_simulator.html` sadrži samostalni simulator diskova.

Nema servisnog radnika/PWA. Za pouzdan offline rad treba preuzeti HTML. Mobilni pregled datoteke u nekim aplikacijama ne izvršava JavaScript; otvori je u pregledniku koji podržava lokalni HTML.

## Metodika

Polazište je [zljixOS — NASTAVA.md](https://github.com/zljix/zljixOS/blob/main/source/NASTAVA.md). Svaka misija slijedi **Razumij → Pogledaj primjer → Isprobaj → Provjeri**. Učenik prvo upoznaje pojmove, prati riješeni slučaj, predviđa i izvodi sve uvjete pokusa pa odgovara na novi slučaj s ishodom i razlogom.

U RAID i backup području vođeno, samostalno i izazovno učenje imaju iste ciljeve i bodove, uz različitu pomoć. Za diskove također možeš izabrati vođeni rad (dva odgovora i početak redoslijeda), samostalni rad (trag na zahtjev) ili izazovni rad (trag nakon pokušaja). Promjena pomoći čuva bodove. Nedovršena misija otvara se na prvom neriješenom koraku. Pogrešna predviđanja ne kažnjavaju se. Ponavljanje već dovršenog zadatka ne umnaža XP. Završni izazov sigurnosnih kopija prikazuje rezultat tek nakon predaje; ponovljeni pokušaj koristi istu banku i nije neovisni standardizirani ispit.

## Brzi početak za učenike

1. Na kartici **Diskovi i datotečni sustavi** odaberi **Upravljanje diskovima**. Na disku 1 odaberi GPT, inicijaliziraj ga, upiši 12288 MiB i stvori particiju. Formatiraj je kao NTFS i dodijeli slobodno slovo. Zapiši datoteku od 5 GiB. Usporedi slobodno mjesto na volumenu s nealokiranim prostorom na disku.
2. U izborniku **Primjer za istraživanje** učitaj **A · susjedni prostor**. U rubrici **Promjena veličine** pokušaj proširiti D: za 4096 MiB. Ponovi s **B · razdvojeni prostor**. U oba je primjera ukupno 12 GiB nealokirano. Objasni ulogu položaja E:.
3. Učitaj **Video od 5 GiB**. Pokušaj kopirati ili premjestiti video na E:. Prije promjene formata provjeri što se nalazi na oba volumena. Pripremi prazan E: za prihvat velike datoteke pa ponovno pokušaj kopiranje s D:. **Poništi radnju** u slobodnom radu vraća do 20 prethodnih stanja (uključujući učitavanje primjera).
4. Na kartici **Fragmentacija** pripremi fragmentiranu datoteku X. Usporedi optimizaciju HDD-a i SSD-a. Prođi šest **Misija učenja** i **Praktičnu provjeru**. Predaj rezultat nakon provjere svih kriterija.
5. U kartici **Od diska do povrata** pripremi dvije verzije mjerenja i odspoji vanjski disk. Predvidi ishod brisanja i kvara, provjeri sadržaj vraćene datoteke te obnovi zrcalo nakon zamjene uređaja. Usporedi dostupnost D: i E: u oba pokusa.
6. Otvori **Moj rad** i izvezi JSON. Na drugom računalu otvori područje diskova, odaberi **Moj rad** i uvezi taj JSON. Uvoz traži potvrdu prije zamjene postojećeg rada. Za novog učenika odaberi **Novi učenik** tek nakon što si spremio rad.

## Model diskova i datotečnih sustava

Simulator upravlja isključivo virtualnim podatkovnim diskovima. Ne pristupa fizičkim diskovima, ne izvršava sustavske naredbe i ne mijenja korisnikove datoteke. Slobodno istraživanje obuhvaća diskove 32 GiB, 64 GiB i 3 TiB; sistemski C: prikazan je kao zaštićen.

- MBR koristi model s logičkim sektorima od 512 B, do 2 TiB adresabilnog prostora i četiri primarne particije. Proširene i logičke particije nisu modelirane. GPT dopušta do 128 particija po Windows modelu.
- Stvaranje particije ostavlja je u RAW stanju. Formatiranjem nastaje datotečni sustav, a pridruživanjem jedinstvenog slova od D: do Z: pristup volumenu. Uklanjanje slova čuva sadržaj; brisanje particije ili formatiranje u modelu uklanja pristup postojećim datotekama.
- FAT32 ograničava jednu datoteku na točno 4 GiB − 1 B. exFAT i NTFS dopuštaju veće datoteke ako ima dovoljno prostora. Model zanemaruje metapodatke, poravnanje, klastere i zasebna ograničenja alata za formatiranje.
- Fragmentacija prikazuje 24 logička bloka i broj odsječaka datoteke. Defragmentacija HDD-a preslaguje blokove bez promjene sadržaja ili slobodnog kapaciteta. Simulirana SSD optimizacija/TRIM ne preslaguje blokove i nije mjerenje stvarnog uređaja.

- [Smanjivanje](https://learn.microsoft.com/en-us/windows-server/storage/disk-management/shrink-a-basic-volume) skraćuje NTFS ili praznu RAW particiju s desne strane. Model zadržava sve datoteke i najmanje 1 MiB particije. Ne modelira nepremjestive datoteke. [Proširenje](https://learn.microsoft.com/en-us/windows-server/storage/disk-management/extend-a-basic-volume) je među ponuđenim sustavima dostupno za NTFS i troši samo susjedni nealokirani raspon desno na istom osnovnom disku.
- Kopiranje provjerava odredišni format, zauzetost naziva i preostali kapacitet. Premještanje uklanja izvor tek nakon uspješnog upisa. Učenik može zadati veličinu u B, KiB, MiB ili GiB. Uobičajene nedopuštene znakove i nazive za Windows simulator odbija. Model koristi jedan direktorij i najviše 64 znaka po nazivu.
- U dodatnom zadatku **Od diska do povrata** D: je zrcalo s dva člana, E: zaseban raspon prvog diska i F: odvojivi treći uređaj. Pokusi započinju iz istog stanja. A provjerava povrat obrisane datoteke iz točne verzije. B traži čitanje s preostalog člana, zamjenu uređaja, obnovu zrcala i usporedbu oba člana. Za v1 i v2 razlikuje se sadržaj uz isti broj bajtova. Početno stanje služi provjeri. Izvori oporavka su samo stvarno dostupne simulirane kopije i preživjeli član. Ovaj je pokus zaseban nastavni model s jednom datotekom.

Šest misija vodi od inicijalizacije do fragmentacije. Prije oba uvjeta pokusa učenik predviđa ishod bez bodovanja, zatim uspoređuje opažanja i provjerava novi slučaj kroz ishod i razlog. Točan cilj zaključava se; ispravci ne umanjuju osvojive bodove. Izvoz odvojeno prikazuje točnost prvih odgovora, broj pokušaja i prvi/zadnji zabilježeni odabir predviđanja.

**Praktična misija /30** priprema dva virtualna diska (16 i 24 GiB), oba GPT, po jednu particiju preko cijelog diska, redom exFAT/D: i NTFS/E:, te po jednu testnu datoteku od 5 GiB. Kriteriji se računaju iz aktualnog stanja; predaja čuva rezultat i snimku dokaza. Riječ je o prilagodbi diskovnog dijela [ogledne praktične provjere OS-a](https://github.com/zljix/modularna/blob/main/portal.json), a ne o cijeloj provjeri virtualnog stroja i instalacije Windowsa. Bodovi ove misije nisu preuzeti kao službeno školsko bodovanje.

## Model sigurnosnih kopija

Šest dnevnih stanja školskih datoteka uključuje nove datoteke, ponavljane izmjene, brisanje i ponovno stvaranje. Kopira se cijela izmijenjena datoteka. Puna kopija je samostalna; inkrementalne čine niz od početne pune; diferencijalna se oslanja izravno na posljednju punu.

Povrat koristi isključivo sadržaj odabranih kopija. Metapodaci brisanja uklanjaju datoteke koje u traženom stanju više ne postoje. Nedostajući potreban član blokira potvrdu potpunog povrata. Izvorno stanje služi samo neovisnoj provjeri rezultata. Veličine su nastavne MB, bez kompresije, deduplikacije i prostora metapodataka; nisu mjerenje performansi. Diferencijalna kopija ne mora svakoga dana rasti.

Pokus mjesta pohrane razlikuje isti disk, zasebni lokalni uređaj i drugu lokaciju te odspojenu i dostupnu kopiju. Model napada mijenja sve dostupne kopije; odspajanje ne štiti od požara na istoj lokaciji. RPO i RTO su ciljevi, odvojeni od starosti dostupne točke povrata i modeliranog ukupnog prekida usluge.

## Model i njegove granice

| Razina | Iskoristivo na šest diskova kapaciteta C | Otpornost na potpune kvarove |
| --- | --- | --- |
| RAID 0 | 6 × C | Nijedan kvar |
| RAID 1 | C | Do pet, jer model koristi šestostruko zrcalo |
| RAID 5 | 5 × C | Jedan proizvoljni disk |
| RAID 6 | 4 × C | Bilo koja dva diska |
| RAID 10 | 3 × C | Jedan zajamčeno; do tri ako svaki par ima čitljiv član |

RAID 1 je namjerno prikazan sa šest jednakih kopija. Uobičajeno zrcalo s dva diska daje 50 % sirovog kapaciteta. RAID 10 koristi parove (1, 2), (3, 4), (5, 6).

Svaki blok u prikazu predstavlja jedan bajt. P je XOR podatkovnih bajtova. RAID 6 računa Q u GF(2^8) s polinomom `0x11D` i koeficijentima 1, 2, 4 i 8; Q nije drugi primjerak P niti običan aritmetički zbroj. Dekoder dobiva samo čitljive fizičke blokove, a za nedostupne `null`. Nakon rekonstrukcije ponovno kodiranje uspoređuje se sa svim preživjelim blokovima. Izvorne vrijednosti koriste se samo u automatskim testovima.

Model prikazuje poznate nedostupne položaje, jedan od mogućih rasporeda pariteta, jednake diskove i cijele upise. Ne modelira tiho oštećenje, parcijalne upise, kvar kontrolera, rezervne diskove, performanse ili stvarne diskovne uređaje. Kapacitet je u decimalnim TB bez režijskih troškova. Gumb **Novi početak** stvara novo polje s testnim podacima; ne oporavlja izgubljene podatke.

## Napredak i školska računala

Postojeći RAID lokalni zapis `raid-laboratorij-2026-v1` ostaje sačuvan na istoj domeni. Sigurnosne kopije koriste zasebni `backup-laboratorij-2026-v1`, a diskovi `zljix-diskovi-2026-v1`. Mrežni rad ostaje u istom profilu preglednika; privatni način rada ili ograničenja lokalnih datoteka mogu onemogućiti trajno spremanje. Aplikacija o tome prikazuje upozorenje gdje je podržano.

U RAID području ime se unosi kroz **Moj rad**, a JSON je izvještaj za predaju; nema uvoza. Prije drugog učenika treba izvesti rad i obrisati lokalni napredak. Sama promjena imena ne stvara novi rad.

Područje sigurnosnih kopija ima početni unos imena ili dogovorene oznake, **Novi učenik**, JSON izvoz/uvoz, nastavak završnog izazova i ispis. Slobodni simulator može se koristiti bez imena. Odabiri slobodnog simulatora traju tijekom otvorene sesije; nakon ponovnog otvaranja započinju iz početnog stanja.

Područje diskova sprema rezultate misija i stanje praktične misije u lokalnu pohranu. Slobodni simulator diskova i fragmentacije traje u trenutačnoj sesiji. JSON izvještaj diskova vraća odgovore, izvedene pokuse, stanje praktičnih diskova, snimke predaja i napredak dodatnog zadatka oporavka. Nepredani odgovori nisu dio izvještaja. Pri uvozu v1.0 i v1.1 provjeravaju se koraci, odgovori i snimke diskova te ponovno izračunavaju bodovi. Od v1.1 čuvaju se snimke najbolje i zadnje predaje. Stariji viši rezultati bez snimke ostaju vidljivi u povijesti kao sažetak. Za dodatni zadatak služi zasebni ključ `zljix-diskovi-oporavak-v1` vezan uz početak rada učenika. Promjena učenika nakon potvrde uklanja i taj lokalni napredak. Broj dovršenih pokusa (0–2) prikazuje se odvojeno od XP i praktičnih bodova.

Aplikacija ne šalje imena ni odgovore na poslužitelj. Lokalni zapisi mogu se promijeniti; XP i ime nisu službena ocjena, autentikacija ili dokaz samostalnosti. Prije zamjene učenika sačuvaj njegov izvještaj.

## Promjene u 2.2.2

U glavnom laboratoriju diskovi i sigurnosne kopije sada su dio iste stranice kao RAID. Visina se prilagođava sadržaju bez ugniježđenog okvira i ručnog mjerenja visine. Otvaranje kontrola i promjena orijentacije zaslona ostavljaju sve dijelove stranice dostupnima. Pri prelasku između područja zadržavaju se otvoreni rad i odgovori. Samostalne datoteke i ključevi za napredak ostaju isti.

## Promjene u 2.2.1

Preuzimanje JSON izvještaja iz ugrađenih kartica diskova i sigurnosnih kopija pokreće glavni dokument. Samostalni simulator diskova 1.1.1 omogućuje i ručni prijenos JSON teksta kroz **Moj rad**, uz iste provjere pri uvozu.

## Promjene u 2.2.0

- Dovršeno područje diskova (samostalno izdanje 1.1.0) s koracima za odabrani raspon, promjenom veličine, radom s datotekama i pripremljenim primjerima.
- Dodana tri oblika pomoći, nastavak misija, provjera uvezenih rezultata i dvije povezane simulacije povrata s dokazima.
- Zadržane tri poveznice cijelog laboratorija, izvorne RAID i backup aktivnosti i prethodni ključevi napretka.

## Promjene u 2.1.0

- Dodano treće područje **Diskovi i datotečni sustavi** i izravna poveznica `#diskovi`.
- Ugrađene sve aktivnosti novog samostalnog simulatora, šest misija i praktična misija.
- Ažurirana glavna stranica i obje postojeće poveznice za preuzimanje cijelog laboratorija; dodano samostalno preuzimanje diskova.
- Očuvani postojeći RAID i backup modeli, izvještaji i ključevi lokalnog napretka.
- Dodane provjere diskovnog modela, bodovanja, izvoza i navigacije kroz tri područja.

## Promjene u 2.0.0

- Zajednički naziv **Laboratorij pohrane i oporavka** i dva jasno označena područja.
- Ugrađen cjelovit simulator sigurnosnih kopija, bez mrežnog učitavanja sadržaja.
- Trajno ugrađeni prikaz čuva nedovršene odgovore pri promjeni područja.
- Zajedničko čisto offline preuzimanje, nova kanonska datoteka i očuvana povijesna poveznica.
- Izravna poveznica `#kopije` i ažurirana portalna kartica.
- Očuvani postojeći RAID mehanizmi, bodovanje i lokalna pohrana.

### Promjene u 1.0.2

- Offline HTML sastavlja se isključivo iz označenih ugrađenih CSS/JavaScript resursa i unaprijed definiranog praznog sučelja. Dodaci koje preglednik ili proširenja umetnu u dokument više ne ulaze u preuzetu datoteku.
- Preuzimanje ne kopira trenutačni DOM, ime, odgovore ni prikazane rezultate.

### Promjene u 1.0.1

- Dodane poveznice na izbor aplikacija i zljixOS te gumb za čisto offline preuzimanje.
- Ispravljena vremenska usklađenost crteža kvara s opisom u primjerima RAID 1 i RAID 6.
- Početni koraci RAID 5 i RAID 10 razlikuju još nezapisane blokove od kvara.
- Završni riješeni primjeri zadržavaju stvarni račun rekonstrukcije; RAID 6 prikazuje i svođenje jednadžbi.
- Dodana natuknica za zadatak redoslijeda i pojašnjenje binarnog/heksadekadskog zapisa.
- Ukupni XP izvodi se iz poznatih dovršenih ciljeva; ponavljanje i nepoznati spremljeni ključevi ne dodaju bodove.
- Pri promjeni podrške odabir koji više nije ponuđen ne može se nenamjerno predati kao skriveni odgovor.

## Provjere i objava

Nakon promjene samostalnog simulatora diskova ili kopija pokreni `python3 tools/sync_areas.py` iz korijena repozitorija. Skripta usklađuje ugrađene dijelove, početnu stranicu i obje kopije za preuzimanje. Za provjeru bez pisanja služi `python3 tools/sync_areas.py --check`.

GitHub Pages objavljuje granu `main`, mapu `/`. Promjena aplikacije i preuzimanja objavljuje se u jednom commitu.

- `node tests/verify.cjs`: postojeće RAID provjere rekonstrukcije, učeničkih misija i čistog izvoza.
- `node tests/disk-model.cjs`: 199 provjera diskovnog modela i 70 provjera događaja, svih misija, praktične misije i izvoza u simuliranom DOM okruženju. To nije vizualni test preglednika.
- `node tests/backup-model.cjs`: 5.671 provjera kopija, svih podskupova odabira i kombinacija gubitaka, brisanja i obnove iz neovisnog kataloga.
- `node tests/workspace.cjs` provjerava radne primjere, granične veličine, kopiranje, premještanje, razine pomoći i uvoz obaju pokusa oporavka.
- `node tests/recovery.cjs` provjerava obje vrste gubitka, pogrešne verzije, zamjenu diska, obnovu, ponovnu izgradnju stanja i rad bez lokalnog spremanja.
- `node tests/disk-import.cjs` provjerava stariji format izvještaja, bodovanje iz dokaza i odbijanje neispravnog uvoza bez promjene rada.
- `tests/mobile.html` prikazuje širine od 440 i 390 px za ručnu provjeru pomicanja. Na dnu prikaza provjeri odgovara li položaj maksimalnom pomaku. Okviri za zadavanje širine postoje samo na ovoj testnoj stranici.
- `tests/integration.py` uključuje povlačenje dodirom u mobilnom prikazu Chromiuma te ostale provjere. Playwright provjera prebacivanja područja, očuvanja napretka, čistog preuzimanja, rada bez mreže i mobilnog prikaza. Potrebni su Python, Playwright i Chromium; putanja preglednika može se zadati varijablom `BROWSER_EXECUTABLE`.

Testovi pri izradi sigurnosnih kopija dodatno su obuhvatili 626 DOM provjera i 50 provjera u pregledniku kroz cijeli učenički tijek. Testovi ne predstavljaju mjerenje stvarnih diskova ili vremena oporavka.
