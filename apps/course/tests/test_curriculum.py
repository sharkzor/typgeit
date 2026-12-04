import re

from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from apps.course.content_repeat import FINAL_TEXTS as FINAL_DATA
from apps.course.curriculum import KEY_FINGERS, finger_help
from apps.course.exercises import EXERCISES
from apps.course.keyboard import KEY_BY_ID, key_ids, keyboard_for
from apps.course.lexicon import LEXICON
from apps.course.models import Attempt
from apps.course.route import (
    ALL_ROUTE_KEYS,
    FINAL_TEXTS,
    MODULES,
    PRACTICE,
    REPEATS_BY_MODULE,
    ROUTE_SLUGS,
    STEPS,
    keys_through_module,
    known_keys_before,
    known_keys_through,
    route_progress,
)

from .test_app import SLUG, make_user, post_result

FIRST, SECOND, LAST = ROUTE_SLUGS[0], ROUTE_SLUGS[1], ROUTE_SLUGS[-1]
M1 = [s.slug for s in MODULES[0].steps]
M2_FIRST = MODULES[1].steps[0].slug
LEGACY_MODULE1_TEXTS = {
    "start-1-1": None,
    "start-6-3": "ik lees de les",
    "start-6-4": "die kei is dik",
}
OLD_TO_NEW_ORDER = [
    ("fj ", 1),
    ("dk", 1),
    ("sl", 1),
    ("ei", 1),
    ("a", 2),
    ("gh", 2),
    ("ru", 3),
    ("ty", 3),
    ("op", 4),
    ("wq", 4),
    ("vm", 5),
    ("bn", 5),
    ("c", 5),
    ("xz", 5),
]
REAL_Q_WORDS = {"quad", "quasi", "quota", "quiz"}
WORDY = ("words", "sentence")


def words_of(text):
    return [w.lower() for w in re.findall(r"[A-Za-z]+", text)]


class RouteStructureTests(SimpleTestCase):
    def test_counts_and_unique_slugs(self):
        self.assertEqual(len(MODULES), 6)
        self.assertEqual([len(m.steps) for m in MODULES][0], 24)
        self.assertEqual(len(ROUTE_SLUGS), len(set(ROUTE_SLUGS)))
        for module in MODULES:
            self.assertGreaterEqual(len(module.moments), 4 if module.number > 1 else 6)
            for moment in module.moments:
                self.assertEqual(len(moment.steps), 4)
        legacy = {e.slug for e in EXERCISES}
        self.assertFalse(legacy & set(ROUTE_SLUGS))
        self.assertFalse(legacy & {p.slug for p in PRACTICE})
        self.assertFalse(set(ROUTE_SLUGS) & {p.slug for p in PRACTICE})
        for slug in [*ROUTE_SLUGS, *(p.slug for p in PRACTICE)]:
            self.assertLessEqual(len(slug), 64)

    def test_module_one_identities_and_texts_are_unchanged(self):
        self.assertEqual(M1[0], "start-1-1")
        self.assertEqual(M1[-1], "start-6-4")
        self.assertEqual(M1[:4], [f"start-1-{n}" for n in range(1, 5)])
        by_slug = {s.slug: s for s in STEPS}
        self.assertEqual(by_slug["start-6-3"].text, "ik lees de les")
        self.assertEqual(by_slug["start-6-4"].text, "die kei is dik")

    def test_new_keys_follow_curriculum_order(self):
        order = [
            ("".join(s.new_keys), s.module)
            for s in STEPS
            if s.new_keys and s.module < 6 and not (s.module == 1 and s.moment == 1)
        ]
        self.assertEqual(order, OLD_TO_NEW_ORDER[1:])
        module6 = [("".join(s.new_keys)) for s in MODULES[5].steps if s.new_keys]
        self.assertEqual(
            module6,
            ["QWERTASDFGZXCVB", "YUIOPHJKLNM", ".,", "?!", "12345", "67890"],
        )

    def test_all_letters_digits_and_marks_are_taught_exactly_once(self):
        taught = [k for s in STEPS for k in s.new_keys]
        self.assertEqual(len(taught), len(set(taught)))
        lower = set("abcdefghijklmnopqrstuvwxyz")
        self.assertLessEqual(lower, ALL_ROUTE_KEYS)
        self.assertLessEqual(
            set("0123456789.,?!") | set("ABCDEFGHIJKLMNOPQRSTUVWXYZ"), ALL_ROUTE_KEYS
        )


