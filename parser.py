import tree_sitter
import tree_sitter_python as tspython

def get_python_parser():
    # Initialize the Python language grammar
    PY_LANGUAGE = tree_sitter.Language(tspython.language())
    parser = tree_sitter.Parser(PY_LANGUAGE)
    return parser

def extract_structural_context(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8") as f:
        source_code = f.read()

    parser = get_python_parser()
    tree = parser.parse(bytes(source_code, "utf8"))
    root_node = tree.root_node

    compressed_lines = []
    
    # Simple recursive function to find signatures
    def traverse(node):
        if node.type == 'import_from_statement' or node.type == 'import_statement':
            # Keep imports so the LLM understands dependencies
            compressed_lines.append(source_code[node.start_byte:node.end_byte])
            
        elif node.type == 'class_definition':
            # Extract class name and definition line
            name_node = node.child_by_field_name('name')
            class_name = source_code[name_node.start_byte:name_node.end_byte] if name_node else "Unknown"
            compressed_lines.append(f"\nclass {class_name}:")
            
        elif node.type == 'function_definition':
            # Extract function name and parameters, skip the massive body block
            name_node = node.child_by_field_name('name')
            param_node = node.child_by_field_name('parameters')
            
            func_name = source_code[name_node.start_byte:name_node.end_byte] if name_node else "unknown"
            params = source_code[param_node.start_byte:param_node.end_byte] if param_node else "()"
            
            # Use indentation to show scope
            depth = "    " if node.parent and node.parent.type == 'class_definition' else ""
            compressed_lines.append(f"{depth}def {func_name}{params}: ... (body hidden to save tokens)")
            return # Stop traversing deeper into the function body to save time/tokens

        # Continue walking the tree
        for child in node.children:
            traverse(child)

    traverse(root_node)
    return "\n".join(compressed_lines)

# Example Usage:
# print(extract_structural_context("your_fastapi_app/main.py"))
