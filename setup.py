from setuptools import setup, find_packages

setup(
    name="agency-toolkit",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "genesis-core @ git+https://github.com/kimeisele/genesis_core.git",
        "typer>=0.9.0",
        "pillow>=10.0.0",
        "requests>=2.31.0",
        "pyyaml>=6.0",
        "pydantic>=2.0.0",
    ],
    entry_points={
        "console_scripts": [
            "agency=agency_toolkit.cli:app",
        ],
    },
    python_requires=">=3.10",
)
