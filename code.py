import random
import string

# ── Word lists by difficulty ─────────────────────────────────
WORDS = {
    "easy":   ["cat", "dog", "sun", "hat", "run", "big", "red", "hot", "cup", "map"],
    "medium": ["table", "piano", "cloud", "brave", "light", "stone", "frost", "crane", "globe", "sword"],
    "hard":   ["jungle", "planet", "bridge", "castle", "flight", "mirror", "oxygen", "basket", "garden", "rocket"],
    "expert": ["umbrella", "question", "tropical", "mountain", "calendar", "notebook", "triangle", "envelope", "absolute", "language"],
}

MAX_GUESSES = {"easy": 10, "medium": 8, "hard": 6, "expert": 5}

# ── Hint engine ──────────────────────────────────────────────
def get_hint(secret, guess):
    hints = []

    # Letter-by-letter feedback (like Wordle)
    feedback = []
    for i, letter in enumerate(guess):
        if i >= len(secret):
            feedback.append(f"'{letter}' — extra letter")
        elif letter == secret[i]:
            feedback.append(f"'{letter}' — correct position ({i+1})")
        elif letter in secret:
            feedback.append(f"'{letter}' — wrong position")
        else:
            feedback.append(f"'{letter}' — not in word")

    hints.append("  Letter hints: " + ",  ".join(feedback))

    # Length comparison
    if len(guess) < len(secret):
        hints.append(f"  Length hint:   Your guess is too SHORT  (secret has {len(secret)} letters)")
    elif len(guess) > len(secret):
        hints.append(f"  Length hint:   Your guess is too LONG   (secret has {len(secret)} letters)")
    else:
        hints.append(f"  Length hint:   Correct length!")

    # Alphabetical hint
    if guess < secret:
        hints.append("  Alpha hint:    The secret word comes LATER alphabetically")
    elif guess > secret:
        hints.append("  Alpha hint:    The secret word comes EARLIER alphabetically")

    # How many letters are correct
    correct_letters = sum(1 for i, l in enumerate(guess) if i < len(secret) and l == secret[i])
    in_word = sum(1 for l in guess if l in secret)
    hints.append(f"  Match hint:    {correct_letters}/{len(secret)} letters in the right spot, "
                 f"{in_word} letter(s) appear somewhere in the word")

    return "\n".join(hints)

def reveal_partial(secret, guesses_so_far):
    """Show letters that have been correctly placed."""
    revealed = []
    all_guessed_letters = set("".join(guesses_so_far))
    for letter in secret:
        if letter in all_guessed_letters:
            revealed.append(letter)
        else:
            revealed.append("_")
    return " ".join(revealed)

# ── Display functions ────────────────────────────────────────
def print_banner():
    print("\n" + "=" * 50)
    print("        SECRET PASSWORD GUESSING GAME")
    print("=" * 50)

def print_divider():
    print("-" * 50)

def show_progress_bar(guesses_used, max_guesses):
    filled = guesses_used
    empty  = max_guesses - guesses_used
    bar    = "[" + "#" * filled + "." * empty + "]"
    print(f"  Guesses: {bar}  {guesses_used}/{max_guesses}")

# ── Scoring ──────────────────────────────────────────────────
def calculate_score(difficulty, guesses_used, max_guesses):
    base = {"easy": 100, "medium": 200, "hard": 350, "expert": 500}
    score = base[difficulty] - (guesses_used - 1) * 20
    return max(score, 10)

# ── Single round ─────────────────────────────────────────────
def play_round(difficulty):
    secret   = random.choice(WORDS[difficulty])
    max_g    = MAX_GUESSES[difficulty]
    guesses  = []

    print_divider()
    print(f"  Difficulty : {difficulty.upper()}")
    print(f"  Word length: {len(secret)} letters")
    print(f"  Max guesses: {max_g}")
    print_divider()
    print("  Hint system: letter positions + length + alphabet order")
    print("  Type 'quit' to give up,  'hint' for a free letter reveal")
    print_divider()

    free_hints = 1  # one free reveal per round

    while len(guesses) < max_g:
        print(f"\n  Partial reveal: {reveal_partial(secret, guesses)}")
        show_progress_bar(len(guesses), max_g)

        guess = input("\n  Your guess: ").strip().lower()

        # Special commands
        if guess == "quit":
            print(f"\n  You gave up. The secret was: '{secret}'")
            return None, len(guesses)

        if guess == "hint":
            if free_hints > 0:
                free_hints -= 1
                # Reveal a random unrevealed letter
                unrevealed = [i for i, l in enumerate(secret)
                              if l not in "".join(guesses)]
                if unrevealed:
                    idx = random.choice(unrevealed)
                    print(f"  Free hint: Letter {idx+1} is '{secret[idx]}'")
                else:
                    print("  All letters have appeared in your guesses already!")
            else:
                print("  No free hints remaining.")
            continue

        # Validation
        if not guess.isalpha():
            print("  Letters only please!")
            continue
        if guess in guesses:
            print("  You already tried that word!")
            continue

        guesses.append(guess)

        # Win check
        if guess == secret:
            print(f"\n  Correct! The secret was '{secret}'")
            print(f"  You got it in {len(guesses)} guess(es)!")
            score = calculate_score(difficulty, len(guesses), max_g)
            print(f"  Score: {score} points")
            return True, len(guesses)

        # Show hints
        print(f"\n  Hints for '{guess}':")
        print(get_hint(secret, guess))

        remaining = max_g - len(guesses)
        if remaining > 0:
            print(f"\n  {remaining} guess(es) remaining.")

    # Out of guesses
    print(f"\n  Out of guesses! The secret was: '{secret}'")
    return False, max_g

# ── Main menu ────────────────────────────────────────────────
def choose_difficulty():
    print("\n  Choose difficulty:")
    print("    1. Easy   — 3-letter words,  10 guesses")
    print("    2. Medium — 5-letter words,   8 guesses")
    print("    3. Hard   — 6-letter words,   6 guesses")
    print("    4. Expert — 8-letter words,   5 guesses")
    mapping = {"1": "easy", "2": "medium", "3": "hard", "4": "expert"}
    while True:
        choice = input("\n  Enter 1-4: ").strip()
        if choice in mapping:
            return mapping[choice]
        print("  Please enter 1, 2, 3, or 4.")

def main():
    print_banner()
    total_score = 0
    wins        = 0
    rounds      = 0

    while True:
        difficulty      = choose_difficulty()
        result, guesses = play_round(difficulty)
        rounds         += 1

        if result is True:
            wins        += 1
            total_score += calculate_score(difficulty, guesses, MAX_GUESSES[difficulty])

        print_divider()
        print(f"  Session stats — Rounds: {rounds}  |  Wins: {wins}  |  Total score: {total_score}")
        print_divider()

        again = input("\n  Play again? (yes / no): ").strip().lower()
        if again not in ("yes", "y"):
            print(f"\n  Thanks for playing!")
            print(f"  Final score: {total_score}  |  Wins: {wins}/{rounds}")
            print("=" * 50)
            break

main()