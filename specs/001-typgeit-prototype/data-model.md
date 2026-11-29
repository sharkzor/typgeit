# Datamodel

- **User** (allauth/Django, e-mail als login) + `EmailAddress` (verified/primary). Geen leeftijd of naam.
- **Exercise**: code-catalogus (`slug`, titel, leerdoel, uitleg, tekst, aandachtspunt) in `apps/course/exercises.py`; niet in DB.
- **Attempt** (DB): `user` FK (CASCADE), `exercise_slug`, `created_at`, `active_ms` (1..3 600 000),
  `correct_keystrokes`, `error_keystrokes`, `target_length`. Afgeleid: nauwkeurigheid.
  Validatie: slug moet bestaan; `correct == target_length` (oefening afgerond), `0 ≤ errors ≤ 2000`.
  Geen getypte tekst.
