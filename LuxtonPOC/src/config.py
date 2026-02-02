"""
Configuration Settings for LuxtonPOC
====================================

This module contains all configuration settings for the CrossMod
Task Verification System. Modify these settings to customize the
system behavior for different environments or requirements.

Configuration Options:
----------------------
- vision_model: The Ollama model used for photo analysis
- reasoning_model: The Ollama model used for verification reasoning
- photos_dir: Directory containing photos to process
- cache_dir: Directory for caching classification results
- default_thinking_level: Default reasoning depth (low/medium/high)

Usage:
------
>>> from src.config import CONFIG
>>> print(CONFIG['vision_model'])
'qwen3-vl:32b'

To modify settings at runtime:
>>> CONFIG['default_thinking_level'] = 'high'

Author: Victory Square Partners
"""

from pathlib import Path


# ==============================================================================
# MAIN CONFIGURATION
# ==============================================================================

CONFIG = {
    # -------------------------------------------------------------------------
    # AI Model Settings
    # -------------------------------------------------------------------------
    # The vision model is used for:
    # - Photo classification (construction vs non-construction)
    # - Detailed photo description for verification
    # Requires a vision-capable model (one that can process images)
    'vision_model': 'qwen3-vl:32b',

    # The reasoning model is used for:
    # - Refining classification results
    # - Verification reasoning and scoring
    # - Spanish translation of results
    # Should be a capable reasoning model with good language skills
    'reasoning_model': 'gpt-oss:120b',

    # -------------------------------------------------------------------------
    # Directory Settings
    # -------------------------------------------------------------------------
    # Directory containing photos to process
    # Can be relative (to project root) or absolute path
    'photos_dir': Path('data/photos'),

    # Directory for caching classification results
    # Caching avoids re-running classification on every notebook run
    'cache_dir': Path('data/cache'),

    # -------------------------------------------------------------------------
    # Verification Settings
    # -------------------------------------------------------------------------
    # Default thinking level for reasoning model
    # Options: 'low', 'medium', 'high'
    # Higher levels produce more thorough reasoning but take longer
    'default_thinking_level': 'medium',

    # Minimum confidence to pass classification gate
    # Photos below this confidence are rejected even if classified as construction
    'min_gate_confidence': 60.0,

    # -------------------------------------------------------------------------
    # Display Settings
    # -------------------------------------------------------------------------
    # Maximum width for displayed images (in pixels)
    'max_image_width': 400,

    # Maximum characters to show in reasoning display
    'max_reasoning_display': 2000,
}


# ==============================================================================
# CACHE FILE PATHS
# ==============================================================================

def get_cache_file_path() -> Path:
    """
    Get the full path to the classification cache file.

    Returns:
        Path object pointing to the cache JSON file.

    Example:
        >>> cache_path = get_cache_file_path()
        >>> print(cache_path)
        data/cache/classification_results.json
    """
    return CONFIG['cache_dir'] / 'classification_results.json'


def ensure_directories_exist():
    """
    Ensure all required directories exist.

    Creates the photos_dir and cache_dir if they don't exist.
    Call this at application startup.

    Example:
        >>> ensure_directories_exist()
        # Creates directories if needed
    """
    CONFIG['photos_dir'].mkdir(parents=True, exist_ok=True)
    CONFIG['cache_dir'].mkdir(parents=True, exist_ok=True)


# ==============================================================================
# MODEL AVAILABILITY CHECK
# ==============================================================================

def check_models_available() -> dict:
    """
    Check if required Ollama models are available.

    Returns:
        Dictionary with model names as keys and availability as values.

    Example:
        >>> status = check_models_available()
        >>> print(status)
        {'qwen3-vl:32b': True, 'gpt-oss:120b': True}

    Note:
        This requires ollama to be installed and running.
        If ollama is not available, returns False for all models.
    """
    try:
        from ollama import list as ollama_list

        # Get list of available models
        available = ollama_list()
        available_names = set()

        # Extract model names from the response
        if hasattr(available, 'models'):
            for model in available.models:
                if hasattr(model, 'name'):
                    available_names.add(model.name)
                elif hasattr(model, 'model'):
                    available_names.add(model.model)

        # Check our required models
        return {
            CONFIG['vision_model']: CONFIG['vision_model'] in available_names,
            CONFIG['reasoning_model']: CONFIG['reasoning_model'] in available_names,
        }

    except Exception as e:
        # Ollama not available or other error
        return {
            CONFIG['vision_model']: False,
            CONFIG['reasoning_model']: False,
            'error': str(e)
        }


# ==============================================================================
# CONFIGURATION VALIDATION
# ==============================================================================

def validate_config() -> list:
    """
    Validate the current configuration settings.

    Returns:
        List of warning/error messages. Empty list if all is valid.

    Example:
        >>> warnings = validate_config()
        >>> if warnings:
        ...     for w in warnings:
        ...         print(f"Warning: {w}")
    """
    warnings = []

    # Check thinking level
    valid_thinking = ['low', 'medium', 'high']
    if CONFIG['default_thinking_level'] not in valid_thinking:
        warnings.append(
            f"Invalid thinking level: {CONFIG['default_thinking_level']}. "
            f"Must be one of: {valid_thinking}"
        )

    # Check confidence threshold
    if not (0 <= CONFIG['min_gate_confidence'] <= 100):
        warnings.append(
            f"Invalid min_gate_confidence: {CONFIG['min_gate_confidence']}. "
            "Must be between 0 and 100."
        )

    # Check directories (warn if don't exist, but don't fail)
    if not CONFIG['photos_dir'].exists():
        warnings.append(
            f"Photos directory does not exist: {CONFIG['photos_dir']}. "
            "Call ensure_directories_exist() to create it."
        )

    return warnings


# ==============================================================================
# PRINT CONFIGURATION (for debugging)
# ==============================================================================

def print_config():
    """
    Print the current configuration settings.

    Useful for debugging and verification that settings are correct.

    Example:
        >>> print_config()
        LuxtonPOC Configuration
        =======================
        Vision Model: qwen3-vl:32b
        ...
    """
    print("LuxtonPOC Configuration")
    print("=" * 40)
    print(f"Vision Model:      {CONFIG['vision_model']}")
    print(f"Reasoning Model:   {CONFIG['reasoning_model']}")
    print(f"Photos Directory:  {CONFIG['photos_dir']}")
    print(f"Cache Directory:   {CONFIG['cache_dir']}")
    print(f"Thinking Level:    {CONFIG['default_thinking_level']}")
    print(f"Min Gate Conf.:    {CONFIG['min_gate_confidence']}%")
    print("=" * 40)


# ==============================================================================
# MODULE INITIALIZATION
# ==============================================================================

if __name__ == "__main__":
    # When run directly, print configuration and check models
    print_config()
    print("\nModel Availability:")
    print("-" * 40)
    status = check_models_available()
    for model, available in status.items():
        if model != 'error':
            status_str = "AVAILABLE" if available else "NOT FOUND"
            print(f"  {model}: {status_str}")
    if 'error' in status:
        print(f"  Error: {status['error']}")
