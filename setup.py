"""
Setup script for Plant Classification MLOps Project
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8")

setup(
    name="plant-classification-mlops",
    version="1.0.0",
    author="Your Team",
    author_email="your.email@example.com",
    description="MLOps pipeline for binary image classification (Dandelion vs Grass)",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/plant-classification-mlops",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Education",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.10",
    install_requires=[
        "torch>=2.0.0",
        "torchvision>=0.15.0",
        "fastai>=2.7.12",
        "scikit-learn>=1.3.0",
        "numpy>=1.24.0",
        "pandas>=2.0.0",
        "Pillow>=10.0.0",
        "mlflow>=2.8.0",
        "requests>=2.31.0",
        "aiohttp>=3.9.0",
        "psycopg2-binary>=2.9.9",
        "sqlalchemy>=2.0.0",
        "boto3>=1.28.0",
        "minio>=7.2.0",
        "fastapi>=0.104.0",
        "uvicorn[standard]>=0.24.0",
        "streamlit>=1.28.0",
        "pyyaml>=6.0.1",
        "tqdm>=4.66.0",
        "python-dotenv>=1.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "pytest-asyncio>=0.21.0",
            "black>=23.10.0",
            "flake8>=6.1.0",
            "mypy>=1.6.0",
            "isort>=5.12.0",
        ],
        "airflow": [
            "apache-airflow>=2.7.0",
            "apache-airflow-providers-docker>=3.9.0",
            "apache-airflow-providers-postgres>=5.7.0",
        ],
        "monitoring": [
            "prometheus-client>=0.18.0",
            "locust>=2.17.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "run-data-pipeline=run_data_pipeline:main",
        ],
    },
)
