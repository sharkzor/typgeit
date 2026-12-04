# Onderzoeksbesluiten: Begeleide voortgang

Bronnen en beperkingen staan in [evidence.md](evidence.md). Hier alleen de technische keuzes.

| Besluit | Reden | Afgewezen alternatief |
|---|---|---|
| 90% op **ongeronde** verhouding, `100·juist ≥ 90·totaal` in gehele getallen | 89,5% mag niet als 90% tellen; geen float-afronding | Doel op `Attempt.accuracy` (afgerond) |
| Sterren blijven op afgeronde nauwkeurigheid | Behoud historische sterren/bekers (FR-007) | Sterren herberekenen |
| Staat **afgeleid** uit pogingen + keuze | Oude data blijft geldig; geen backfill nodig | Opgeslagen statusveld per stap |
| `goal_version=0` voor bestaande/handmatig gemaakte rijen | Oude afronding = geoefend, nooit retroactief geblokkeerd | Alle oude pogingen herbeoordelen |
| Client-`attempt_id` (UUID) + unieke beperking per gebruiker | Echte tweede poging ≠ opnieuw versturen; stabiel bij verloren response | Dedupliceren op tijd of tellers |
| `RouteAdvance` los van `Attempt` | Alleen de bewuste keuze telt, niet een tweede poging; idempotent | Vlag op laatste poging |
| Gate op GET van *latere* routestappen, niet op POST | Een voltooide poging gaat nooit verloren; link omzeilt de herkansing niet | Opslag weigeren of globaal vergrendelen |
| Gast: `sessionStorage` per tab, alleen slug + aantal/keuze | Bounded gedrag zonder serveropslag; verdwijnt met de tab | Cookie/server of geen gastbegeleiding |
| Tempo: hele w/m, half omhoog, zowel tonen als vergelijken | Wat het kind ziet is ook wat vergeleken wordt | Float-vergelijking met afgeronde weergave |
| Referentie = geschikte eigen poging die vóór het starten bekend is, als gecontroleerde WPM-momentopname bewaard | Een andere tab mag tijdens het typen het doel niet veranderen; duplicaten behouden hun vergelijking | Pas bij opslaan het vorige resultaat kiezen, of persoonlijk record (beste) |

## Open, bewust niet opgelost

Geen ouderinstelling, geen aanpasbare drempel, geen validatie met kinderen. Het eerste gebruik
door de eigenaar met zijn zoon moet uitwijzen of de tweede poging helpt of frustreert en of het
tempodoel onnauwkeurig haastwerk uitlokt.