class ContentInvariantTests(SimpleTestCase):
    def test_route_texts_use_only_introduced_keys(self):
        for step in STEPS:
            self.assertLessEqual(set(step.text), known_keys_through(step), step.slug)
            self.assertNotIn("  ", step.text)
            self.assertEqual(step.text, step.text.strip())
            self.assertTrue(step.goal and step.explanation and step.tip)

    def test_warmups_contain_no_later_keys_and_start_every_moment_after_the_first(self):
        for module in MODULES:
            for moment in module.moments:
                first = moment.steps[0]
                is_start = module.number == 1 and moment.number == 1
                self.assertEqual(first.is_warmup, not is_start, first.slug)
                if first.is_warmup:
                    self.assertFalse(first.new_keys)
                    self.assertLessEqual(set(first.text), known_keys_before(first), first.slug)
                for step in moment.steps[1:]:
                    self.assertFalse(step.is_warmup)

    def test_new_keys_are_introduced_in_a_dedicated_second_step(self):
        for step in STEPS:
            if step.module > 1 and step.new_keys:
                self.assertEqual(step.position, 2, step.slug)
                self.assertTrue(set(step.text) & set(step.new_keys), step.slug)

    def test_practice_texts_use_only_keys_through_their_module(self):
        for p in PRACTICE:
            allowed = ALL_ROUTE_KEYS if p.kind == "final" else keys_through_module(p.module)
            self.assertLessEqual(set(p.text), allowed, p.slug)

    def test_every_taught_key_returns_later(self):
        for char in sorted(ALL_ROUTE_KEYS - set("ABCDEFGHIJKLMNOPQRSTUVWXYZ")):
            uses = [s for s in STEPS if char in s.text and char not in s.new_keys]
            practice = [p for p in PRACTICE if char in p.text]
            self.assertTrue(uses or practice, char)
            self.assertGreaterEqual(len(uses) + len(practice), 2, char)

    def test_word_sentence_and_long_texts_use_only_reviewed_words(self):
        for item in [*STEPS, *PRACTICE]:
            if getattr(item, "style", "drill") in WORDY:
                unknown = set(words_of(item.text)) - LEXICON
                self.assertFalse(unknown, f"{item.slug}: {sorted(unknown)}")
        used = {w for i in [*STEPS, *PRACTICE] if i.style in WORDY for w in words_of(i.text)}
        self.assertFalse(LEXICON - used, "ongebruikte woorden in de lijst")

    def test_q_only_in_real_words_and_x_only_in_known_words(self):
        for item in [*STEPS, *PRACTICE]:
            if item.style in WORDY:
                for word in words_of(item.text):
                    if "q" in word:
                        self.assertIn(word, REAL_Q_WORDS, item.slug)
        for word in LEXICON:
            if "x" in word:
                self.assertIn(
                    word,
                    {"taxi", "mix", "extra", "examen", "xylofoon", "excuus", "exact"},
                    word,
                )

    def test_texts_are_distinct_and_drills_are_labelled(self):
        texts = [i.text for i in [*STEPS, *PRACTICE]]
        self.assertEqual(len(set(texts)), len(texts))
        first_words = next(s for s in STEPS if s.style != "drill")
        self.assertEqual((first_words.module, first_words.moment, first_words.position), (1, 5, 3))
        self.assertTrue(all(s.style == "drill" for s in MODULES[0].steps if s.moment < 5))

    def test_authored_text_has_no_stray_symbols(self):
        allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,?!")
        for item in [*STEPS, *PRACTICE]:
            self.assertLessEqual(set(item.text), allowed, item.slug)


