# zljixRAID · RAID laboratorij 1.0.2

Interaktivni nastavni simulator RAID-a 0, 1, 5, 6 i 10 na hrvatskom jeziku. Prikazuje šest diskova, raspodjelu blokova, zrcaljenje, rotirajući paritet, potpune kvarove diskova i rekonstrukciju iz čitljivih podataka.

**Pokreni:** https://zljix.github.io/zljixRAID/  
**Samostalni HTML:** [downloads/RAID_simulator.html](downloads/RAID_simulator.html)  
**Sve aplikacije:** https://zljix.github.io/  
**zljixOS:** https://zljix.github.io/zljixOS/

## Pokretanje i offline rad

Otvorite aplikaciju preko poveznice. Gumb **Preuzmi HTML za offline rad** stvara čistu samostalnu datoteku `RAID_simulator.html`, koju treba spremiti na uređaj i otvoriti web-preglednikom. Preuzimanje aplikacije ne uključuje ime, odgovore ni rezultate učenika. Isti HTML dostupan je u mapi `downloads/` za izravno preuzimanje ili postavljanje u Loomen.

Sav kod, izgled, objašnjenja i zadaci ugrađeni su u HTML. Za rad preuzete datoteke nije potreban internet, instalacija, poslužitelj ili vanjska biblioteka. Poveznice na druge aplikacije i izvore trebaju mrežu. Ova verzija nema servisni radnik/PWA: za pouzdan offline rad treba preuzeti HTML, a ne samo ranije otvoriti mrežnu stranicu. Pregled datoteke u pojedinim mobilnim aplikacijama ne izvršava JavaScript; datoteku otvorite u pregledniku koji podržava lokalni HTML.

## Nastavni pristup

Metodičko polazište je [zljixOS — NASTAVA.md](https://github.com/zljix/zljixOS/blob/main/source/NASTAVA.md). Svaka od šest misija prati slijed:

1. **Razumij**: poznati primjer, cilj, pojmovi, tipična zabluda i provjera temelja.
2. **Pogledaj primjer**: događaji s odgovarajućim promjenama prikaza; učenik slaže uzročno smislen redoslijed.
3. **Isprobaj**: predviđanje, pokusi u svim uvjetima, opažanja i provjera zaključka. Pogrešno predviđanje ne oduzima bodove.
4. **Provjeri**: dvije kratke provjere i novi slučaj u kojem oba odabira — ishod i razlog — moraju biti točna.

Podrška pri učenju: **Vođeno**, **Samostalno**, **Izazovno**. Sve tri putanje imaju iste ciljeve i po 100 XP za misiju (600 XP ukupno); razlikuju se opsegom ponuđenih odgovora i dostupnošću pomoći. Bodovi se ne umnožavaju ponavljanjem. Slobodno eksperimentiranje ne dodjeljuje XP.

Misije pokrivaju RAID 0, RAID 1, RAID 5, RAID 6, RAID 10 te razliku između RAID-a i sigurnosne kopije.

## Što učenik može istraživati

- Iskoristivi i sirovi kapacitet pri promjenjivoj veličini šest jednakih diskova.
- Podatkovne blokove i rotaciju pariteta po šest traka, u HEX, DEC i BIN prikazu.
- Potpuni kvar proizvoljne kombinacije diskova te zamjenu praznim diskovima.
- RAID 5: rekonstrukciju jednog nepoznatog podatka XOR-om i opažanje da dva nepoznata podatka nije moguće jednoznačno odrediti.
- RAID 6: dva podatka, podatak i P, ili P i Q; dvije neovisne jednadžbe u GF(256).
- RAID 10: razliku kvarova u istom paru i različitim parovima.
- Brisanje i prepisivanje dokumenta na zrcaljenom polju te povrat prethodne verzije iz neovisne kopije.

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

## Rezultati i rad na školskim računalima

**Moj rad** prikazuje XP, dovršene misije, prve odgovore bez zatražene pomoći i opažanja iz pokusa. Ime i prezime unose se prije izvoza JSON izvještaja. Izvještaj se može i ispisati.

Napredak je lokalni zapis u profilu preglednika. Jedan profil preglednika koristi jedan radni zapis ove aplikacije. Na zajedničkom računalu prije rada drugog učenika izvezite izvještaj i odaberite **Obriši lokalni napredak**. Sama promjena imena ne stvara novi rad. Privatni način rada ili ograničenja lokalnih HTML datoteka mogu onemogućiti trajno spremanje.

Aplikacija ne šalje imena ni odgovore na poslužitelj. JSON je izvještaj za predaju; ova verzija nema uvoz rezultata, korisničke račune ni sinkronizaciju između mrežne i lokalne kopije. Lokalni zapisi mogu se promijeniti. XP i upisano ime nisu službena školska ocjena, autentikacija ili dokaz samostalnosti.

## Provjere i objava

Pri otvaranju ugrađena provjera ispituje sve 64 kombinacije kvarova za svaku od pet RAID razina i osam skupova podataka, kroz svih šest traka. Za obnovljive slučajeve provjerava svaki rekonstruirani bajt. Provjerava i inverze 255 nenultih elemenata GF(256), ukupno 2.815 provjera. Rezultat je dostupan u **Moj rad**.

`index.html` je samostalni izvor i izvršiva aplikacija. Kopija u `downloads/RAID_simulator.html` mora ostati bajtno jednaka tom izvoru. GitHub Pages objavljuje granu `main`, mapu `/`.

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

## Provjera izvornog koda

Pokreni `node tests/verify.cjs` iz korijena repozitorija. Test provjerava rekonstrukciju za sve kombinacije kvarova na pet RAID razina, osam ugrađenih i trinaest neovisnih skupova podataka te prolazak svih misija. Zahtijeva Node.js s podrškom za Blob i URL.createObjectURL (npr. Node 22 ili 24). Test ne zamjenjuje vizualni pregled u pregledniku.
