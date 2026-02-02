"""
Display and Formatting Module
=============================

This package provides display and formatting functions for showing
results in Jupyter notebooks with HTML formatting.

All display functions produce HTML output suitable for Jupyter notebooks
with:
- Black bold text for readability
- Color-coded borders based on status
- Bilingual (English/Spanish) content

Modules:
--------
- formatters: HTML display functions for all result types

Usage:
------
>>> from src.display import show_image, display_classification, display_verification
>>>
>>> # Show an image
>>> show_image("data/photos/test.jpg", title="Test Photo")
>>>
>>> # Display classification result
>>> display_classification("data/photos/test.jpg", classification_result)
>>>
>>> # Display verification result
>>> display_verification(verification_result)

Author: Victory Square Partners
"""

from .formatters import (
    show_image,
    display_classification,
    display_verification_result,
    display_payment,
    show_photo_gallery
)

__all__ = [
    'show_image',
    'display_classification',
    'display_verification_result',
    'display_payment',
    'show_photo_gallery',
]