class RepeatAreaContentTests(SimpleTestCase):
    def test_three_repeats_per_module_and_six_long_texts(self):
        for module in MODULES:
            self.assertGreaterEqual(len(REPEATS_BY_MODULE[module.number]), 3)
        self.assertEqual(sum(len(v) for v in REPEATS_BY_MODULE.values()), 18)
        self.assertEqual(len(FINAL_TEXTS), 6)
        self.assertEqual(len(FINAL_DATA), 6)
        for p in FINAL_TEXTS:
            self.assertTrue(150 <= len(p.text) <= 500, (p.slug, len(p.text)))
            self.assertLessEqual(len(p.text), 2000)
        self.assertEqual(len({p.title for p in FINAL_TEXTS}), 6)

    def test_long_texts_are_saveable_and_not_endless(self):
        # de server staat 2000 foute toetsen toe; elke tekst blijft ruim onder die grens
        self.assertTrue(all(len(p.text) < 2000 for p in PRACTICE))


class FingerAndKeyboardTests(SimpleTestCase):
    def test_every_lowercase_digit_and_mark_has_finger_guidance(self):
        taught = {k for s in STEPS for k in s.new_keys if not k.isupper() and k not in "?!"}
        self.assertEqual(taught, set(KEY_FINGERS))

    def test_home_row_bugfix_middle_fingers_rest_on_d_and_k(self):
        self.assertEqual(KEY_FINGERS["d"][1], "middelvinger")
        self.assertEqual(KEY_FINGERS["k"][1], "middelvinger")
        self.assertEqual(KEY_FINGERS["s"][1], "ringvinger")
        self.assertEqual(KEY_FINGERS["l"][1], "ringvinger")
        self.assertEqual(KEY_FINGERS["f"][1], KEY_FINGERS["j"][1])
        self.assertIn("boven de d", KEY_FINGERS["e"][2])

    def test_schematic_keyboard_agrees_with_the_finger_table(self):
        names = {
            "pink": "pink",
            "ring": "ringvinger",
            "middle": "middelvinger",
            "index": "wijsvinger",
        }
        hands = {"left": "linkerhand", "right": "rechterhand"}
        for char, (hand, finger, _) in KEY_FINGERS.items():
            if char == " ":
                continue
            key = KEY_BY_ID[key_ids(char)[-1]]
            self.assertEqual(hands[key["hand"]], hand, char)
            self.assertEqual(names[key["finger"]], finger, char)

    def test_capitals_use_the_opposite_hand_shift(self):
        self.assertEqual(key_ids("A"), ["shift_r", "a"])
        self.assertEqual(key_ids("J"), ["shift_l", "j"])
        self.assertEqual(key_ids("?"), ["shift_l", "slash"])
        self.assertEqual(key_ids("!"), ["shift_r", "1"])
        self.assertIn("Shift", finger_help("A"))

    def test_keyboard_state_marks_new_known_and_later_keys(self):
        states = {k["id"]: k["state"] for k in keyboard_for(set("fj "), ["f", "j"])}
        self.assertEqual(states["f"], "new")
        self.assertEqual(states["space"], "known")
        self.assertEqual(states["q"], "later")
        spoken = next(k["spoken"] for k in keyboard_for(set("fj"), []) if k["id"] == "d")
        self.assertIn("middelvinger", spoken)


