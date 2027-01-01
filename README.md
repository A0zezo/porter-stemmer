# porter-stemmer

The Porter stemmer, following the 1980 paper's steps. The algorithm works on the pattern of vowels and
consonants rather than on letters: m is the number of vowel-consonant sequences, and almost every rule is
conditioned on m being greater than zero or one. The steps are ordered, each strips a suffix only if the
remaining stem satisfies the condition, and the output is a stem, not a word: "ponies" becomes "poni" and
"relational" becomes "relat".

## Layout

```
porter/stemmer.py     PorterStemmer.stem, the measure and pattern helpers, the step tables
tests/test_stemmer.py 74 of the paper's example pairs, short words, idempotence, case folding
demo.py               a vocabulary of related words and what the stems save
```

## Run it

```
python3 -m pytest -q
python3 demo.py
```

## Real output

```
  word           stem        
  connection     connect     
  connections    connect     
  connected      connect     
  connecting     connect     
  connective     connect     
  analysis       analysi     
  analyses       analys      
  analysing      analys      
  analysed       analys      
  analytical     analyt      
  optimization   optim       
  optimizing     optim       
  optimized      optim       
  optimal        optim       
  optimizer      optim       
  generation     gener       
  generating     gener       
  generated      gener       
  generative     gener       
  running        run         
  runner         runner      
  runs           run         
  easily         easili      
  happiness      happi       
  relational     relat       

  25 words collapse to 11 stems, so 14 index entries would be saved
    analys       <- analyses, analysing, analysed
    connect      <- connection, connections, connected, connecting, connective
    gener        <- generation, generating, generated, generative
    optim        <- optimization, optimizing, optimized, optimal, optimizer
    run          <- running, runs

  stemmed 10000 tokens in 0.031 s (317542 per second)
  distinct stems 5011 against 5025 distinct tokens
```

Tests:

```
........................................................................ [ 97%]
..                                                                       [100%]
74 passed in 0.04s
```

## What the numbers say

- All 74 example pairs from the paper's tables come out right, including the awkward ones: `agreed` to
  `agre`, `conflated` to `conflat`, `sensibiliti` to `sensibl`, and `controll` to `control`.
- The demo vocabulary of 25 related words collapses to 11 stems, so 14 index entries would be saved.
  `connection`, `connections`, `connected`, `connecting` and `connective` all land on `connect`.
- Stemming 10000 tokens takes 0.031 s, about 317000 per second, and 5025 distinct tokens become 5011
  distinct stems. The saving is small on a list of made-up tokens, which is honest: the benefit comes from
  real vocabulary with real morphology.
- One limit is visible in the output: `analysis` stems to `analysi` while `analyses` and `analysing` stem to
  `analys`. Porter's step 1a strips the `s`, step 5a strips the `e`, and the two paths never meet. That is
  the algorithm, not a bug, and it is why some pipelines add a small exception list.

## Limits

- Porter is English-only and rule-based. It has no dictionary, so an unusual word can be mangled and a
  common one can be missed.
- The output is a stem, not a lemma: `running` becomes `run` but `ran` stays `ran`, and `better` stays
  `better`. A lemmatiser needs part-of-speech information and a lexicon.
- Idempotence is not guaranteed. The test only asserts that it holds for more than 90 percent of the
  example words, because running the stemmer twice can strip a second suffix.
- Non-alphabetic input is returned unchanged rather than raising, which is a choice: a tokeniser upstream is
  the right place to filter those.
