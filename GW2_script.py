import json
import random
import string
import time
import urllib.parse
import urllib.request
import urllib.error

# SETTINGS
DEFAULT_TARGET = "1234"      # used if you just press Enter at the tag prompt
ALLOW_REPEATING_DIGITS = False  # False = every digit in the tag must be different
MAX_ATTEMPTS = 9999
DELAY = 0.1

MIN_LEN = 3
MAX_LEN = 27

# Only used when you load your own word list file
WORD_MIN_LEN = 3
WORD_MAX_LEN = 10

API_URL = "https://account.arena.net/ws/username"

# Built-in word lists used for "normal looking" usernames
ADJECTIVES = [
    "brave", "swift", "silent", "crimson", "golden", "frozen", "wild", "ancient",
    "hidden", "lucky", "mighty", "noble", "fierce", "gentle", "dark", "bright",
    "lone", "rogue", "stormy", "silver", "iron", "mystic", "grim", "calm",
    "eager", "bold", "clever", "daring", "fearless", "rusty", "savage", "sly",
    "steady", "stout", "wicked", "winter", "burning", "hollow", "lunar", "solar",
    "cosmic", "royal", "humble", "jolly", "mellow", "quiet", "rapid", "sneaky",
    "radiant", "restless", "wandering", "eternal", "feral", "gilded", "twilight",
]

NOUNS = [
    "wolf", "falcon", "raven", "dragon", "knight", "ranger", "hunter", "wizard",
    "archer", "warrior", "phantom", "ghost", "tiger", "bear", "fox", "hawk",
    "eagle", "viper", "panther", "lion", "shield", "blade", "arrow", "hammer",
    "spear", "flame", "frost", "storm", "thunder", "river", "mountain", "forest",
    "ember", "comet", "star", "moon", "sun", "ocean", "wind", "stone", "crown",
    "banner", "guardian", "wanderer", "traveler", "sage", "scout", "rider",
    "drifter", "champion", "bandit", "pirate", "golem", "spirit", "shade",
    "drake", "griffin", "phoenix", "serpent", "badger", "otter", "owl", "stag",
    "crow", "lynx", "cobra", "mage", "paladin", "monk", "bard",
]

# ---------------------------------------------------------------- INPUT


def ask_yes_no(question):
    while True:
        answer = input(question + " (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Please type y or n.")


def load_wordlist(path):
    """Load one word per line, keeping only plain A-Z words of a sane length."""
    words = set()

    with open(path, "r", encoding="utf-8", errors="ignore") as file:
        for line in file:
            word = line.strip()

            if (word.isascii() and word.isalpha()
                    and WORD_MIN_LEN <= len(word) <= WORD_MAX_LEN):
                words.add(word.lower())

    return sorted(words)


email = input("Enter your registration email: ").strip()

if not email:
    print("Email cannot be empty.")
    raise SystemExit

# Tag you want to hunt for
def tag_problem(tag):
    """Return a message if the tag is not acceptable, otherwise None."""
    if not (tag.isascii() and tag.isdigit() and len(tag) == 4):
        return "The tag must be exactly 4 digits (0-9)."

    if not ALLOW_REPEATING_DIGITS and len(set(tag)) != len(tag):
        return ("No repeating digits allowed (e.g. 0000, 0909 and 1999 are "
                "rejected). Every digit must be different.")

    return None


while True:
    TARGET = input(
        f"Tag you want, 4 digits (press Enter for {DEFAULT_TARGET}): "
    ).strip().lstrip("#.")

    if not TARGET:
        TARGET = DEFAULT_TARGET

    problem = tag_problem(TARGET)

    if problem is None:
        break

    print(problem)

# y = random letters, n = real words
completely_random = ask_yes_no("Completely random usernames (random letters)?")

use_spaces = ask_yes_no("Include spaces in usernames?")

keywords = []

if not completely_random:
    raw_keywords = input(
        "Keywords to include in the name (comma separated, or leave blank): "
    ).strip()

    for kw in raw_keywords.split(","):
        kw = " ".join(kw.split())  # trim and collapse repeated spaces

        if not kw:
            continue

        if not use_spaces:
            kw = kw.replace(" ", "")

        if not all(c in string.ascii_letters or c == " " for c in kw):
            print(f"Skipping '{kw}' (only letters and spaces allowed, "
                  f"no numbers or special characters).")
            continue

        if len(kw) > MAX_LEN:
            print(f"Skipping '{kw}' (longer than {MAX_LEN} characters).")
            continue

        if kw not in keywords:
            keywords.append(kw)

    if raw_keywords and not keywords:
        print("No valid keywords entered, using words only.")

custom_words = []

