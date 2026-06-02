from setuptools import setup

setup(
    name="context-shrink",
    version="0.1.0",
    py_modules=["cli"],
    install_requires=[
        "click",
        "tree-sitter==0.21.3",
        "tree-sitter-languages"
    ],
    entry_points={
        "console_scripts": [
            "shrink=cli:shrink",
        ],
    },
)
