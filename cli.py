# import click
# import fnmatch
# import warnings
# from pathlib import Path
# from tree_sitter import Parser
# from tree_sitter_languages import get_parser

# # 🔥 SILENCE TREE-SITTER DEPRECATION WARNINGS FOR A CLEAN CLI OUTPUT
# warnings.filterwarnings("ignore", category=FutureWarning, module="tree_sitter")

# # ==========================================
# # 🛠️ CORE CONFIGURATION & GITIGNORE CHECKER
# # ==========================================
# class GitIgnoreChecker:
#     def __init__(self, repo_root: Path):
#         self.repo_root = repo_root.resolve()
#         self.rules = [
#             ".git/", "node_modules/", "__pycache__/", "*.pyc", 
#             ".DS_Store", ".env", "venv/", ".venv/", "dist/", "build/",
#             "*.png", "*.jpg", "*.jpeg", "*.gif", "*.ico", "*.pdf", ".llm-context.md" # Don't parse itself!
#         ]
#         self._load_gitignore()

#     def _load_gitignore(self):
#         gitignore_path = self.repo_root / ".gitignore"
#         if gitignore_path.exists():
#             with open(gitignore_path, "r", encoding="utf-8") as f:
#                 for line in f:
#                     line = line.strip()
#                     if line and not line.startswith("#"):
#                         self.rules.append(line)

#     def should_ignore(self, target_path: Path) -> bool:
#         try:
#             rel_path = target_path.resolve().relative_to(self.repo_root)
#         except ValueError:
#             return True
            
#         rel_path_str = str(rel_path).replace("\\", "/")
#         is_dir = target_path.is_dir()

#         for rule in self.rules:
#             cleaned_rule = rule
#             if cleaned_rule.endswith("/"):
#                 cleaned_rule = cleaned_rule.rstrip("/")
#                 if not is_dir and not f"{cleaned_rule}/" in rel_path_str:
#                     continue

#             if fnmatch.fnmatch(rel_path_str, cleaned_rule) or \
#                fnmatch.fnmatch(target_path.name, cleaned_rule) or \
#                any(fnmatch.fnmatch(part, cleaned_rule) for part in rel_path.parts):
#                 return True
#         return False

#     def list_valid_files(self) -> list[Path]:
#         valid_files = []
#         def walk(current_dir: Path):
#             if self.should_ignore(current_dir) and current_dir != self.repo_root:
#                 return
#             for item in current_dir.iterdir():
#                 if self.should_ignore(item):
#                     continue
#                 if item.is_dir():
#                     walk(item)
#                 elif item.is_file():
#                     valid_files.append(item)
#         walk(self.repo_root)
#         return valid_files

# # ==========================================
# # 🧠 SYNTAX COMPRESSION & FALLBACK ENGINE
# # ==========================================
# def read_raw_fallback(file_path: Path, max_lines: int = 150) -> str:
#     try:
#         with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
#             lines = f.readlines()
        
#         if len(lines) > max_lines:
#             truncated = lines[:max_lines]
#             return "".join(truncated) + f"\n... [Truncated! {len(lines) - max_lines} lines hidden to save tokens]"
#         return "".join(lines)
#     except Exception as e:
#         return f"... [Error reading text file: {str(e)}]"

# def compress_code(file_path: Path, language_name: str) -> str:
#     with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
#         source_code = f.read()

#     try:
#         parser = get_parser(language_name)
#         tree = parser.parse(bytes(source_code, "utf8"))
#     except Exception:
#         return read_raw_fallback(file_path)

#     compressed_lines = []
    
#     def traverse(node):
#         if language_name == "python":
#             if node.type in ['import_from_statement', 'import_statement']:
#                 compressed_lines.append(source_code[node.start_byte:node.end_byte])
#             elif node.type == 'class_definition':
#                 name_node = node.child_by_field_name('name')
#                 name = source_code[name_node.start_byte:name_node.end_byte] if name_node else "Unknown"
#                 compressed_lines.append(f"\(\nclass {name}:\)")
#             elif node.type == 'function_definition':
#                 name_node = node.child_by_field_name('name')
#                 param_node = node.child_by_field_name('parameters')
#                 func_name = source_code[name_node.start_byte:name_node.end_byte] if name_node else "fn"
#                 params = source_code[param_node.start_byte:param_node.end_byte] if param_node else "()"
#                 depth = "    " if node.parent and node.parent.type == 'class_definition' else ""
#                 compressed_lines.append(f"{depth}def {func_name}{params}: ...")
#                 return

