"""
Enumerations for LuxtonPOC
==========================

This module defines the enumeration types used throughout the
CrossMod Task Verification System.

Enums:
------
- WorkType: Categories of construction work with confidence thresholds
- PaymentMethod: Available payment methods for workers

Constants:
----------
- CONFIDENCE_THRESHOLDS: Approval thresholds by work type

Work Type Thresholds Explained:
-------------------------------
Different types of construction work have different approval thresholds
based on safety criticality and potential consequences of errors:

- Structural (85%): Highest threshold - safety-critical work that could
  cause structural failure if done incorrectly
- Electrical (80%): High threshold - code compliance required, fire risk
- Plumbing/HVAC (75%): Moderate-high - water damage and comfort risks
- Finishing work (65-70%): Lower thresholds - primarily aesthetic concerns

Author: Victory Square Partners
"""

from enum import Enum
from typing import Dict


class WorkType(Enum):
    """
    Categories of construction work for CrossMod homes.

    Each work type has associated confidence thresholds that determine
    when AI verification can auto-approve vs requiring human review.

    Attributes:
        STRUCTURAL: Framing, foundation, load-bearing work
        ELECTRICAL: Wiring, panels, outlets, switches
        PLUMBING: Pipes, fixtures, drains
        HVAC: Heating, ventilation, air conditioning
        DRYWALL: Hanging, taping, mudding drywall
        PAINTING: Interior/exterior paint application
        FLOORING: Carpet, tile, hardwood installation
        FINISHING: Trim, doors, hardware installation
        EXTERIOR: Siding, roofing, gutters
        SITE_WORK: Grading, landscaping, driveway

    Example:
        >>> task_type = WorkType.PAINTING
        >>> print(task_type.value)
        'painting'
        >>> threshold = CONFIDENCE_THRESHOLDS[task_type]
        >>> print(f"Approval threshold: {threshold['approved']}%")
        Approval threshold: 65%
    """
    STRUCTURAL = "structural"      # Framing, foundation, load-bearing
    ELECTRICAL = "electrical"      # Wiring, panels, outlets
    PLUMBING = "plumbing"          # Pipes, fixtures, drains
    HVAC = "hvac"                  # Heating, ventilation, AC
    DRYWALL = "drywall"            # Hanging, taping, mudding
    PAINTING = "painting"          # Interior/exterior paint
    FLOORING = "flooring"          # Carpet, tile, hardwood
    FINISHING = "finishing"        # Trim, doors, hardware
    EXTERIOR = "exterior"          # Siding, roofing, gutters
    SITE_WORK = "site_work"        # Grading, landscaping, driveway


class PaymentMethod(Enum):
    """
    Available payment methods for construction workers.

    The system supports multiple payment methods to accommodate workers
    who may not have traditional banking relationships.

    Attributes:
        ACH_DIRECT_DEPOSIT: Traditional bank transfer (1-2 business days)
        PREPAID_CARD: Instant load to prepaid debit card
        CASH_PICKUP: Cash available at designated pickup location
        DIGITAL_WALLET: Mobile payment (Venmo, PayPal, etc.)

    Example:
        >>> method = PaymentMethod.PREPAID_CARD
        >>> print(method.value)
        'prepaid'
    """
    ACH_DIRECT_DEPOSIT = "ach"       # Traditional bank transfer
    PREPAID_CARD = "prepaid"         # Instant prepaid card load
    CASH_PICKUP = "cash"             # Cash pickup at location
    DIGITAL_WALLET = "wallet"        # Digital wallet (Venmo, etc.)


# ==============================================================================
# CONFIDENCE THRESHOLDS BY WORK TYPE
# ==============================================================================

CONFIDENCE_THRESHOLDS: Dict[WorkType, Dict] = {
    # -------------------------------------------------------------------------
    # Safety-Critical Work (High Thresholds)
    # -------------------------------------------------------------------------
    WorkType.STRUCTURAL: {
        'approved': 85,     # Must be 85%+ for auto-approval
        'review': 70,       # 70-84% requires human review
        'description': 'Safety-critical structural work - framing, foundation'
    },
    WorkType.ELECTRICAL: {
        'approved': 80,
        'review': 65,
        'description': 'Code compliance required - wiring, panels, outlets'
    },

    # -------------------------------------------------------------------------
    # Moderate Risk Work (Medium-High Thresholds)
    # -------------------------------------------------------------------------
    WorkType.PLUMBING: {
        'approved': 75,
        'review': 60,
        'description': 'Water damage risk - pipes, fixtures, drains'
    },
    WorkType.HVAC: {
        'approved': 75,
        'review': 60,
        'description': 'System functionality critical - heating, ventilation, AC'
    },
    WorkType.EXTERIOR: {
        'approved': 75,
        'review': 60,
        'description': 'Weather protection - siding, roofing, gutters'
    },

    # -------------------------------------------------------------------------
    # Quality/Finish Work (Lower Thresholds)
    # -------------------------------------------------------------------------
    WorkType.DRYWALL: {
        'approved': 70,
        'review': 55,
        'description': 'Quality finish required - hanging, taping, mudding'
    },
    WorkType.FLOORING: {
        'approved': 70,
        'review': 55,
        'description': 'Installation quality - carpet, tile, hardwood'
    },
    WorkType.FINISHING: {
        'approved': 70,
        'review': 55,
        'description': 'Detail work - trim, doors, hardware'
    },
    WorkType.SITE_WORK: {
        'approved': 70,
        'review': 55,
        'description': 'Drainage and access - grading, landscaping'
    },

    # -------------------------------------------------------------------------
    # Aesthetic Work (Lowest Thresholds)
    # -------------------------------------------------------------------------
    WorkType.PAINTING: {
        'approved': 65,
        'review': 50,
        'description': 'Primarily aesthetic - interior/exterior paint'
    },
}


# ==============================================================================
# HELPER FUNCTIONS
# ==============================================================================

def get_threshold_for_work_type(work_type: WorkType) -> Dict:
    """
    Get the confidence threshold settings for a work type.

    Args:
        work_type: The WorkType enum value

    Returns:
        Dictionary with 'approved', 'review', and 'description' keys

    Example:
        >>> thresh = get_threshold_for_work_type(WorkType.ELECTRICAL)
        >>> print(f"Approval: {thresh['approved']}%")
        Approval: 80%
    """
    return CONFIDENCE_THRESHOLDS[work_type]


def print_all_thresholds():
    """
    Print all work type thresholds in a formatted table.

    Useful for documentation and debugging.

    Example:
        >>> print_all_thresholds()
        Work Type Confidence Thresholds
        ===============================
        ...
    """
    print("Work Type Confidence Thresholds")
    print("=" * 70)
    print(f"{'Work Type':<15} {'Approve':<10} {'Review':<12} {'Description'}")
    print("-" * 70)

    for work_type, thresh in CONFIDENCE_THRESHOLDS.items():
        approve_range = f"{thresh['approved']}%+"
        review_range = f"{thresh['review']}-{thresh['approved']-1}%"
        print(f"{work_type.value:<15} {approve_range:<10} {review_range:<12} {thresh['description']}")


# ==============================================================================
# MODULE TEST
# ==============================================================================

if __name__ == "__main__":
    print("LuxtonPOC Enumerations Test")
    print("=" * 40)

    print("\nWorkType values:")
    for wt in WorkType:
        print(f"  - {wt.name}: '{wt.value}'")

    print("\nPaymentMethod values:")
    for pm in PaymentMethod:
        print(f"  - {pm.name}: '{pm.value}'")

    print("\n")
    print_all_thresholds()
