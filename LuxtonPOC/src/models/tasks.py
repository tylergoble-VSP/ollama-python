"""
CrossMod Task Definitions
=========================

This module defines the CrossModTask dataclass and provides sample tasks
for the POC demonstration. In production, tasks would come from a task
management system or database.

Classes:
--------
- CrossModTask: Represents a single construction task with bilingual support

Constants:
----------
- SAMPLE_TASKS: Pre-defined tasks for POC demonstration

Functions:
----------
- get_task_by_id: Look up a task by its ID
- get_tasks_by_type: Get all tasks of a specific work type

Task Structure:
---------------
Each CrossMod task includes:
- Unique ID (e.g., "CM-001")
- Bilingual name (English and Spanish)
- Bilingual description
- Work type category (determines approval threshold)
- Payment amount in USD
- Verification criteria (what to look for in photos)

Author: Victory Square Partners
"""

from dataclasses import dataclass
from typing import Dict, List, Optional

from .enums import WorkType, CONFIDENCE_THRESHOLDS


@dataclass
class CrossModTask:
    """
    Represents a single construction task in the CrossMod workflow.

    CrossMod homes require approximately 47 discrete tasks performed by
    construction crews after module delivery. Each task has defined
    verification criteria and payment amounts.

    Attributes:
        task_id: Unique identifier (e.g., "CM-001")
        name_en: Task name in English
        name_es: Task name in Spanish
        description_en: Detailed description in English
        description_es: Detailed description in Spanish
        work_type: WorkType enum categorizing the work
        payment_amount: Payment amount in USD
        verification_criteria: List of criteria to check in submitted photos

    Example:
        >>> task = CrossModTask(
        ...     task_id="CM-001",
        ...     name_en="Interior Painting",
        ...     name_es="Pintura Interior",
        ...     description_en="Paint all interior walls",
        ...     description_es="Pintar todas las paredes interiores",
        ...     work_type=WorkType.PAINTING,
        ...     payment_amount=350.00,
        ...     verification_criteria=["Walls show fresh paint", "No drips"]
        ... )
        >>> print(task.get_threshold()['approved'])
        65
    """
    task_id: str
    name_en: str
    name_es: str
    description_en: str
    description_es: str
    work_type: WorkType
    payment_amount: float
    verification_criteria: List[str]

    def get_threshold(self) -> Dict:
        """
        Get confidence thresholds for this task's work type.

        Returns:
            Dictionary with 'approved', 'review', and 'description' keys.

        Example:
            >>> task = get_task_by_id("CM-001")
            >>> thresh = task.get_threshold()
            >>> print(f"Needs {thresh['approved']}% for approval")
        """
        return CONFIDENCE_THRESHOLDS[self.work_type]

    def get_name(self, lang: str = 'en') -> str:
        """
        Get task name in specified language.

        Args:
            lang: Language code ('en' for English, 'es' for Spanish)

        Returns:
            Task name in the requested language.

        Example:
            >>> task = get_task_by_id("CM-001")
            >>> print(task.get_name('es'))
            'Pintura de Paredes Interiores - Sala de Estar'
        """
        return self.name_es if lang == 'es' else self.name_en

    def get_description(self, lang: str = 'en') -> str:
        """
        Get task description in specified language.

        Args:
            lang: Language code ('en' for English, 'es' for Spanish)

        Returns:
            Task description in the requested language.
        """
        return self.description_es if lang == 'es' else self.description_en


# ==============================================================================
# SAMPLE TASKS FOR POC DEMONSTRATION
# ==============================================================================

