# Datamodel: Begeleide voortgang

## Attempt (uitgebreid)

| Veld | Type | Betekenis |
|---|---|---|
| `attempt_id` | UUID, null | Door de browser gekozen id per voltooide poging; uniek per `(user, attempt_id)`. Leeg bij oude rijen. |
| `goal_version` | smallint, default 0 | 0 = oud/geen beoordeling; 1 = beoordeeld op 90% ongeronde nauwkeurigheid. |
| `tempo_reference_wpm` | smallint, null | Vorig eigen tempo (migratie 0003) waarmee deze poging vergeleken wordt; vastgelegd bij opslaan, null = startpunt. |

Overige velden en `accuracy`/`stars` blijven ongewijzigd. Afgeleid: `goal_met` (alleen voor
versie 1), `tempo_wpm`.

## RouteAdvance (nieuw)

`user` (cascade), `exercise_slug` (route-stap), `created_at`; uniek per `(user, exercise_slug)`.
Bestaat alleen na de bewuste keuze "Toch verder, later oefenen" bij staat `choice`.

## Afgeleide staat per routestap

Uit de pogingen van de gebruiker voor die stap (+ `RouteAdvance`):

| Staat | Voorwaarde (in volgorde) | Label | Doorgang |
|---|---|---|---|
| `met` | ≥1 poging versie 1 met doel gehaald | doel gehaald | open |
| `advanced` | `RouteAdvance` bestaat | nog oefenen | open |
| `legacy` | ≥1 oude poging (versie 0) | geoefend | open, nooit retroactief |
| `choice` | ≥2 lage versie-1-pogingen | nog oefenen | gesloten tot keuze of doel |
| `retry` | 1 lage versie-1-poging | nog oefenen | gesloten tot herkansing |
| `none` | geen pogingen | — | open |

`practiced` = ≥1 poging (telt voor "x van 136 geoefend"). `passed` = `met`/`advanced`/`legacy`.
Een stap met `retry`/`choice` blokkeert later liggende routestappen via directe URL's voor de
ingelogde gebruiker; `next` is de eerste niet-`passed` stap.

## Temporeferentie (vaste momentopname)

Berekend per eigen en eerdere pogingen op dezelfde `lang-N`: geschikt = ≥90% ruwe nauwkeurigheid,
`target_length ≥ 150`, `active_ms ≥ 20000`. De pagina krijgt de laatste geschikte poging als
`{id, wpm}`. Bij het starten wordt die referentie voor de huidige poging vastgezet; de client
verstuurt alleen het id. De server controleert eigenaar, tekst en geschiktheid en bewaart de
afgeleide WPM als `tempo_reference_wpm`. Doel = afgeronde referentie + 1.
Een andere tab of opslagretry verandert deze vergelijking niet. Het opslagantwoord geeft de
nieuwste referentie voor de volgende poging; zonder referentie is de meting een startpunt.

## Migratie

`0002_guided_progress`: twee kolommen met veilige defaults, uniciteit, nieuw model.
`0003_tempo_reference`: nullable referentie-WPM voor nieuwe vergelijkingen.
Bestaande meetgegevens blijven behouden. Back-up vóór update: `deploy/backup.sh`.

## Gast

Geen serverdata. Tijdelijk in `sessionStorage` (`typgeit:begeleiding:v1`): per routestap-slug het aantal
lage pogingen, of het doel gehaald is en of de keuze gemaakt is. Geen tekst, geen toetsprofiel.
