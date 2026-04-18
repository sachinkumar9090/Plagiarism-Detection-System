"""
Visual image similarity detection using perceptual hashing and histogram comparison.
Detects visually similar/duplicate images even if cropped, resized, or color-adjusted.
"""

from PIL import Image
import hashlib
import math
import struct


def average_hash(img: Image.Image, hash_size: int = 8) -> int:
    """Average hash (aHash) - fast, good for exact/near duplicates."""
    img = img.convert('L').resize((hash_size, hash_size), Image.LANCZOS)
    pixels = list(img.getdata())
    avg = sum(pixels) / len(pixels)
    bits = [1 if p > avg else 0 for p in pixels]
    return int(''.join(str(b) for b in bits), 2)


def difference_hash(img: Image.Image, hash_size: int = 8) -> int:
    """Difference hash (dHash) - detects gradients, robust to brightness changes."""
    img = img.convert('L').resize((hash_size + 1, hash_size), Image.LANCZOS)
    pixels = list(img.getdata())
    bits = []
    for row in range(hash_size):
        for col in range(hash_size):
            bits.append(1 if pixels[row * (hash_size + 1) + col] > pixels[row * (hash_size + 1) + col + 1] else 0)
    return int(''.join(str(b) for b in bits), 2)


def hamming_distance(hash1: int, hash2: int, bit_length: int = 64) -> int:
    """Count differing bits between two hashes."""
    x = hash1 ^ hash2
    count = 0
    while x:
        count += x & 1
        x >>= 1
    return count


def hash_similarity(hash1: int, hash2: int, bit_length: int = 64) -> float:
    """Convert hamming distance to similarity percentage."""
    dist = hamming_distance(hash1, hash2, bit_length)
    return round((1 - dist / bit_length) * 100, 2)


def histogram_similarity(img1: Image.Image, img2: Image.Image) -> float:
    """Compare color histograms — good for color-shifted copies."""
    img1 = img1.convert('RGB').resize((64, 64))
    img2 = img2.convert('RGB').resize((64, 64))

    hist1 = img1.histogram()
    hist2 = img2.histogram()

    # Cosine similarity of histograms
    dot = sum(a * b for a, b in zip(hist1, hist2))
    mag1 = math.sqrt(sum(a ** 2 for a in hist1))
    mag2 = math.sqrt(sum(b ** 2 for b in hist2))

    if mag1 == 0 or mag2 == 0:
        return 0.0
    return round(dot / (mag1 * mag2) * 100, 2)


def pixel_similarity(img1: Image.Image, img2: Image.Image) -> float:
    """Pixel-level mean absolute difference similarity."""
    img1 = img1.convert('RGB').resize((64, 64))
    img2 = img2.convert('RGB').resize((64, 64))

    pixels1 = list(img1.getdata())
    pixels2 = list(img2.getdata())

    total_diff = 0
    for p1, p2 in zip(pixels1, pixels2):
        for c1, c2 in zip(p1, p2):
            total_diff += abs(c1 - c2)

    max_diff = 255 * 3 * len(pixels1)
    return round((1 - total_diff / max_diff) * 100, 2)


def compare_images(path1: str, path2: str) -> dict:
    """
    Full visual plagiarism check between two images.
    Returns similarity scores and verdict.
    """
    img1 = Image.open(path1)
    img2 = Image.open(path2)

    ah1 = average_hash(img1)
    ah2 = average_hash(img2)
    dh1 = difference_hash(img1)
    dh2 = difference_hash(img2)

    ahash_sim = hash_similarity(ah1, ah2)
    dhash_sim = hash_similarity(dh1, dh2)
    hist_sim = histogram_similarity(img1, img2)
    pixel_sim = pixel_similarity(img1, img2)

    # Weighted overall
    overall = round(
        ahash_sim * 0.30 +
        dhash_sim * 0.30 +
        hist_sim  * 0.20 +
        pixel_sim * 0.20,
        2
    )

    if overall >= 90:
        verdict = 'IDENTICAL / DUPLICATE'
        color = 'red'
        recommendation = 'Images are visually identical or near-duplicates.'
    elif overall >= 70:
        verdict = 'HIGH VISUAL SIMILARITY'
        color = 'red'
        recommendation = 'Strong visual match — likely the same image edited or cropped.'
    elif overall >= 50:
        verdict = 'MODERATE SIMILARITY'
        color = 'orange'
        recommendation = 'Images share significant visual features. Manual review recommended.'
    elif overall >= 30:
        verdict = 'LOW SIMILARITY'
        color = 'yellow'
        recommendation = 'Some visual overlap, likely different images with similar content.'
    else:
        verdict = 'DIFFERENT IMAGES'
        color = 'green'
        recommendation = 'Images appear visually distinct.'

    return {
        'ahash_similarity': ahash_sim,
        'dhash_similarity': dhash_sim,
        'histogram_similarity': hist_sim,
        'pixel_similarity': pixel_sim,
        'overall_similarity': overall,
        'verdict': verdict,
        'verdict_color': color,
        'recommendation': recommendation,
        'image1_size': f"{img1.size[0]}x{img1.size[1]}",
        'image2_size': f"{img2.size[0]}x{img2.size[1]}",
        'image1_mode': img1.mode,
        'image2_mode': img2.mode,
        'detection_mode': 'image_visual',
    }
