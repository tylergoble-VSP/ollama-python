"""
Verification Result Data Structure
==================================

This module defines the VerificationResult dataclass used to store
the complete results of task verification.

The verification result captures all data from the verification pipeline:
- Classification gate results
- Photo description from vision model
- Verification reasoning (bilingual)
- Approval score and decision
- Payment authorization status

Classes:
--------
- VerificationResult: Complete verification outcome for a task submission

Author: Victory Square Partners
"""

from dataclasses import dataclass, asdict
from typing import Dict, Any


@dataclass
class VerificationResult:
    """
    Complete verification result for a task submission.

    This dataclass captures all information from the verification pipeline,
    from initial classification through final payment authorization.

    Attributes:
        task_id: The CrossMod task ID being verified
        task_name: Human-readable task name
        work_type: Work type category (e.g., 'painting', 'structural')
        passed_gate: Whether photo passed classification gate
        gate_confidence: Classification confidence (0-100)
        photo_description: Detailed description from vision model
        verification_reasoning_en: English verification reasoning
        verification_reasoning_es: Spanish verification reasoning
        approval_score: 0-100 score (0=reject, 100=approve)
        decision: Final decision (APPROVED, NEEDS_REVIEW, REJECTED)
        threshold_used: The approval threshold applied
        payment_amount: USD amount for the task
        payment_approved: Whether payment is authorized
        thinking_level: Reasoning depth used (low/medium/high)
        timestamp: ISO format timestamp of verification

    Approval Score Interpretation:
        - 0-49%: REJECTED - Work not complete or major issues
        - 50% to threshold-1: NEEDS_REVIEW - Requires human review
        - threshold% to 100%: APPROVED - Work complete, payment authorized

    Example:
        >>> result = VerificationResult(
        ...     task_id="CM-001",
        ...     task_name="Interior Wall Painting",
        ...     work_type="painting",
        ...     passed_gate=True,
        ...     gate_confidence=95.0,
        ...     photo_description="Freshly painted walls visible...",
        ...     verification_reasoning_en="Work appears complete...",
        ...     verification_reasoning_es="El trabajo parece completo...",
        ...     approval_score=78.0,
        ...     decision="APPROVED",
        ...     threshold_used=65,
        ...     payment_amount=350.00,
        ...     payment_approved=True,
        ...     thinking_level="medium",
        ...     timestamp="2026-02-01T10:30:00"
        ... )
    """
    # Task information
    task_id: str
    task_name: str
    work_type: str

    # Classification gate results
    passed_gate: bool
    gate_confidence: float

    # Verification results
    photo_description: str              # Detailed description from vision model
    verification_reasoning_en: str      # English reasoning
    verification_reasoning_es: str      # Spanish reasoning
    approval_score: float               # 0-100 (0=reject, 100=approve)

    # Decision
    decision: str                       # APPROVED, NEEDS_REVIEW, REJECTED
    threshold_used: int                 # The threshold applied

    # Payment info
    payment_amount: float
    payment_approved: bool

    # Metadata
    thinking_level: str
    timestamp: str

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert the result to a dictionary for JSON serialization.

        Returns:
            Dictionary representation of the verification result.
        """
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'VerificationResult':
        """
        Create a VerificationResult from a dictionary.

        Args:
            data: Dictionary with verification result data

        Returns:
            VerificationResult instance
        """
        return cls(**data)

    def get_decision_color(self) -> str:
        """
        Get a color code for the decision (for display purposes).

        Returns:
            Hex color code string

        Example:
            >>> result.get_decision_color()
            '#28a745'  # Green for APPROVED
        """
        colors = {
            "APPROVED": "#28a745",      # Green
            "NEEDS_REVIEW": "#ffc107",  # Yellow
            "REJECTED": "#dc3545"       # Red
        }
        return colors.get(self.decision, "#6c757d")  # Gray default

    def get_score_color(self) -> str:
        """
        Get a color code based on the approval score.

        Returns:
            Hex color code string
        """
        if self.approval_score >= self.threshold_used:
            return "#28a745"  # Green
        elif self.approval_score >= 50:
            return "#ffc107"  # Yellow
        else:
            return "#dc3545"  # Red

    def get_summary(self, lang: str = 'en') -> str:
        """
        Get a brief summary of the verification result.

        Args:
            lang: Language code ('en' or 'es')

        Returns:
            Summary string in requested language
        """
        if lang == 'es':
            payment_str = f"${self.payment_amount:.2f} APROBADO" if self.payment_approved else "NO APROBADO"
            return (
                f"Tarea: {self.task_id}\n"
                f"Decision: {self.decision}\n"
                f"Puntuacion: {self.approval_score:.0f}%\n"
                f"Pago: {payment_str}"
            )
        else:
            payment_str = f"${self.payment_amount:.2f} APPROVED" if self.payment_approved else "NOT APPROVED"
            return (
                f"Task: {self.task_id}\n"
                f"Decision: {self.decision}\n"
                f"Score: {self.approval_score:.0f}%\n"
                f"Payment: {payment_str}"
            )

    def __str__(self) -> str:
        """String representation of the result."""
        payment_str = "PAID" if self.payment_approved else "NOT PAID"
        return (
            f"VerificationResult({self.task_id}: {self.decision}, "
            f"score={self.approval_score:.0f}%, {payment_str})"
        )


# ==============================================================================
# FACTORY FUNCTIONS
# ==============================================================================

def create_gate_rejection_result(
    task_id: str,
    task_name: str,
    work_type: str,
    gate_confidence: float,
    reasoning_en: str,
    reasoning_es: str,
    payment_amount: float,
    threshold: int,
    timestamp: str
) -> VerificationResult:
    """
    Create a VerificationResult for photos rejected at the classification gate.

    This is used when a photo fails the classification gate (not construction-related
    or low confidence). The verification pipeline stops early.

    Args:
        task_id: The task being verified
        task_name: Human-readable task name
        work_type: Work type category
        gate_confidence: Confidence from classification
        reasoning_en: English rejection reason
        reasoning_es: Spanish rejection reason
        payment_amount: Task payment amount
        threshold: Approval threshold for the work type
        timestamp: ISO timestamp

    Returns:
        VerificationResult with decision=REJECTED and payment_approved=False

    Example:
        >>> result = create_gate_rejection_result(
        ...     task_id="CM-001",
        ...     task_name="Interior Painting",
        ...     work_type="painting",
        ...     gate_confidence=45.0,
        ...     reasoning_en="Photo shows personal photo, not construction",
        ...     reasoning_es="La foto muestra foto personal, no construccion",
        ...     payment_amount=350.00,
        ...     threshold=65,
        ...     timestamp="2026-02-01T10:30:00"
        ... )
    """
    return VerificationResult(
        task_id=task_id,
        task_name=task_name,
        work_type=work_type,
        passed_gate=False,
        gate_confidence=gate_confidence,
        photo_description="N/A - Rejected at classification gate",
        verification_reasoning_en=f"Photo rejected: {reasoning_en}",
        verification_reasoning_es=f"Foto rechazada: {reasoning_es}",
        approval_score=0.0,
        decision="REJECTED",
        threshold_used=threshold,
        payment_amount=payment_amount,
        payment_approved=False,
        thinking_level="N/A",
        timestamp=timestamp
    )


# ==============================================================================
# MODULE TEST
# ==============================================================================

if __name__ == "__main__":
    print("LuxtonPOC VerificationResult Test")
    print("=" * 40)

    # Create a sample approved result
    approved = VerificationResult(
        task_id="CM-001",
        task_name="Interior Wall Painting",
        work_type="painting",
        passed_gate=True,
        gate_confidence=95.0,
        photo_description="Photo shows freshly painted walls in living room...",
        verification_reasoning_en="Work appears complete. Walls show even coverage.",
        verification_reasoning_es="El trabajo parece completo. Las paredes muestran cobertura uniforme.",
        approval_score=78.0,
        decision="APPROVED",
        threshold_used=65,
        payment_amount=350.00,
        payment_approved=True,
        thinking_level="medium",
        timestamp="2026-02-01T10:30:00"
    )

    print(f"\nApproved result: {approved}")
    print(f"Decision color: {approved.get_decision_color()}")
    print(f"\nSummary (EN):\n{approved.get_summary('en')}")
    print(f"\nSummary (ES):\n{approved.get_summary('es')}")

    # Create a gate rejection
    rejected = create_gate_rejection_result(
        task_id="CM-001",
        task_name="Interior Wall Painting",
        work_type="painting",
        gate_confidence=25.0,
        reasoning_en="Photo shows people at a wedding, not construction",
        reasoning_es="La foto muestra personas en una boda, no construccion",
        payment_amount=350.00,
        threshold=65,
        timestamp="2026-02-01T11:00:00"
    )

    print(f"\nRejected result: {rejected}")
