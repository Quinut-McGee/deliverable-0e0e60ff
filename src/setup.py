from setuptools import setup, find_packages

setup(
    name="near-receipt-py",
    version="0.1.0",
    description="A Python package for receipt management on NEAR",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="Your Name",
    author_email="your.email@example.com",
    url="https://github.com/yourusername/near-receipt-py",
    packages=find_packages(where="near_receipt"),
    package_dir={"": "near_receipt"},
    include_package_data=True,
    install_requires=[
        "near-api-py>=1.0.0",
        "pydantic>=1.8.0",
        "httpx>=0.23.0",
    ],
    entry_points={
        "console_scripts": [
            "near-receipt-cli=near_receipt.cli:main",
        ],
    },
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
)
