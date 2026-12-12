# Contract: wis-eindpunten

| Naam | Pad | Methode | Auth |
|---|---|---|---|
| `reset_progress` | `/voortgang/wissen/` | GET, POST | `login_required` |
| `reset_module` | `/voortgang/wissen/module/<int>/` | GET, POST | `login_required` |

- Anoniem (GET of POST): 302 naar aanmelden. Andere methoden: 405.
- Module buiten 1..6 (ook 0): 404, nooit een wissing. Negatief matcht de URL niet (404).
- **GET**: 200, toont aantallen pogingen en bewuste keuzes, wat blijft staan, en een formulier
  met CSRF-token en "Ja, wis en begin opnieuw" / "Nee, terug". Bij 0 items: "Er is niets te
  wissen", geen formulier. Wijzigt nooit iets.
- **POST** zonder geldig CSRF-token: 403, niets gewist.
- **POST** met token: atomair verwijderen voor `request.user`; 302 naar `home` met
  `messages.success` ("… is gewist …") of `messages.info` ("Er was niets te wissen.").
  Herhaald POSTen is veilig. Account en sessie blijven.
- Geen JSON-API, geen logging van de gewiste inhoud.
