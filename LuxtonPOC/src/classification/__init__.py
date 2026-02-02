"""
Photo Classification Module
===========================

This package provides the classification gate functionality for filtering
construction photos from non-construction photos.

The classification gate is the first step in the verification pipeline.
It prevents non-construction photos from proceeding to full verification,
saving resources and preventing fraud.

Modules:
--------
- gate: Main classification functions (classify_photo, refine_and_translate)
- cache: Classification result caching system

Two-Stage Classification Process:
---------------------------------
1. Vision Model (qwen3-vl:32b): Analyzes the photo and determines if it
   shows construction work
2. Reasoning Model (gpt-oss:120b): Refines the classification reasoning
   and translates to Spanish

Usage:
------
>>> from src.classification import classify_photo, get_classification_results
>>>
>>> # Classify a single photo
>>> result = classify_photo("path/to/photo.jpg")
>>> print(f"Is Construction: {result.is_construction}")
>>>
>>> # Batch classify with caching
>>> from pathlib import Path
>>> results = get_classification_results(Path("data/photos"))

Author: Victory Square Partners
"""

from .gate import classify_photo, refine_and_translate, batch_classify_photos
from .cache import (
    load_classification_cache,
    save_classification_cache,
    get_classification_results
)

__all__ = [
    'classify_photo',
    'refine_and_translate',
    'batch_classify_photos',
    'load_classification_cache',
    'save_classification_cache',
    'get_classification_results',
]
