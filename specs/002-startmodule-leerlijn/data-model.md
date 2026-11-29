# Datamodel

Geen databasewijziging. `Attempt` blijft de enige opgeslagen gegevensbron.

| Entiteit | Waar | Velden |
|---|---|---|
| `Step` (opdracht) | `apps/course/curriculum.py` | slug, title, goal, explanation, text, tip, moment (1–6), position (1–4), new_keys, style, `is_warmup` |
| `Moment` | idem | nummer, titel, intro, 4 stappen |
| Vingermap | idem | toets → (hand, vinger, positie-uitleg) voor f j d k s l e i en spatie |
| Modulevoortgang | berekend | `{done, total, next, all_done, completed_slugs}` uit `Attempt.exercise_slug` van de gebruiker |

Regels: elk teken in `text` ∈ eerder geïntroduceerde ∪ `new_keys` van de stap; een
warming-up heeft geen `new_keys` en bevat geen toetsen die later pas komen; slugs zijn uniek en
verschillen van de losse proefoefeningen. Voortgang telt alleen unieke modulestappen van de eigen
gebruiker; herhalingen en losse proefoefeningen tellen niet mee.
