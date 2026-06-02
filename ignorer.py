import fnmatch
from pathlib import Path
from typing import List

class GitIgnoreChecker:
    def __init__(self, repo_root: Path):
        self.repo_root = repo_root.resolve()
        self.rules = []
        self._load_gitignore()

    def _load_gitignore(self):
        """Locates and parses the .gitignore file into memory."""
        gitignore_path = self.repo_root / ".gitignore"
        
        # Always inject industry-standard defaults to save tokens out of the box
        self.rules = [
            ".git/", "node_modules/", "__pycache__/", "*.pyc", 
            ".DS_Store", ".env", "venv/", ".venv/", "dist/", "build/"
        ]

        if gitignore_path.exists():
            with open(gitignore_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    # Skip empty lines and comments
                    if not line or line.startswith("#"):
                        continue
                    self.rules.append(line)

    def should_ignore(self, target_path: Path) -> bool:
        """Determines if a file or directory matches any gitignore rules."""
        # Calculate path relative to the repository root
        try:
            rel_path = target_path.resolve().relative_to(self.repo_root)
        except ValueError:
            return True # If it's outside the repo root, ignore it
            
        rel_path_str = str(rel_path).replace("\\", "/") # Normalize Windows paths
        
        is_dir = target_path.is_dir()

        for rule in self.rules:
            cleaned_rule = rule
            
            # 1. Handle directory-only rules (trailing slash)
            if cleaned_rule.endswith("/"):
                cleaned_rule = cleaned_rule.rstrip("/")
                if not is_dir and not f"{cleaned_rule}/" in rel_path_str:
                    continue

            # 2. Check match against the full relative path or just the filename
            if fnmatch.fnmatch(rel_path_str, cleaned_rule) or \
               fnmatch.fnmatch(target_path.name, cleaned_rule) or \
               any(fnmatch.fnmatch(part, cleaned_rule) for part in rel_path.parts):
                return True

        return False

    def list_valid_files(self) -> List[Path]:
        """Recursively walks the directory tree yielding only non-ignored files."""
        valid_files = []
        
        def walk(current_dir: Path):
            # Check if the directory itself is ignored before diving in
            if self.should_ignore(current_dir) and current_dir != self.repo_root:
                return

            for item in current_dir.iterdir():
                if self.should_ignore(item):
                    continue
                if item.is_dir():
                    walk(item) # Recursive walk
                elif item.is_file():
                    valid_files.append(item)

        walk(self.repo_root)
        return valid_files

# Example Usage:
# checker = GitIgnoreChecker(Path("."))
# print([str(f) for f in checker.list_valid_files()])