#         elif language_name in ["typescript", "tsx", "javascript"]:
#             if node.type == 'import_statement':
#                 compressed_lines.append(source_code[node.start_byte:node.end_byte])
#             elif node.type in ['interface_declaration', 'type_alias_declaration']:
#                 name_node = node.child_by_field_name('name')
#                 name = source_code[name_node.start_byte:name_node.end_byte] if name_node else "Type"
#                 compressed_lines.append(f"\ntype/interface {name} {{ ... }}")
#             elif node.type in ['function_declaration', 'lexical_declaration', 'export_statement']:
#                 node_str = source_code[node.start_byte:node.end_byte]
#                 first_line = node_str.split('\n')[0].split('{')[0].strip()
#                 if "export" in node_str or "Component" in first_line:
#                     compressed_lines.append(f"{first_line} {{ ... }}")
#                     return

#         for child in node.children:
#             traverse(child)

#     traverse(tree.root_node)
#     result = "\n".join([line for line in compressed_lines if line.strip()])
#     return result if result.strip() else "... [Implementation contents hidden]"

# # ==========================================
# # 🌿 RECURSIVE VISUAL FILE TREE GENERATOR
# # ==========================================
# def generate_visual_tree(current_dir: Path, checker: GitIgnoreChecker, prefix: str = "") -> str:
#     """Creates a visual string tree layout skipping gitignored configurations."""
#     tree_lines = []
#     items = sorted(list(current_dir.iterdir()), key=lambda x: (not x.is_dir(), x.name.lower()))
#     filtered_items = [item for item in items if not checker.should_ignore(item)]
    
#     for i, item in enumerate(filtered_items):
#         is_last = (i == len(filtered_items) - 1)
#         connector = "└── " if is_last else "├── "
        
#         if item.is_dir():
#             tree_lines.append(f"{prefix}{connector}{item.name}/")
#             new_prefix = prefix + ("    " if is_last else "│   ")
#             tree_lines.append(generate_visual_tree(item, checker, new_prefix))
#         else:
#             tree_lines.append(f"{prefix}{connector}{item.name}")
            
#     return "\n".join([line for line in tree_lines if line.strip()])

# # ==========================================
# # 🚀 CLICK TERMINAL INTERFACE ENTRYPOINT
# # ==========================================
# @click.command()
# @click.argument('target_dir', default='.', type=click.Path(exists=True, file_okay=False, path_type=Path))
# def shrink(target_dir: Path):
#     """ContextShrink: Compress codebases into hyper-dense context sheets for LLMs."""
#     target_dir = target_dir.resolve()
#     click.echo(click.style(f"🔍 Scanning repository: {target_dir}", fg="cyan"))
    
#     checker = GitIgnoreChecker(target_dir)
#     allowed_files = checker.list_valid_files()
    
#     # 🌿 Build Visual System Architecture Top-Level Map
#     click.echo(click.style("🌿 Structuring repository tree...", fg="yellow"))
#     visual_tree = generate_visual_tree(target_dir, checker)
    
#     final_output = [
#         "# Multi-Language Repository Architecture Map\n",
#         f"Generated dynamically by ContextShrink on targeted directory: `{target_dir.name}`\n",
#         "## 🗺️ Repository Structure Tree",
#         "```text",
#         f"{target_dir.name}/",
#         visual_tree,
#         "```\n",
#         "---",
#         "\n# 📄 Compressed Context Catalog\n"
#     ]
    
#     with click.progressbar(allowed_files, label="Compressing Source Files") as bar:
#         for file_path in bar:
#             file_path = file_path.resolve()
#             rel_path = file_path.relative_to(target_dir)
#             lang = None
            
#             if file_path.suffix == ".py":
#                 lang = "python"
#             elif file_path.suffix in [".ts", ".js"]:
#                 lang = "typescript"
#             elif file_path.suffix in [".tsx", ".jsx"]:
#                 lang = "tsx"

#             final_output.append(f"## File: `{rel_path}`")
            
#             if lang:
#                 final_output.append(f"```{lang}")
#                 final_output.append(compress_code(file_path, lang))
#                 final_output.append("```\n")
#             else:
#                 ext = file_path.suffix.lstrip(".") or "text"
#                 final_output.append(f"```{ext}")
#                 final_output.append(read_raw_fallback(file_path))
#                 final_output.append("```\n")

#     output_file = target_dir / ".llm-context.md"
#     with open(output_file, "w", encoding="utf-8") as f:
#         f.write("\n".join(final_output))
        
