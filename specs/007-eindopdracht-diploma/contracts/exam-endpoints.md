# Contract: eindopdracht en diploma

## `GET /eindopdracht/`
- Anoniem, ongeverifieerd of route niet af → `200`, uitlegpagina (`exam_locked.html`) met resterend aantal opdrachten; geen typpagina.
- Ontgrendeld → `200`, typpagina voor de gekozen tekst (`exercise.html`, `exam=true`). Tekst ≠ tekst van de laatste eindopdrachtpoging.
- Alleen GET.

## `GET /oefening/eind-N/`
Vergrendeld → dezelfde uitlegpagina (geen start). Ontgrendeld → typpagina, behalve als dit de tekst van de laatste poging is: dan redirect naar `/eindopdracht/`. Onbekend nummer → 404.

## `POST /oefening/eind-N/resultaat/`
Bestaande opslag, extra regels:

| Situatie | Antwoord |
|----------|----------|
| gast / ongeverifieerd | `403` (bestaand) |
| bevestigd maar route niet af | `403`, `{"saved": false, "error": "…na de oefenroute…"}` |
| `paused` ontbreekt of is geen bool | `400` |
| `paused` op een niet-eindopdrachtslug | `400` |
| `reference_id` op eindopdracht | `400` (alleen lange teksten) |
| herhaald `attempt_id`, gelijke tellers en vlag | `200`, zelfde uitkomst, `duplicate: true` |
| herhaald `attempt_id`, andere gegevens | `409` |

Body: `{active_ms, correct, errors, attempt_id, paused}`. Succes (`201`/`200`) bevat naast de bestaande velden:

```json
"exam": {"accuracy_met": true, "speed_met": true, "paused": false, "passed": true,
         "accuracy": 93.1, "wpm": 21.4, "diploma_earned": true, "diploma_url": "/diploma/",
         "first_pass": true}
```
`accuracy` en `wpm` zijn naar beneden afgekapt op één decimaal. `diploma_earned` geldt voor de gebruiker (ook door een eerdere poging); `first_pass` is waar als déze poging het diploma opleverde.

## `GET /diploma/` (login vereist)
- Verdiend → printbaar diploma (naam alleen op scherm), datum, nauwkeurigheid en tempo van de eerste geslaagde poging, normen, kleine vermelding "geen officieel certificaat". Optioneel "beste resultaat".
- Niet verdiend → status en weg ernaartoe. Geen diploma-markup.
- Anoniem → redirect naar login.
