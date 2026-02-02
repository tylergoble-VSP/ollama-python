"""
Photo Description for Verification
==================================

This module provides the vision model photo analysis function that
generates detailed, task-focused descriptions of submitted photos.

The photo description is Stage 1 of the verification process. It
documents what is visible in the photo with specific attention to
the verification criteria for the assigned task.

Functions:
----------
- describe_photo_for_verification: Generate detailed photo description

Author: Victory Square Partners
"""

from ollama import chat

from ..config import CONFIG
from ..models.tasks import CrossModTask


def describe_photo_for_verification(
    image_path: str,
    task: CrossModTask,
    vision_model: str = None
) -> str:
    """
    Generate detailed photo description focused on task verification criteria.

    Uses the vision model to create a thorough, objective description of
    the photo that specifically addresses the verification criteria for
    the assigned task.

    Args:
        image_path: Path to the photo file
        task: The CrossMod task being verified
        vision_model: Vision model to use (defaults to CONFIG setting)

    Returns:
        Detailed description of the photo as a string

    The description includes:
        1. Overall Scene - What is visible, what type of work area
        2. Evidence of Claimed Work - Specific evidence related to task
        3. Quality Assessment - Workmanship quality visible in photo
        4. Criteria Checklist - Each verification criterion addressed
        5. Issues or Concerns - Any visible problems
        6. Additional Observations - Other relevant details

    Example:
        >>> from src.models.tasks import get_task_by_id
        >>> task = get_task_by_id("CM-001")
        >>> description = describe_photo_for_verification(
        ...     "data/photos/IMG_1470.JPG",
        ...     task
        ... )
        >>> print(description[:200])
    """
    if vision_model is None:
        vision_model = CONFIG['vision_model']

    # Build criteria list for the prompt
    criteria_list = "\n".join([f"  - {c}" for c in task.verification_criteria])

    description_prompt = f"""You are a construction site inspector documenting work for verification.

The worker claims to have completed this task:
TASK: {task.name_en}
DESCRIPTION: {task.description_en}

The verification criteria are:
{criteria_list}

Examine this photo and provide a DETAILED, OBJECTIVE description. Document:

1. **Overall Scene**: What is visible? What type of work area is shown?
2. **Evidence of Claimed Work**: What specific evidence relates to the task claimed?
3. **Quality Assessment**: Assess workmanship quality visible in the photo
4. **Criteria Checklist**: For each verification criterion, note if evidence is visible:
{criteria_list}
5. **Issues or Concerns**: Any visible problems, incomplete work, or safety issues
6. **Additional Observations**: Anything else relevant to verification
7. Assume that the photograph obeys the laws of gravity. Meaning if a person is in the photo, they are not positioned strangely. Also use other visual cues to verify the orientation of the picture if appropriate.

Be thorough and objective. Document exactly what you see, not assumptions. If unsure make a note of why you are unsure and how the picture could be supplemented to make you positive."""

    try:
        response = chat(
            model=vision_model,
            messages=[{
                'role': 'user',
                'content': description_prompt,
                'images': [image_path]
            }]
        )

        if hasattr(response, 'message') and hasattr(response.message, 'content'):
            return response.message.content
        elif isinstance(response, dict) and 'message' in response:
            return response['message'].get('content', 'No description available.')
        return str(response)

    except Exception as e:
        return f"Error generating description: {str(e)}"


# ==============================================================================
# MODULE TEST
# ==============================================================================

if __name__ == "__main__":
    print("LuxtonPOC Photo Description Test")
    print("=" * 40)
    print("\nThis module requires Ollama to be running.")
    print("To test, call describe_photo_for_verification() with an image path and task.")
    print("\nExample:")
    print("  from src.verification.photo_description import describe_photo_for_verification")
    print("  from src.models.tasks import get_task_by_id")
    print("  task = get_task_by_id('CM-001')")
    print("  desc = describe_photo_for_verification('data/photos/test.jpg', task)")
