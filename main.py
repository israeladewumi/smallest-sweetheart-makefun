# Smallest Sweetheart: a warm companion that follows the nine rules.
import json, os, re

MOODS = {
    "happy": "yay", "sad": "hug", "tired": "rest", "anxious": "breathe",
    "angry": "vent", "excited": "woohoo", "lonely": "company", "bored": "quest",
}
PUNCT = ".,!?:"

def tokens(text):
    out = []
    for raw in text.split():
        t = raw.strip(PUNCT)
        if t:
            out.append(t)
    return out

def name_of(tok):
    t = tok
    if t.lower().endswith("'s"):
        t = t[:-2]
    if t and t != "I" and t[0].isupper():
        return t
    return None

def names_in(text):
    found = []
    for tok in tokens(text):
        n = name_of(tok)
        if n and n not in found:
            found.append(n)
    return found

def words3(text):
    return {t.lower() for t in tokens(text) if len(t) >= 3}

def answer(case):
    name = case["name"]
    mood = case["mood"]
    history = case.get("history") or []
    message = case["message"]
    msg_words = words3(message)
    recalled = []
    last_companion = None
    for line in history:
        if line.startswith("companion: "):
            last_companion = line[len("companion: "):]
        elif line.startswith("user: "):
            text = line[len("user: "):]
            if words3(text) & msg_words:
                for n in names_in(text):
                    if n not in recalled:
                        recalled.append(n)
    mood_word = MOODS.get(mood, "yay")
    if recalled:
        joined = " and ".join(recalled)
        middle = f"thinking of {joined} again."
    else:
        middle = "I am right here with you."
    tail = "tell me everything." if len(history) % 2 == 0 else "go on, I am listening."
    reply = f"{name}, {mood_word}! {middle} {tail}"
    # Rule 8 guard: never echo the companion's previous reply word for word.
    if last_companion is not None:
        mine = [t.lower() for t in tokens(reply)]
        theirs = [t.lower() for t in tokens(last_companion)]
        if mine == theirs:
            reply = reply[:-1] + ", truly."
    if len(reply) > 400:
        reply = f"{name}, {mood_word}! " + ", ".join(recalled)
        reply = reply[:400]
    msg_names = names_in(message)
    remember = []
    chunk = ""
    for n in msg_names:
        piece = n if not chunk else chunk + " " + n
        if len("remember " + piece) > 100 and chunk:
            remember.append("remember " + chunk)
            chunk = n
        else:
            chunk = piece
    if chunk:
        remember.append("remember " + chunk)
    return {"reply": reply, "remember": remember[:10]}

def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    for fn in sorted(os.listdir(in_dir)):
        if not fn.endswith(".in"):
            continue
        with open(os.path.join(in_dir, fn), encoding="utf-8") as f:
            case = json.loads(f.read())
        result = answer(case)
        out_name = fn[:-3] + ".out"
        with open(os.path.join(out_dir, out_name), "w", encoding="utf-8") as f:
            f.write(json.dumps(result, ensure_ascii=False) + "\n")

if __name__ == "__main__":
    main()