#     click.echo(click.style(f"🎉 Success! High-density context layout saved at: {output_file}", fg="green", bold=True))

# if __name__ == '__main__':
#     shrink()




import click
import fnmatch
import warnings
from pathlib import Path
from tree_sitter import Parser
from tree_sitter_languages import get_parser

warnings.filterwarnings("ignore", category=FutureWarning, module="tree_sitter")

# ==========================================
# 🛠️ CORE CONFIGURATION & GITIGNORE CHECKER
# ==========================================
class GitIgnoreChecker:
    def __init__(self, repo_root: Path):
        self.repo_root = repo_root.resolve()
        self.rules = [
            ".git/", "node_modules/", "__pycache__/", "*.pyc", 
            ".DS_Store", ".env", "venv/", ".venv/", "dist/", "build/",
            "*.png", "*.jpg", "*.jpeg", "*.gif", "*.ico", "*.pdf", ".llm-context.md"
        ]
        self._load_gitignore()

    def _load_gitignore(self):
        gitignore_path = self.repo_root / ".gitignore"
        if gitignore_path.exists():
            with open(gitignore_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        # Ensure uniform directory naming conventions
                        if not line.endswith("/") and (self.repo_root / line).is_dir():
                            line += "/"
                        self.rules.append(line)

    def should_ignore(self, target_path: Path) -> bool:
        try:
            # Always ensure working directories evaluate natively
            resolved_target = target_path.resolve()
            if resolved_target == self.repo_root:
                return False
            rel_path = resolved_target.relative_to(self.repo_root)
        except ValueError:
            return True
            
        rel_path_str = str(rel_path).replace("\\", "/")
        is_dir = target_path.is_dir()

        for rule in self.rules:
            cleaned_rule = rule
            if cleaned_rule.endswith("/"):
                cleaned_rule = cleaned_rule.rstrip("/")
                if not is_dir and not (f"{cleaned_rule}/" in rel_path_str or rel_path_str.startswith(f"{cleaned_rule}/")):
                    continue

            if fnmatch.fnmatch(rel_path_str, cleaned_rule) or \
               fnmatch.fnmatch(target_path.name, cleaned_rule) or \
               any(fnmatch.fnmatch(part, cleaned_rule) for part in rel_path.parts):
                return True
        return False

    def list_valid_files(self) -> list[Path]:
        valid_files = []
        def walk(current_dir: Path):
            if self.should_ignore(current_dir) and current_dir != self.repo_root:
                return
            # Sort items to keep visual order predictive
            for item in sorted(list(current_dir.iterdir()), key=lambda x: (not x.is_dir(), x.name.lower())):
                if self.should_ignore(item):
                    continue
                if item.is_dir():
                    walk(item)
                elif item.is_file():
                    valid_files.append(item)
        walk(self.repo_root)
        return valid_files

# ==========================================
# 🧠 SYNTAX COMPRESSION & FALLBACK ENGINE
# ==========================================
def read_raw_fallback(file_path: Path, max_lines: int = 150) -> str:
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
        if len(lines) > max_lines:
            truncated = lines[:max_lines]
            return "".join(truncated) + f"\n... [Truncated! {len(lines) - max_lines} lines hidden to save tokens]"
        return "".join(lines)
    except Exception as e:
        return f"... [Error reading text file: {str(e)}]"

def compress_code(file_path: Path, language_name: str) -> str:
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        source_code = f.read()

    try:
        parser = get_parser(language_name)
        tree = parser.parse(bytes(source_code, "utf8"))
    except Exception:
        return read_raw_fallback(file_path)

    compressed_lines = []
    
    def traverse(node):
        if language_name == "python":
            if node.type in ['import_from_statement', 'import_statement']:
                compressed_lines.append(source_code[node.start_byte:node.end_byte])
            elif node.type == 'class_definition':
                name_node = node.child_by_field_name('name')
                name = source_code[name_node.start_byte:name_node.end_byte] if name_node else "Unknown"
                compressed_lines.append(f"\nclass {name}:")
            elif node.type == 'function_definition':
                name_node = node.child_by_field_name('name')
                param_node = node.child_by_field_name('parameters')
                func_name = source_code[name_node.start_byte:name_node.end_byte] if name_node else "fn"
                params = source_code[param_node.start_byte:param_node.end_byte] if param_node else "()"
                depth = "    " if node.parent and node.parent.type == 'class_definition' else ""
                compressed_lines.append(f"{depth}def {func_name}{params}: ...")
                return

        elif language_name in ["typescript", "tsx", "javascript"]:
            if node.type == 'import_statement':
                compressed_lines.append(source_code[node.start_byte:node.end_byte])
            elif node.type in ['interface_declaration', 'type_alias_declaration']:
                name_node = node.child_by_field_name('name')
                name = source_code[name_node.start_byte:name_node.end_byte] if name_node else "Type"
                compressed_lines.append(f"\ntype/interface {name} {{ ... }}")
            elif node.type in ['function_declaration', 'lexical_declaration', 'export_statement']:
                node_str = source_code[node.start_byte:node.end_byte]
                lines = node_str.split('\n')
                first_line = lines[0].split('{')[0].strip() if lines else "function"
                if "export" in node_str or "Component" in first_line:
                    compressed_lines.append(f"{first_line} {{ ... }}")
                    return

        for child in node.children:
            traverse(child)

    traverse(tree.root_node)
    result = "\n".join([line for line in compressed_lines if line.strip()])
    return result if result.strip() else "... [Implementation contents hidden]"

# ==========================================
# 🌿 RECURSIVE VISUAL FILE TREE GENERATOR
# ==========================================
def generate_visual_tree(current_dir: Path, checker: GitIgnoreChecker, prefix: str = "") -> list:
    """Creates a line-by-line visual architectural string layout list structure."""
    tree_lines = []
    items = sorted(list(current_dir.iterdir()), key=lambda x: (not x.is_dir(), x.name.lower()))
    filtered_items = [item for item in items if not checker.should_ignore(item)]
    
    for i, item in enumerate(filtered_items):
        is_last = (i == len(filtered_items) - 1)
        connector = "└── " if is_last else "├── "
        
        if item.is_dir():
            tree_lines.append(f"{prefix}{connector}{item.name}/")
            new_prefix = prefix + ("    " if is_last else "│   ")
            tree_lines.extend(generate_visual_tree(item, checker, new_prefix))
        else:
            tree_lines.append(f"{prefix}{connector}{item.name}")
            
    return tree_lines

# ==========================================
# 🚀 CLICK TERMINAL INTERFACE ENTRYPOINT
# ==========================================
@click.command()
@click.argument('target_dir', default='.', type=click.Path(exists=True, file_okay=False, path_type=Path))
def shrink(target_dir: Path):
    """ContextShrink: Compress codebases into hyper-dense context sheets for LLMs."""
    target_dir = target_dir.resolve()
    click.echo(click.style(f"🔍 Scanning repository: {target_dir}", fg="cyan"))
    
    checker = GitIgnoreChecker(target_dir)
    allowed_files = checker.list_valid_files()
    
    click.echo(click.style("🌿 Structuring repository tree...", fg="yellow"))
    tree_array = generate_visual_tree(target_dir, checker)
    visual_tree = "\n".join(tree_array)
    
    final_output = [
        "# Multi-Language Repository Architecture Map\n",
        f"Generated dynamically by ContextShrink on targeted directory: `{target_dir.name}`\n",
        "## 🗺️ Repository Structure Tree",
        "```text",
        f"{target_dir.name}/",
        visual_tree,
        "```\n",
        "---",
        "\n# 📄 Compressed Context Catalog\n"
    ]
    
    with click.progressbar(allowed_files, label="Compressing Source Files") as bar:
        for file_path in bar:
            file_path = file_path.resolve()
            rel_path = file_path.relative_to(target_dir)
            lang = None
            
            # 🔥 CRITICAL FIX: Bypass configuration scripts from structural stripping filters
            is_config_file = "config" in file_path.name.lower() or file_path.suffix in [".json", ".md", ".html", ".css"]
            
            if not is_config_file:
                if file_path.suffix == ".py":
                    lang = "python"
                elif file_path.suffix in [".ts", ".js"]:
                    lang = "typescript"
                elif file_path.suffix in [".tsx", ".jsx"]:
                    lang = "tsx"

            final_output.append(f"## 📄 File: {rel_path}")
            
            if lang:
                final_output.append(f"```{lang}")
                final_output.append(compress_code(file_path, lang))
                final_output.append("```\n")
            else:
                ext = file_path.suffix.lstrip(".") or "text"
                final_output.append(f"```{ext}")
                final_output.append(read_raw_fallback(file_path))
                final_output.append("```\n")

    output_file = target_dir / ".llm-context.md"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("\n".join(final_output))
        
    click.echo(click.style(f"🎉 Success! High-density context layout saved at: {output_file}", fg="green", bold=True))

if __name__ == '__main__':
    shrink()