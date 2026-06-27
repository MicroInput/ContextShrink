from setuptools import setup

setup(
    name="context-shrink",
    version="0.1.2",  # 💡 Version updated for directory exclusion fix
    py_modules=["cli"],
    install_requires=[
        "click",
        "tree-sitter==0.21.3",
        "tree-sitter-language-pack"  # 🔥 Updated package dependency for Python 3.13+ support
    ],
    entry_points={
        "console_scripts": [
            "shrink=cli:shrink",
        ],
    },
)