class ProgressLogicTests(SimpleTestCase):
    def test_unique_count_and_first_unpracticed_next(self):
        state = route_progress([FIRST, FIRST, SLUG, ROUTE_SLUGS[2]])
        self.assertEqual(state["count"], 2)
        self.assertEqual(state["next"].slug, SECOND)
        self.assertEqual(state["modules"][1]["total"], 24)
        self.assertEqual(state["modules"][1]["count"], 2)

    def test_practice_and_legacy_never_count_towards_route(self):
        slugs = [p.slug for p in PRACTICE] + [e.slug for e in EXERCISES]
        state = route_progress(slugs)
        self.assertEqual(state["count"], 0)
        self.assertEqual(state["next"].slug, FIRST)

    def test_last_step_alone_does_not_complete_anything(self):
        state = route_progress([LAST])
        self.assertEqual((state["count"], state["next"].slug), (1, FIRST))
        self.assertFalse(state["all_done"])
        self.assertFalse(state["modules"][6]["complete"])

    def test_module_completion_is_independent_and_next_crosses_modules(self):
        state = route_progress(M1)
        self.assertTrue(state["modules"][1]["complete"])
        self.assertFalse(state["all_done"])
        self.assertEqual(state["next"].slug, M2_FIRST)
        self.assertEqual(state["review"].module, 1)
        out_of_order = route_progress([*ROUTE_SLUGS[24:30], FIRST])
        self.assertEqual(out_of_order["next"].slug, SECOND)
        self.assertEqual(out_of_order["modules"][2]["count"], 6)

    def test_all_route_done_only_with_every_step(self):
        self.assertTrue(route_progress(ROUTE_SLUGS)["all_done"])
        partial = route_progress(ROUTE_SLUGS[:-1])
        self.assertFalse(partial["all_done"])
        self.assertEqual(partial["next"].slug, LAST)
        self.assertEqual(partial["count"], len(ROUTE_SLUGS) - 1)

    def test_warmup_alternative_after_return(self):
        self.assertIsNone(route_progress([])["warmup"])
        self.assertEqual(route_progress([FIRST])["warmup"].slug, FIRST)
        self.assertEqual(route_progress(M1[:4])["warmup"].slug, M1[0])
        self.assertEqual(route_progress(M1[:6])["warmup"].slug, M1[4])
        self.assertEqual(route_progress(M1)["warmup"].slug, M1[20])


class HomeAndExplanationTests(TestCase):
    def test_signed_in_home_is_compact_for_verified_and_unverified(self):
        for email, verified in (("v@example.com", True), ("u@example.com", False)):
            self.client.force_login(make_user(email, verified))
            home = self.client.get(reverse("home")).content.decode()
            self.assertEqual(home.count("<h1"), 1)
            self.assertIn("Jouw oefenroute", home)
            self.assertNotIn("Grote sprongen", home)
            self.assertNotIn("welcome-text", home)
            self.assertNotIn("mascot-scene", home)
            self.assertNotIn("Zes modules met kleine oefenmomenten", home)
            self.assertIn('id="oefenroute"', home)
            self.assertEqual(home.count('class="module-panel"'), 6)
            self.assertIn(reverse("explanation"), home)
            self.client.logout()

    def test_guest_home_keeps_short_welcome_without_policy_text(self):
        home = self.client.get(reverse("home")).content.decode()
        self.assertEqual(home.count("<h1"), 1)
        self.assertIn("Grote sprongen", home)
        self.assertIn("mascot-scene", home)
        self.assertIn(reverse("explanation"), home)
        self.assertNotIn("90%", home)
        self.assertNotIn("tempodoel", home)

    def test_explanation_is_public_linked_and_uses_policy_constants(self):
        for client in (self.client, self.client_class()):
            response = client.get(reverse("explanation"))
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, reverse("explanation"))
        self.client.force_login(make_user("e@example.com"))
        page = self.client.get(reverse("explanation"))
        self.assertContains(page, "136 korte opdrachten")
        self.assertContains(page, "6 modules, 34 oefenmomenten")
        self.assertContains(page, "(20 van de 136)")
        self.assertContains(page, "(116)")
        self.assertContains(page, "minstens 90%")
        for module, goal in {1: 5, 2: 8, 3: 10, 4: 12, 5: 15, 6: 20}.items():
            self.assertContains(page, f"Module {module}: {goal}")
        self.assertContains(page, "60%, 75%, 85%, 95%")
        self.assertContains(page, "Zonder account")
        self.assertContains(page, "prototype")
        self.assertEqual(self.client.post(reverse("explanation")).status_code, 405)

    def test_signed_in_home_keeps_next_step_and_needs_details(self):
        user = make_user("n@example.com")
        self.client.force_login(user)
        response = self.client.get(reverse("home"))
        self.assertContains(response, "Start de oefenroute")
        self.assertContains(response, reverse("exercise", args=[FIRST]))
        self.assertContains(response, "Begin bij opdracht 1")
        post_result(
            self.client,
            {"active_ms": 5000, "correct": len(STEPS[0].text), "errors": 500},
            FIRST,
        )
        home = self.client.get(reverse("home"))
        self.assertContains(home, "Ga verder met de oefenroute")
        self.assertContains(home, "Nog oefenen (1)")
        self.assertContains(home, "Eerst nog even opnieuw proberen")
        self.assertContains(home, 'aria-current="step"')


