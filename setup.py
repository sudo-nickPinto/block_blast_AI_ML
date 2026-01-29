"""
Setup configuration for Block Blast AI/ML.

Install with:
    pip install -e .
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="blockblast",
    version="0.1.0",
    author="Block Blast AI Team",
    description="AI-powered Block Blast game with ML for optimal move suggestions",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/sudo-nickPinto/block_blast_AI_ML",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Games/Entertainment :: Puzzle Games",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.10",
    install_requires=[
        "numpy>=1.24.0",
        "pygame>=2.5.0",
    ],
    extras_require={
        "ml": [
            "torch>=2.0.0",
            "gymnasium>=0.29.0",
            "tqdm>=4.65.0",
        ],
        "dev": [
            "pytest>=7.3.0",
            "pytest-cov>=4.1.0",
            "black>=23.3.0",
            "flake8>=6.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "blockblast=blockblast.__main__:main",
        ],
    },
)
