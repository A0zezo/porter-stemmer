"""The Porter stemmer, following the 1980 paper's steps.

Porter's algorithm works on the pattern of vowels and consonants in a word, not on its letters: m is the
number of vowel-consonant sequences, and almost every rule is conditioned on m being greater than zero or
one. The steps are ordered, each one strips a suffix only if the stem that remains satisfies the condition,
and the result is a stem that is not necessarily a word: "ponies" becomes "poni", "relational" becomes
"relat". That is the point, and it is also why a stemmer is not a lemmatiser.
"""
from __future__ import annotations

VOWELS = "aeiou"


def _is_consonant(word: str, index: int) -> bool:
    character = word[index]
    if character in VOWELS:
        return False
    if character == "y":
        return index == 0 or not _is_consonant(word, index - 1)
    return True


def _measure(word: str) -> int:
    """The number of vowel-consonant sequences, Porter's m."""
    count = 0
    index = 0
    length = len(word)
    while index < length and _is_consonant(word, index):
        index += 1
    while index < length:
        while index < length and not _is_consonant(word, index):
            index += 1
        if index >= length:
            break
        count += 1
        while index < length and _is_consonant(word, index):
            index += 1
    return count


def _has_vowel(word: str) -> bool:
    return any(not _is_consonant(word, index) for index in range(len(word)))


def _double_consonant(word: str) -> bool:
    return len(word) >= 2 and word[-1] == word[-2] and _is_consonant(word, len(word) - 1)


def _cvc(word: str) -> bool:
    if len(word) < 3:
        return False
    return (_is_consonant(word, len(word) - 3)
            and not _is_consonant(word, len(word) - 2)
            and _is_consonant(word, len(word) - 1)
            and word[-1] not in "wxy")


STEP2 = [
    ("ational", "ate"), ("tional", "tion"), ("enci", "ence"), ("anci", "ance"),
    ("izer", "ize"), ("bli", "ble"), ("alli", "al"), ("entli", "ent"), ("eli", "e"),
    ("ousli", "ous"), ("ization", "ize"), ("ation", "ate"), ("ator", "ate"), ("alism", "al"),
    ("iveness", "ive"), ("fulness", "ful"), ("ousness", "ous"), ("aliti", "al"),
    ("iviti", "ive"), ("biliti", "ble"), ("logi", "log"),
]
STEP3 = [
    ("icate", "ic"), ("ative", ""), ("alize", "al"), ("iciti", "ic"), ("ical", "ic"),
    ("ful", ""), ("ness", ""),
]
STEP4 = ["al", "ance", "ence", "er", "ic", "able", "ible", "ant", "ement", "ment", "ent",
         "ion", "ou", "ism", "ate", "iti", "ous", "ive", "ize"]


class PorterStemmer:
    def _replace(self, word: str, suffix: str, replacement: str, minimum: int):
        if word.endswith(suffix):
            stem = word[: len(word) - len(suffix)]
            if _measure(stem) > minimum:
                return stem + replacement
        return None

    def stem(self, word: str) -> str:
        if not word:
            return word
        if len(word) <= 2:
            return word
        word = word.lower()
        if not word.isalpha():
            return word

        # step 1a
        if word.endswith("sses"):
            word = word[:-2]
        elif word.endswith("ies"):
            word = word[:-2]
        elif word.endswith("ss"):
            pass
        elif word.endswith("s"):
            word = word[:-1]

        # step 1b
        flag = False
        if word.endswith("eed"):
            if _measure(word[:-3]) > 0:
                word = word[:-1]
        elif word.endswith("ed") and _has_vowel(word[:-2]):
            word = word[:-2]
            flag = True
        elif word.endswith("ing") and _has_vowel(word[:-3]):
            word = word[:-3]
            flag = True
        if flag:
            if word.endswith("at"):
                word = word[:-2] + "ate"
            elif word.endswith("bl"):
                word = word[:-2] + "ble"
            elif word.endswith("iz"):
                word = word[:-2] + "ize"
            elif _double_consonant(word) and word[-1] not in "lsz":
                word = word[:-1]
            elif _measure(word) == 1 and _cvc(word):
                word = word + "e"

        # step 1c
        if word.endswith("y") and _has_vowel(word[:-1]):
            word = word[:-1] + "i"

        # step 2
        for suffix, replacement in STEP2:
            replaced = self._replace(word, suffix, replacement, 0)
            if replaced is not None:
                word = replaced
                break

        # step 3
        for suffix, replacement in STEP3:
            replaced = self._replace(word, suffix, replacement, 0)
            if replaced is not None:
                word = replaced
                break

        # step 4
        for suffix in STEP4:
            if word.endswith(suffix):
                stem = word[: len(word) - len(suffix)]
                if _measure(stem) > 1:
                    if suffix == "ion" and (not stem or stem[-1] not in "st"):
                        continue
                    word = stem
                break

        # step 5a
        if word.endswith("e"):
            stem = word[:-1]
            measure = _measure(stem)
            if measure > 1 or (measure == 1 and not _cvc(stem)):
                word = stem

        # step 5b
        if _measure(word) > 1 and _double_consonant(word) and word.endswith("l"):
            word = word[:-1]
        return word


def stem(word: str) -> str:
    return PorterStemmer().stem(word)
