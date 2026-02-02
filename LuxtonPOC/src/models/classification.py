"""
Classification Result Data Structure
====================================

This module defines the ClassificationResult dataclass used to store
the results of the photo classification gate.

The classification gate is the first step in the verification pipeline,
determining if a submitted photo is construction-related before running
full verification.

Classes:
--------
- ClassificationResult: Stores classification decision and bilingual reasoning

Author: Victory Square Partners
"""

from dataclasses import dataclass, asdict
from typing import Dict, Any


@dataclass
class ClassificationResult:
    """
    Result of the photo classification gate.

    The classification gate uses a two-stage process:
    1. Vision model determines if photo is construction-related
    2. Reasoning model refines the output and translates to Spanish

    Attributes:
        is_construction: Whether the photo shows construction work
        confidence: Confidence level (0-100) in the classification
        category: Brief description of what the photo shows
        reasoning_en: English reasoning explaining the classification
        reasoning_es: Spanish reasoning (translated by reasoning model)
        should_proceed: Whether to continue to full verification
        raw_vision_response: Original output from the vision model
        refined_reasoning: Refined reasoning from the reasoning model

    Decision Logic:
        - should_proceed = True if:
            - is_construction = True AND
            - confidence >= 60%
        - should_proceed = False otherwise (rejected at gate)

    Example:
        >>> result = ClassificationResult(
        ...     is_construction=True,
        ...     confidence=92.5,
        ...     category="Interior painting work in progress",
        ...     reasoning_en="Photo shows workers painting walls...",
        ...     reasoning_es="La foto muestra trabajadores pintando...",
        ...     should_proceed=True,
        ...     raw_vision_response="CONSTRUCTION: YES...",
        ...     refined_reasoning="Professional assessment indicates..."
        ... )
        >>> print(f"Proceed: {result.should_proceed}")
        Proceed: True
    """
    is_construction: bool           # Is this a construction photo?
    confidence: float               # 0-100 confidence score
    category: str                   # What the photo shows
    reasoning_en: str               # English reasoning
    reasoning_es: str               # Spanish reasoning (from gpt-oss:120b)
    should_proceed: bool            # Whether to continue to verification
    raw_vision_response: str        # Original vision model output
    refined_reasoning: str          # Refined reasoning from gpt-oss:120b

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert the result to a dictionary for JSON serialization.

        Returns:
            Dictionary representation of the classification result.

        Example:
            >>> result = ClassificationResult(...)
            >>> data = result.to_dict()
            >>> import json
            >>> json_str = json.dumps(data)
        """
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ClassificationResult':
        """
        Create a ClassificationResult from a dictionary.

        Useful for deserializing from JSON cache.

        Args:
            data: Dictionary with classification result data

        Returns:
            ClassificationResult instance

        Example:
            >>> data = {'is_construction': True, 'confidence': 85.0, ...}
            >>> result = ClassificationResult.from_dict(data)
        """
        return cls(
            is_construction=data['is_construction'],
            confidence=data['confidence'],
            category=data['category'],
            reasoning_en=data['reasoning_en'],
            reasoning_es=data['reasoning_es'],
            should_proceed=data['should_proceed'],
            raw_vision_response=data['raw_vision_response'],
            refined_reasoning=data['refined_reasoning']
        )

    def get_status_text(self, lang: str = 'en') -> str:
        """
        Get a human-readable status string.

        Args:
            lang: Language code ('en' or 'es')

        Returns:
            Status string in the requested language

        Example:
            >>> result.get_status_text('es')
            'CONSTRUCCION - Proceder a verificacion'
        """
        if lang == 'es':
            if self.should_proceed:
                return "CONSTRUCCION - Proceder a verificacion"
            elif self.is_construction:
                return f"CONSTRUCCION - Confianza baja ({self.confidence:.0f}%)"
            else:
                return "NO ES CONSTRUCCION - Rechazado"
        else:
            if self.should_proceed:
                return "CONSTRUCTION - Proceed to verification"
            elif self.is_construction:
                return f"CONSTRUCTION - Low confidence ({self.confidence:.0f}%)"
            else:
                return "NOT CONSTRUCTION - Rejected"

    def __str__(self) -> str:
        """String representation of the result."""
        status = "PASS" if self.should_proceed else "FAIL"
        return (
            f"ClassificationResult({status}, "
            f"construction={self.is_construction}, "
            f"confidence={self.confidence:.1f}%, "
            f"category='{self.category}')"
        )


# ==============================================================================
# FACTORY FUNCTION FOR ERROR CASES
# ==============================================================================

def create_error_result(error_message: str) -> ClassificationResult:
    """
    Create a ClassificationResult for error cases.

    When classification fails due to an error, this creates a properly
    structured result that will be rejected at the gate.

    Args:
        error_message: Description of what went wrong

    Returns:
        ClassificationResult with is_construction=False and should_proceed=False

    Example:
        >>> result = create_error_result("Model timeout")
        >>> print(result.should_proceed)
        False
    """
    return ClassificationResult(
        is_construction=False,
        confidence=0.0,
        category="Error",
        reasoning_en=f"Classification failed: {error_message}",
        reasoning_es=f"La clasificacion fallo: {error_message}",
        should_proceed=False,
        raw_vision_response="",
        refined_reasoning=""
    )


# ==============================================================================
# MODULE TEST
# ==============================================================================

if __name__ == "__main__":
    print("LuxtonPOC ClassificationResult Test")
    print("=" * 40)

    # Create a sample result
    sample = ClassificationResult(
        is_construction=True,
        confidence=92.5,
        category="Interior painting work in progress",
        reasoning_en="The photo shows workers applying paint to interior walls.",
        reasoning_es="La foto muestra trabajadores aplicando pintura a las paredes.",
        should_proceed=True,
        raw_vision_response="CONSTRUCTION: YES\nCATEGORY: Painting\nCONFIDENCE: 92%",
        refined_reasoning="Professional assessment indicates active painting work."
    )

    print(f"\nSample result: {sample}")
    print(f"Status (EN): {sample.get_status_text('en')}")
    print(f"Status (ES): {sample.get_status_text('es')}")

    # Test serialization
    data = sample.to_dict()
    restored = ClassificationResult.from_dict(data)
    print(f"\nSerialization test: {'PASS' if restored == sample else 'FAIL'}")

    # Test error result
    error = create_error_result("Test error")
    print(f"\nError result: {error}")
