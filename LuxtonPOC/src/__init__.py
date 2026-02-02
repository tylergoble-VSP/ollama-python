"""
LuxtonPOC - CrossMod Task Verification System
=============================================

A proof-of-concept AI-powered construction task verification system
for Luxton Capital & Clayton Homes.

This package provides:
- Photo classification gate (construction vs non-construction)
- Two-stage verification pipeline (vision + reasoning models)
- Bilingual support (English/Spanish)
- Same-day payment workflow integration

Modules:
--------
- config: Configuration settings for models and directories
- models: Data structures (tasks, results, payments)
- classification: Photo classification gate and caching
- verification: Task verification pipeline
- payment: Payment processing workflow
- display: Display and formatting helpers

Example Usage:
--------------
>>> from src.config import CONFIG
>>> from src.models.tasks import get_task_by_id
>>> from src.verification.pipeline import verify_task_submission
>>>
>>> task = get_task_by_id("CM-001")
>>> result = verify_task_submission(
...     image_path="data/photos/IMG_1470.JPG",
...     task=task,
...     worker_notes="Completed first coat"
... )
>>> print(f"Decision: {result.decision}")

Author: Victory Square Partners
Client: Luxton Capital & Clayton Homes
Date: February 2026
"""

__version__ = "0.1.0"
__author__ = "Victory Square Partners"
__client__ = "Luxton Capital & Clayton Homes"

# Convenience imports for top-level access
from .config import CONFIG
