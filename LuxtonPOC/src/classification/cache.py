"""
Classification Caching System
=============================

This module provides caching functionality for classification results
to avoid re-running expensive AI classification on every notebook run.

The cache is stored as a JSON file and includes:
- Timestamp of when the cache was created
- Results for each processed photo

Functions:
----------
- load_classification_cache: Load results from cache file
- save_classification_cache: Save results to cache file
- get_classification_results: Get results (from cache or fresh classification)

Cache Invalidation:
-------------------
The cache is considered stale when:
- New photos are added to the photos directory
- Photos are removed from the directory
- force_refresh=True is passed to get_classification_results

Author: Victory Square Partners
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional

from ..config import CONFIG, get_cache_file_path
from ..models.classification import ClassificationResult
from .gate import batch_classify_photos


def ensure_cache_dir():
    """
    Create cache directory if it doesn't exist.

    Creates the directory specified in CONFIG['cache_dir'].
    """
    CONFIG['cache_dir'].mkdir(parents=True, exist_ok=True)
    print(f"Cache directory: {CONFIG['cache_dir'].absolute()}")


def save_classification_cache(results: Dict[str, ClassificationResult]):
    """
    Save classification results to cache file.

    Serializes ClassificationResult objects to JSON and saves them
    with a timestamp for cache freshness tracking.

    Args:
        results: Dictionary mapping filename to ClassificationResult

    Example:
        >>> results = {'photo1.jpg': result1, 'photo2.jpg': result2}
        >>> save_classification_cache(results)
        Saved 2 classification results to cache
    """
    ensure_cache_dir()

    # Convert to serializable format
    cache_data = {
        'timestamp': datetime.now().isoformat(),
        'results': {}
    }

    for filename, result in results.items():
        cache_data['results'][filename] = {
            'is_construction': result.is_construction,
            'confidence': result.confidence,
            'category': result.category,
            'reasoning_en': result.reasoning_en,
            'reasoning_es': result.reasoning_es,
            'should_proceed': result.should_proceed,
            'raw_vision_response': result.raw_vision_response,
            'refined_reasoning': result.refined_reasoning
        }

    cache_file = get_cache_file_path()
    with open(cache_file, 'w') as f:
        json.dump(cache_data, f, indent=2)

    print(f"Saved {len(results)} classification results to cache")
    print(f"Cache file: {cache_file}")


def load_classification_cache() -> Optional[Dict[str, ClassificationResult]]:
    """
    Load classification results from cache file.

    Deserializes the JSON cache file back into ClassificationResult objects.

    Returns:
        Dictionary mapping filename to ClassificationResult if cache exists,
        None if no cache file found or on error.

    Example:
        >>> results = load_classification_cache()
        >>> if results:
        ...     print(f"Loaded {len(results)} cached results")
    """
    cache_file = get_cache_file_path()

    if not cache_file.exists():
        print("No cache file found - will run fresh classification")
        return None

    try:
        with open(cache_file, 'r') as f:
            cache_data = json.load(f)

        # Convert back to ClassificationResult objects
        results = {}
        for filename, data in cache_data['results'].items():
            results[filename] = ClassificationResult(
                is_construction=data['is_construction'],
                confidence=data['confidence'],
                category=data['category'],
                reasoning_en=data['reasoning_en'],
                reasoning_es=data['reasoning_es'],
                should_proceed=data['should_proceed'],
                raw_vision_response=data['raw_vision_response'],
                refined_reasoning=data['refined_reasoning']
            )

        print(f"Loaded {len(results)} classification results from cache")
        print(f"Cache timestamp: {cache_data['timestamp']}")
        return results

    except Exception as e:
        print(f"Error loading cache: {e}")
        return None


def get_classification_results(
    photos_dir: Path = None,
    force_refresh: bool = False
) -> Dict[str, ClassificationResult]:
    """
    Get classification results - from cache if available, otherwise run fresh.

    This is the main entry point for getting classification results. It:
    1. Checks for a valid cache
    2. Compares cached photos against current directory contents
    3. Only classifies NEW photos (not already in cache)
    4. Removes deleted photos from results
    5. Saves updated results to cache

    Args:
        photos_dir: Directory containing photos (defaults to CONFIG setting)
        force_refresh: If True, ignore cache and run fresh classification

    Returns:
        Dictionary of filename -> ClassificationResult

    Example:
        >>> from pathlib import Path
        >>> results = get_classification_results(Path("data/photos"))
        >>> construction_photos = [k for k, v in results.items() if v.should_proceed]
        >>> print(f"{len(construction_photos)} construction photos found")
    """
    if photos_dir is None:
        photos_dir = CONFIG['photos_dir']

    # Get current photo list
    current_photos = set(p.name for p in photos_dir.glob('*.[jJpP][pPnN][gG]*'))

    # Force refresh - classify all photos
    if force_refresh:
        print("Force refresh requested - classifying all photos...")
        results = batch_classify_photos(photos_dir)
        save_classification_cache(results)
        return results

    # Try to load from cache
    cached_results = load_classification_cache()

    if not cached_results:
        # No cache - classify all photos
        print("\nNo cache found - classifying all photos...")
        results = batch_classify_photos(photos_dir)
        save_classification_cache(results)
        return results

    # Compare cache with current photos
    cached_photos = set(cached_results.keys())
    missing_photos = current_photos - cached_photos  # New photos to classify
    extra_photos = cached_photos - current_photos    # Deleted photos to remove

    # If cache is perfectly up-to-date, use it directly
    if not missing_photos and not extra_photos:
        print("Cache is up-to-date - using cached results")
        return cached_results

    # Start with cached results
    results = dict(cached_results)

    # Remove deleted photos from results
    if extra_photos:
        print(f"Removing {len(extra_photos)} deleted photos from cache")
        for photo in extra_photos:
            del results[photo]

    # Only classify NEW photos (incremental update)
    if missing_photos:
        print(f"\nClassifying {len(missing_photos)} NEW photos (keeping {len(cached_photos & current_photos)} cached)...")
        print(f"New photos: {missing_photos}")
        print("=" * 70)

        from .gate import classify_photo  # Import here to avoid circular import

        for i, photo_name in enumerate(sorted(missing_photos), 1):
            photo_path = photos_dir / photo_name
            print(f"\n[{i}/{len(missing_photos)}] Processing: {photo_name}")
            result = classify_photo(str(photo_path))
            results[photo_name] = result

            # Quick status
            status = "CONSTRUCTION" if result.is_construction else "NOT CONSTRUCTION"
            print(f"  Result: {status} ({result.confidence:.0f}% confidence)")

    # Save updated cache
    save_classification_cache(results)

    return results


def clear_cache():
    """
    Delete the classification cache file.

    Useful for forcing a complete re-classification on the next run.

    Example:
        >>> clear_cache()
        Cache cleared
    """
    cache_file = get_cache_file_path()
    if cache_file.exists():
        cache_file.unlink()
        print("Cache cleared")
    else:
        print("No cache file to clear")


def get_cache_info() -> Optional[Dict]:
    """
    Get information about the current cache without loading all results.

    Returns:
        Dictionary with cache metadata, or None if no cache exists

    Example:
        >>> info = get_cache_info()
        >>> if info:
        ...     print(f"Cache from: {info['timestamp']}")
        ...     print(f"Contains: {info['count']} results")
    """
    cache_file = get_cache_file_path()

    if not cache_file.exists():
        return None

    try:
        with open(cache_file, 'r') as f:
            cache_data = json.load(f)

        return {
            'timestamp': cache_data['timestamp'],
            'count': len(cache_data['results']),
            'file': str(cache_file),
            'size_bytes': cache_file.stat().st_size
        }
    except Exception as e:
        return {'error': str(e)}


# ==============================================================================
# MODULE TEST
# ==============================================================================

if __name__ == "__main__":
    print("LuxtonPOC Classification Cache Test")
    print("=" * 40)

    # Check cache info
    info = get_cache_info()
    if info:
        print(f"\nCache file exists:")
        print(f"  Timestamp: {info.get('timestamp', 'N/A')}")
        print(f"  Results: {info.get('count', 0)}")
        print(f"  Size: {info.get('size_bytes', 0)} bytes")
    else:
        print("\nNo cache file found")

    print("\nTo test caching:")
    print("  from src.classification.cache import get_classification_results")
    print("  from pathlib import Path")
    print("  results = get_classification_results(Path('data/photos'))")
