"""
LuxtonPOC Setup Script
======================

Setup script for installing the LuxtonPOC package.

Installation:
    pip install -e .

This will install the package in development mode, allowing you to
modify the source code without reinstalling.

Author: Victory Square Partners
"""

from setuptools import setup, find_packages

setup(
    name="luxtonpoc",
    version="0.1.0",
    description="CrossMod Task Verification System for Luxton Capital & Clayton Homes",
    author="Victory Square Partners",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "ollama>=0.4.0",
        "Pillow>=10.0.0",
        "pillow-heif>=0.18.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "black>=23.0.0",
            "mypy>=1.0.0",
        ],
        "notebook": [
            "jupyter>=1.0.0",
            "ipykernel>=6.0.0",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
)
