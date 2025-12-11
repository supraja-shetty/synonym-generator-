from flask import Flask, render_template, request, jsonify
import nltk
from nltk.corpus import wordnet
from difflib import get_close_matches

nltk.download('wordnet')
nltk.download('omw-1.4')

app = Flask(__name__)

# --- 1. Normalization Dictionary for Common Slang ---
normalize_map = {
    "haii": "hi",
    "hii": "hi",
    "heyy": "hey",
    "helloo": "hello",
    "byee": "bye",
}

def normalize_word(word):
    return normalize_map.get(word.lower(), word)

# --- 2. Fuzzy Matching ---
def fuzzy_correct(word):
    all_words = wordnet.words()
    matches = get_close_matches(word, all_words, n=1, cutoff=0.7)
    if matches:
        return matches[0]
    return word

def get_synonyms(word):
    synonyms = set()

    # Step 1: Normalize slang/variants
    word = normalize_word(word)

    # Step 2: Fuzzy correction if not in WordNet
    if not wordnet.synsets(word):
        word = fuzzy_correct(word)

    # Step 3: Collect synonyms
    for syn in wordnet.synsets(word):
        for lemma in syn.lemmas():
            synonyms.add(lemma.name().replace("_", " "))

    return sorted(synonyms)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/synonyms", methods=["POST"])
def synonyms():
    data = request.json
    word = data.get("word", "").strip()

    if word:
        syns = get_synonyms(word)
        return jsonify({"synonyms": syns})

    return jsonify({"synonyms": []})


if __name__ == "__main__":
    app.run(debug=True)





