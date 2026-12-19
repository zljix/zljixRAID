# Laboratorij pohrane i oporavka · 2.0.0

Zajednički nastavni laboratorij na hrvatskom za **RAID i dostupnost podataka** te **sigurnosne kopije i povrat**. Učenik prati mehanizam, predviđa ishod, uspoređuje uvjete i provjerava razumijevanje.

**Pokreni:** https://zljix.github.io/zljixRAID/  
**Izravno sigurnosne kopije:** https://zljix.github.io/zljixRAID/#kopije  
**Cijeli laboratorij za offline rad:** [Laboratorij_pohrane_i_oporavka.html](downloads/Laboratorij_pohrane_i_oporavka.html)  
**Samostalni simulator kopija:** [Sigurnosne_kopije_simulator.html](downloads/Sigurnosne_kopije_simulator.html)  
**Sve aplikacije:** https://zljix.github.io/ · **zljixOS:** https://zljix.github.io/zljixOS/

Naziv aplikacije, naslov stranice, portalna kartica i naziv preuzimanja usklađeni su s proširenim sadržajem. Repozitorij i Pages adresa ostaju `zljixRAID` radi postojećih poveznica.

## Dva područja jedne aplikacije

| Područje | Istraživanje | Učenički rad |
| --- | --- | --- |
| RAID i dostupnost | RAID 0, 1, 5, 6 i 10; šest diskova; kapacitet, paritet, kvarovi i rekonstrukcija | 6 misija, do 600 XP; opažanja, prvi odgovori i JSON izvještaj |
| Sigurnosne kopije i povrat | Puna, inkrementalna i diferencijalna kopija; dnevne verzije, brisanje, izgubljena kopija, pohrana i ciljevi RPO/RTO | 6 misija, 16 uvjeta pokusa, do 600 XP; zaseban završni izazov /100, JSON izvoz i uvoz |

Odabir područja je pri vrhu stranice. Prebacivanje ne pokreće ponovno otvoreni simulator i ne briše njegove radne odabire. Oba područja imaju vlastiti pregled **Moj rad**; bodovi se ne zbrajaju u zajedničku ocjenu i imena se ne spajaju automatski.

## Rad bez interneta

Gumb **Preuzmi cijeli laboratorij za offline rad** sprema cijeli laboratorij u jednu datoteku `Laboratorij_pohrane_i_oporavka.html`. Sav kod, izgled, objašnjenja i zadaci obaju simulatora ugrađeni su u nju. Nisu potrebni poslužitelj, instalacija, mreža ni vanjske biblioteke. Vanjske poveznice na izvore trebaju mrežu.

Preuzimanje aplikacije sastavlja čisti izvor i prazno sučelje. Ne uključuje učenikovo ime, odgovore, rezultate ni umetnute dodatke preglednika. Učenički rad treba zasebno izvesti u JSON. Preuzeti HTML i mrežna inačica nemaju zajamčeno zajedničku lokalnu pohranu.

`index.html`, `downloads/Laboratorij_pohrane_i_oporavka.html` i povijesna poveznica `downloads/RAID_simulator.html` bajtno su jednake datoteke. Posljednja je kompatibilni naziv za ranije podijeljene poveznice. `downloads/Sigurnosne_kopije_simulator.html` sadrži samo samostalni simulator sigurnosnih kopija.

Nema servisnog radnika/PWA. Za pouzdan offline rad treba preuzeti HTML. Mobilni pregled datoteke u nekim aplikacijama ne izvršava JavaScript; otvori je u pregledniku koji podržava lokalni HTML.

## Metodika

Polazište je [zljixOS — NASTAVA.md](https://github.com/zljix/zljixOS/blob/main/source/NASTAVA.md). Svaka misija slijedi **Razumij → Pogledaj primjer → Isprobaj → Provjeri**. Učenik prvo upoznaje pojmove, prati riješeni slučaj, predviđa i izvodi sve uvjete pokusa pa odgovara na novi slučaj s ishodom i razlogom.

Vođeno, samostalno i izazovno učenje imaju iste ciljeve i bodove, uz različitu pomoć. Pogrešna predviđanja ne kažnjavaju se. Ponavljanje već dovršenog zadatka ne umnaža XP. Završni izazov sigurnosnih kopija prikazuje rezultat tek nakon predaje; ponovljeni pokušaj koristi istu banku i nije neovisni standardizirani ispit.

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

Postojeći RAID lokalni zapis `raid-laboratorij-2026-v1` ostaje sačuvan na istoj domeni. Sigurnosne kopije koriste zasebni `backup-laboratorij-2026-v1`. Mrežni rad ostaje u istom profilu preglednika; privatni način rada ili ograničenja lokalnih datoteka mogu onemogućiti trajno spremanje. Aplikacija o tome prikazuje upozorenje gdje je podržano.

U RAID području ime se unosi kroz **Moj rad**, a JSON je izvještaj za predaju; nema uvoza. Prije drugog učenika treba izvesti rad i obrisati lokalni napredak. Sama promjena imena ne stvara novi rad.

Područje sigurnosnih kopija ima početni unos imena ili dogovorene oznake, **Novi učenik**, JSON izvoz/uvoz, nastavak završnog izazova i ispis. Slobodni simulator može se koristiti bez imena. Odabiri slobodnog simulatora traju tijekom otvorene sesije; nakon ponovnog otvaranja započinju iz početnog stanja.

Aplikacija ne šalje imena ni odgovore na poslužitelj. Lokalni zapisi mogu se promijeniti; XP i ime nisu službena ocjena, autentikacija ili dokaz samostalnosti. Prije zamjene učenika sačuvaj njegov izvještaj.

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

GitHub Pages objavljuje granu `main`, mapu `/`. Promjena aplikacije i preuzimanja objavljuje se u jednom commitu.

- `node tests/verify.cjs`: postojeće RAID provjere rekonstrukcije, učeničkih misija i čistog izvoza.
- `node tests/backup-model.cjs`: 5.671 provjera kopija, svih podskupova odabira i kombinacija gubitaka, brisanja i obnove iz neovisnog kataloga.
- `tests/integration.py`: Playwright provjera prebacivanja područja, očuvanja napretka, čistog preuzimanja, rada bez mreže i mobilnog prikaza. Potrebni su Python, Playwright i Chromium; putanja preglednika može se zadati varijablom `BROWSER_EXECUTABLE`.

Testovi pri izradi sigurnosnih kopija dodatno su obuhvatili 626 DOM provjera i 50 provjera u pregledniku kroz cijeli učenički tijek. Testovi ne predstavljaju mjerenje stvarnih diskova ili vremena oporavka.