SAMPLE_TASKS = [
    # -------------------------------------------------------------------------
    # CM-001: Painting Task
    # -------------------------------------------------------------------------
    CrossModTask(
        task_id="CM-001",
        name_en="Interior Wall Painting - Living Room",
        name_es="Pintura de Paredes Interiores - Sala de Estar",
        description_en=(
            "Apply two coats of paint to all living room walls. "
            "Ensure even coverage with no drips or missed spots."
        ),
        description_es=(
            "Aplicar dos capas de pintura a todas las paredes de la sala. "
            "Asegurar cobertura uniforme sin goteos ni manchas."
        ),
        work_type=WorkType.PAINTING,
        payment_amount=350.00,
        verification_criteria=[
            "Walls show fresh paint coverage",
            "No visible drips or runs",
            "Even color throughout",
            "Clean edges at trim and ceiling",
            "Floor protected or clean"
        ]
    ),

    # -------------------------------------------------------------------------
    # CM-002: Drywall Task
    # -------------------------------------------------------------------------
    CrossModTask(
        task_id="CM-002",
        name_en="Drywall Installation - Bedroom",
        name_es="Instalacion de Paneles de Yeso - Dormitorio",
        description_en=(
            "Install drywall panels on bedroom walls and ceiling. "
            "Tape and mud all seams. Ready for sanding."
        ),
        description_es=(
            "Instalar paneles de yeso en paredes y techo del dormitorio. "
            "Encinte y enlode todas las juntas. Listo para lijar."
        ),
        work_type=WorkType.DRYWALL,
        payment_amount=500.00,
        verification_criteria=[
            "Drywall panels properly secured",
            "Screws at correct spacing (12-16 inches)",
            "Seams taped and mudded",
            "No gaps at corners",
            "Panels aligned properly"
        ]
    ),

    # -------------------------------------------------------------------------
    # CM-003: Demolition/Structural Task
    # -------------------------------------------------------------------------
    CrossModTask(
        task_id="CM-003",
        name_en="Demolition - Kitchen Pony Wall",
        name_es="Demolicion - Muro Bajo de Cocina",
        description_en=(
            "Demolish and remove the existing kitchen pony wall down to the "
            "subfloor. Properly dispose of debris and leave adjacent finishes "
            "and utilities intact."
        ),
        description_es=(
            "Demoler y remover el muro bajo existente en la cocina hasta el "
            "contrapiso. Desechar los escombros adecuadamente y mantener "
            "intactos los acabados adyacentes y las instalaciones."
        ),
        work_type=WorkType.STRUCTURAL,
        payment_amount=400.00,
        verification_criteria=[
            "Pony wall fully removed",
            "Subfloor clean and visible where wall was removed",
            "Debris cleared from work area",
            "No damage to adjacent walls, floor, or structural members",
            "Electrical/plumbing/HVAC (if present) exposed but intact",
            "All fasteners/anchors removed or safely cut flush"
        ]
    ),

    # -------------------------------------------------------------------------
    # CM-004: Electrical Task
    # -------------------------------------------------------------------------
    CrossModTask(
        task_id="CM-004",
        name_en="Electrical Outlet Installation",
        name_es="Instalacion de Tomacorrientes",
        description_en=(
            "Install electrical outlets per plan. Ensure proper grounding "
            "and code compliance."
        ),
        description_es=(
            "Instalar tomacorrientes segun el plano. Asegurar conexion a "
            "tierra y cumplimiento del codigo."
        ),
        work_type=WorkType.ELECTRICAL,
        payment_amount=275.00,
        verification_criteria=[
            "Outlets installed at correct height",
            "Proper spacing per code",
            "Wiring secured and organized",
            "Ground wires connected",
            "Cover plates installed or ready"
        ]
    ),

    # -------------------------------------------------------------------------
    # CM-005: Finishing Task
    # -------------------------------------------------------------------------
    CrossModTask(
        task_id="CM-005",
        name_en="Finish Work - Room Staging",
        name_es="Trabajo de Acabado - Preparacion de Habitacion",
        description_en=(
            "Final staging and preparation of room for handover. "
            "All fixtures in place, clean and ready."
        ),
        description_es=(
            "Preparacion final de la habitacion para entrega. "
            "Todos los accesorios en su lugar, limpio y listo."
        ),
        work_type=WorkType.FINISHING,
        payment_amount=200.00,
        verification_criteria=[
            "All fixtures installed",
            "Room is clean and debris-free",
            "Walls and floors undamaged",
            "Hardware properly attached",
            "Ready for occupancy"
        ]
    ),
]


# ==============================================================================
# TASK LOOKUP FUNCTIONS
# ==============================================================================

def get_task_by_id(task_id: str) -> Optional[CrossModTask]:
    """
    Look up a task by its ID.

    Args:
        task_id: The task ID to look up (e.g., "CM-001")

    Returns:
        CrossModTask if found, None if not found.

    Example:
        >>> task = get_task_by_id("CM-002")
        >>> if task:
        ...     print(f"Found: {task.name_en}")
        Found: Drywall Installation - Bedroom
    """
    for task in SAMPLE_TASKS:
        if task.task_id == task_id:
            return task
    return None


def get_tasks_by_type(work_type: WorkType) -> List[CrossModTask]:
    """
    Get all tasks of a specific work type.

    Args:
        work_type: The WorkType enum value to filter by

    Returns:
        List of CrossModTask objects matching the work type.

    Example:
        >>> painting_tasks = get_tasks_by_type(WorkType.PAINTING)
        >>> print(f"Found {len(painting_tasks)} painting tasks")
        Found 1 painting tasks
    """
    return [t for t in SAMPLE_TASKS if t.work_type == work_type]


def list_all_tasks():
    """
    Print a summary of all available tasks.

    Useful for debugging and documentation.
    """
    print("CrossMod Sample Tasks")
    print("=" * 80)

    for task in SAMPLE_TASKS:
        thresh = task.get_threshold()
        print(f"\n{task.task_id}: {task.name_en}")
        print(f"  Work Type: {task.work_type.value}")
        print(f"  Payment: ${task.payment_amount:.2f}")
        print(f"  Approval Threshold: {thresh['approved']}%")
        print(f"  Criteria: {len(task.verification_criteria)} items")


# ==============================================================================
# MODULE TEST
# ==============================================================================

if __name__ == "__main__":
    print("LuxtonPOC Tasks Test")
    print("=" * 40)

    # Test task lookup
    test_task = get_task_by_id("CM-002")
    if test_task:
        print(f"\nTask lookup test: Found '{test_task.name_en}'")
        print(f"  Spanish: '{test_task.name_es}'")
        print(f"  Payment: ${test_task.payment_amount}")
        print(f"  Threshold: {test_task.get_threshold()['approved']}%")
    else:
        print("Task lookup test: FAILED")

    print("\n")
    list_all_tasks()
