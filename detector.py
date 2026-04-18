import re
import math
from collections import Counter
from difflib import SequenceMatcher


# ─── Text Preprocessing ───────────────────────────────────────────────────────

def preprocess(text: str, is_code: bool = False) -> str:
    if is_code:
        # Remove comments and normalize whitespace for code
        text = re.sub(r'//.*?$|/\*.*?\*/|#.*?$', '', text, flags=re.MULTILINE | re.DOTALL)
    text = text.lower()
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def tokenize(text: str) -> list[str]:
    return re.findall(r'\b\w+\b', text.lower())


def get_ngrams(tokens: list[str], n: int) -> list[tuple]:
    return [tuple(tokens[i:i+n]) for i in range(len(tokens) - n + 1)]


def is_code_file(text: str) -> bool:
    """Heuristic: detect if text looks like source code."""
    code_indicators = ['{', '}', 'def ', 'function ', 'class ', 'import ', '#include', 'public static']
    hits = sum(1 for ind in code_indicators if ind in text)
    return hits >= 2


# ─── Similarity Algorithms ────────────────────────────────────────────────────

def cosine_similarity(text1: str, text2: str) -> float:
    """TF-based cosine similarity."""
    tokens1 = Counter(tokenize(text1))
    tokens2 = Counter(tokenize(text2))
    all_tokens = set(tokens1) | set(tokens2)
    if not all_tokens:
        return 0.0
    dot = sum(tokens1[t] * tokens2[t] for t in all_tokens)
    mag1 = math.sqrt(sum(v**2 for v in tokens1.values()))
    mag2 = math.sqrt(sum(v**2 for v in tokens2.values()))
    if mag1 == 0 or mag2 == 0:
        return 0.0
    return round(dot / (mag1 * mag2) * 100, 2)


def jaccard_similarity(text1: str, text2: str, n: int = 3) -> float:
    """N-gram Jaccard similarity."""
    t1 = set(get_ngrams(tokenize(text1), n))
    t2 = set(get_ngrams(tokenize(text2), n))
    if not t1 or not t2:
        return 0.0
    intersection = len(t1 & t2)
    union = len(t1 | t2)
    return round(intersection / union * 100, 2) if union else 0.0


def sequence_similarity(text1: str, text2: str) -> float:
    """SequenceMatcher ratio (good for near-duplicate detection)."""
    return round(SequenceMatcher(None, text1[:5000], text2[:5000]).ratio() * 100, 2)


def fingerprint_similarity(text1: str, text2: str, k: int = 5, w: int = 4) -> float:
    """Winnowing fingerprint algorithm for robust plagiarism detection."""
    def get_hashes(text, k):
        text = re.sub(r'\s+', '', text.lower())
        return [hash(text[i:i+k]) % (10**9) for i in range(len(text) - k + 1)]

    def winnow(hashes, w):
        fingerprints = set()
        for i in range(len(hashes) - w + 1):
            window = hashes[i:i+w]
            fingerprints.add(min(window))
        return fingerprints

    h1 = get_hashes(text1, k)
    h2 = get_hashes(text2, k)
    if not h1 or not h2:
        return 0.0
    fp1 = winnow(h1, w)
    fp2 = winnow(h2, w)
    intersection = len(fp1 & fp2)
    union = len(fp1 | fp2)
    return round(intersection / union * 100, 2) if union else 0.0


def find_matching_passages(text1: str, text2: str, min_length: int = 40) -> list[dict]:
    """Find common phrases/passages between two texts."""
    matcher = SequenceMatcher(None, text1[:8000], text2[:8000])
    matches = []
    for block in matcher.get_matching_blocks():
        if block.size >= min_length:
            snippet = text1[block.a: block.a + block.size].strip()
            if len(snippet) >= min_length:
                matches.append({
                    'text': snippet[:200],
                    'length': block.size,
                    'pos_doc1': block.a,
                    'pos_doc2': block.b
                })
    return matches[:10]  # Top 10 matches


# ─── Main Detector ────────────────────────────────────────────────────────────

def compute_similarity(text1: str, text2: str) -> dict:
    code_mode = is_code_file(text1) or is_code_file(text2)
    p1 = preprocess(text1, is_code=code_mode)
    p2 = preprocess(text2, is_code=code_mode)

    cosine = cosine_similarity(p1, p2)
    jaccard = jaccard_similarity(p1, p2)
    sequence = sequence_similarity(p1, p2)
    fingerprint = fingerprint_similarity(p1, p2)

    # Weighted average
    overall = round(
        cosine * 0.25 +
        jaccard * 0.30 +
        sequence * 0.20 +
        fingerprint * 0.25,
        2
    )

    return {
        'cosine_similarity': cosine,
        'jaccard_similarity': jaccard,
        'sequence_similarity': sequence,
        'fingerprint_similarity': fingerprint,
        'overall_similarity': overall,
        'is_code': code_mode
    }


def detect_plagiarism(text1: str, text2: str) -> dict:
    scores = compute_similarity(text1, text2)
    overall = scores['overall_similarity']

    # Verdict
    if overall >= 70:
        verdict = 'HIGH PLAGIARISM'
        color = 'red'
        recommendation = 'Significant plagiarism detected. Immediate review required.'
    elif overall >= 40:
        verdict = 'MODERATE SIMILARITY'
        color = 'orange'
        recommendation = 'Notable similarities found. Manual review recommended.'
    elif overall >= 20:
        verdict = 'LOW SIMILARITY'
        color = 'yellow'
        recommendation = 'Some common phrases. Likely coincidental or common knowledge.'
    else:
        verdict = 'ORIGINAL'
        color = 'green'
        recommendation = 'Texts appear to be original and distinct.'

    matching_passages = find_matching_passages(text1, text2)

    return {
        **scores,
        'verdict': verdict,
        'verdict_color': color,
        'recommendation': recommendation,
        'matching_passages': matching_passages,
        'word_count_doc1': len(tokenize(text1)),
        'word_count_doc2': len(tokenize(text2)),
    }