if not completely_random:
    path = input(
        "Path to a big word list file (one word per line), or leave blank "
        "for the built-in list: "
    ).strip().strip('"').strip("'")

    if path:
        try:
            custom_words = load_wordlist(path)
            print(f"Loaded {len(custom_words)} usable words.")
            if not custom_words:
                print("No usable words found, using the built-in list.")
        except OSError as error:
            print(f"Could not read that file ({error}). Using the built-in list.")

tested = set()

# ------------------------------------------------------------ GENERATION


def random_letters(length):
    return "".join(random.choices(string.ascii_lowercase, k=length))


def random_name_with_spaces(length):
    """Random letters of the given length with single spaces placed inside.
    Never starts/ends with a space and never has two spaces in a row."""
    chars = list(random_letters(length))

    for i in range(1, length - 1):
        if chars[i - 1] != " " and random.random() < 0.15:
            chars[i] = " "

    return "".join(chars)


def random_filler_word():
    if custom_words:
        return random.choice(custom_words).capitalize()

    return random.choice(random.choice((ADJECTIVES, NOUNS))).capitalize()


def build_random_name():
    length = random.randint(MIN_LEN, MAX_LEN)

    if use_spaces:
        return random_name_with_spaces(length)

    return random_letters(length)


def build_word_name():
    if keywords:
        # Random selection and order of keywords
        parts = random.sample(keywords, k=random.randint(1, len(keywords)))

        # Add real words around the keywords so the name reads normally
        for _ in range(random.randint(1, 2)):
            parts.insert(random.randint(0, len(parts)), random_filler_word())
    else:
        # No keywords: adjective + noun style names, sometimes with extras
        if custom_words:
            parts = [random_filler_word(), random_filler_word()]
        else:
            parts = [random.choice(ADJECTIVES).capitalize(),
                     random.choice(NOUNS).capitalize()]

        if random.random() < 0.3:
            parts.append(random_filler_word())

    separator = " " if use_spaces else ""
    return separator.join(parts)


def is_valid(name):
    if not (MIN_LEN <= len(name) <= MAX_LEN):
        return False
    if name != name.strip():
        return False
    if "  " in name:
        return False
    return True


def generate_username():
    # Guard so the script can't loop forever if every combination was used
    for _ in range(2000):
        name = build_random_name() if completely_random else build_word_name()

        if not is_valid(name):
            continue

        key = name.lower()
        if key in tested:
            continue

        tested.add(key)
        return name

    return None


# --------------------------------------------------------------- REQUEST

def check_username(username):
    params = {
        "_t": str(int(time.time() * 1000)),
        "email": email,
        "displayname": username
    }

    query = urllib.parse.urlencode(params)
    url = API_URL + "?" + query

    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "Mozilla/5.0"
        }
    )

    with urllib.request.urlopen(request, timeout=15) as response:
        data = json.loads(response.read().decode("utf-8"))

    return str(data["suffix"])


# ------------------------------------------------------------------ MAIN

print("\n" + "=" * 45)
print("       GUILD WARS 2 USERNAME HUNTER")
print("=" * 45)
print("Target suffix:", TARGET)
print("Maximum attempts:", MAX_ATTEMPTS)
print("Delay:", DELAY, "seconds")
print("Length:", f"{MIN_LEN}-{MAX_LEN}")
print("Mode:", "random letters" if completely_random else "real words")
print("Spaces:", "yes" if use_spaces else "no")
if not completely_random:
    print("Keywords:", ", ".join(keywords) if keywords else "none")
    print("Word list:", f"{len(custom_words)} words (custom)" if custom_words
          else "built-in")
print("=" * 45 + "\n")

for attempt in range(1, MAX_ATTEMPTS + 1):

    username = generate_username()

    if username is None:
        print("Ran out of new username combinations to try.")
        break

    try:
        suffix = check_username(username)

        print(
            f"[{attempt}/{MAX_ATTEMPTS}] "
            f"{username} -> {suffix}"
        )

        if suffix == TARGET:

            print("\n" + "=" * 45)
            print("          TARGET FOUND!")
            print("=" * 45)
            print("Username:", username)
            print("Guild Wars 2 tag:", "#" + suffix)
            print("=" * 45)

            with open("FOUND_USERNAME.txt", "w") as file:
                file.write(username + "#" + suffix)

            print("Saved to FOUND_USERNAME.txt")
            break

    except urllib.error.HTTPError as error:

        print("HTTP error:", error.code)

        if error.code == 429:
            print("Rate limit reached. Stopping.")
            break

        if error.code in (401, 403):
            print("Request rejected. Stopping.")
            break

    except Exception as error:

        print("Error:", error)
        print("Stopping search.")
        break

    if attempt < MAX_ATTEMPTS:
        time.sleep(DELAY)

else:
    print("\nNo matching username found in this batch.")

print("\nSearch complete.")
input("Press Enter to exit...")