class RoutePagesTests(TestCase):
    def test_guest_reaches_every_step_and_practice_text(self):
        for slug in [*ROUTE_SLUGS, *(p.slug for p in PRACTICE)]:
            response = self.client.get(reverse("exercise", args=[slug]))
            self.assertEqual(response.status_code, 200, slug)
            self.assertContains(response, 'data-can-save="false"')
            self.assertContains(response, "Schema van een QWERTY-toetsenbord")
        self.assertEqual(self.client.get(reverse("exercise", args=[SLUG])).status_code, 200)
        self.assertEqual(self.client.get(reverse("practice")).status_code, 200)
        self.assertEqual(Attempt.objects.count(), 0)

    def test_guest_home_shows_route_without_tracking_claims(self):
        home = self.client.get(reverse("home"))
        self.assertContains(home, "onthoudt de typgeit niet welke opdrachten")
        self.assertContains(home, "Start de oefenroute")
        self.assertContains(home, "Module 6")
        self.assertNotContains(home, "opdrachten geoefend")
        self.assertNotContains(home, "Later misschien")
        self.assertEqual(home.content.decode().count('class="module-panel"'), 6)
        for exercise in EXERCISES:
            self.assertContains(home, exercise.title)

    def test_guest_cannot_save_route_step(self):
        response = post_result(self.client, {"active_ms": 1, "correct": 1, "errors": 0}, FIRST)
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Attempt.objects.count(), 0)

    def test_end_of_moment_and_module_offer_stop_and_voluntary_continue(self):
        response = self.client.get(reverse("exercise", args=[M1[3]]))
        self.assertContains(response, "Klaar voor nu")
        self.assertContains(response, reverse("exercise", args=[M1[4]]))
        mid = self.client.get(reverse("exercise", args=[FIRST]))
        self.assertContains(mid, "Volgende opdracht")
        self.assertNotContains(mid, "Klaar voor nu")
        end_m1 = self.client.get(reverse("exercise", args=[M1[-1]]))
        self.assertContains(end_m1, "Deze module zit erop")
        self.assertContains(end_m1, reverse("exercise", args=[M2_FIRST]))
        self.assertContains(end_m1, "Herhaalplek")
        last = self.client.get(reverse("exercise", args=[LAST]))
        self.assertContains(last, "niet dat je al blind kunt typen")

    def test_plain_sentence_note_only_without_capitals_and_marks(self):
        plain = self.client.get(reverse("exercise", args=["start-6-3"]))
        self.assertContains(plain, "zonder hoofdletter en punt")
        capital = next(s for s in STEPS if s.style == "sentence" and s.module == 6)
        page = self.client.get(reverse("exercise", args=[capital.slug]))
        self.assertNotContains(page, "zonder hoofdletter en punt")

    def test_practice_page_is_voluntary_and_not_part_of_the_route(self):
        page = self.client.get(reverse("exercise", args=["herhaal-3-2"]))
        self.assertContains(page, "telt niet mee voor de oefenroute")
        self.assertContains(page, "Andere herhaaltekst")
        self.assertContains(page, reverse("practice"))
        hub = self.client.get(reverse("practice"))
        for p in PRACTICE:
            self.assertContains(hub, reverse("exercise", args=[p.slug]))
        self.assertContains(hub, "geen tijdslimiet")
        self.assertNotContains(hub, "streak")

    def test_saved_progress_is_per_user_and_scores_do_not_gate(self):
        user, other = make_user("a@example.com"), make_user("b@example.com")
        self.client.force_login(user)
        by_slug = {s.slug: s for s in STEPS}
        for slug in (FIRST, FIRST, ROUTE_SLUGS[2]):
            response = post_result(
                self.client,
                {"active_ms": 5000, "correct": len(by_slug[slug].text), "errors": 500},
                slug,
            )
            self.assertEqual(response.status_code, 201)
        Attempt.objects.create(
            user=other,
            exercise_slug=SECOND,
            active_ms=1,
            correct_keystrokes=1,
            error_keystrokes=0,
            target_length=1,
        )
        home = self.client.get(reverse("home"))
        self.assertContains(home, "2 van 136 opdrachten geoefend")
        self.assertContains(home, "2 van 24")
        self.assertContains(home, "hier verder")
        self.assertContains(self.client.get(reverse("progress")), "2 van 136 opdrachten geoefend")
        self.client.force_login(other)
        self.assertContains(self.client.get(reverse("home")), "1 van 136 opdrachten geoefend")

    def test_repeat_attempts_save_but_do_not_fill_route_counters(self):
        user = make_user("r@example.com")
        self.client.force_login(user)
        for p in (PRACTICE[0], FINAL_TEXTS[0], FINAL_TEXTS[0]):
            response = post_result(
                self.client, {"active_ms": 9000, "correct": len(p.text), "errors": 3}, p.slug
            )
            self.assertEqual(response.status_code, 201, p.slug)
        self.assertEqual(Attempt.objects.filter(user=user).count(), 3)
        home = self.client.get(reverse("home"))
        self.assertNotContains(home, "opdrachten geoefend.</strong> Volgende")
        self.assertContains(home, "Begin bij opdracht 1")
        hub = self.client.get(reverse("practice"))
        self.assertContains(hub, "2× geoefend")
        self.assertContains(self.client.get(reverse("progress")), FINAL_TEXTS[0].title)

    def test_save_requires_complete_text_for_long_practice(self):
        user = make_user("l@example.com")
        self.client.force_login(user)
        final = FINAL_TEXTS[1]
        short = post_result(
            self.client,
            {"active_ms": 9000, "correct": len(final.text) - 1, "errors": 0},
            final.slug,
        )
        self.assertEqual(short.status_code, 400)
        many_errors = post_result(
            self.client, {"active_ms": 9000, "correct": len(final.text), "errors": 2000}, final.slug
        )
        self.assertEqual(many_errors.status_code, 201)

    def test_last_step_alone_and_full_completion(self):
        user = make_user("c@example.com")
        self.client.force_login(user)

        def make(slug):
            Attempt.objects.create(
                user=user,
                exercise_slug=slug,
                active_ms=1,
                correct_keystrokes=1,
                error_keystrokes=0,
                target_length=1,
            )

        make(LAST)
        home = self.client.get(reverse("home"))
        self.assertContains(home, "1 van 136 opdrachten geoefend")
        self.assertNotContains(home, "Oefenroute geoefend")
        for slug in ROUTE_SLUGS[:-1]:
            make(slug)
        home = self.client.get(reverse("home"))
        self.assertContains(home, "Oefenroute geoefend")
        self.assertContains(home, "niet dat je al blind kunt typen")

    def test_legacy_attempts_and_urls_remain_valid_and_do_not_count(self):
        user = make_user("d@example.com")
        self.client.force_login(user)
        response = post_result(self.client, {"active_ms": 4000, "correct": 41, "errors": 0}, SLUG)
        self.assertEqual(response.status_code, 201)
        page = self.client.get(reverse("progress"))
        self.assertContains(page, "Geit op de thuisrij")
        self.assertContains(page, "0 van 136 opdrachten geoefend")
        self.assertContains(self.client.get(reverse("home")), "1× geoefend")
