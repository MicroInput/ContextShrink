import tree_sitter
import tree_sitter_typescript as ts_lang

def get_ts_parsers():
    """Initializes separate grammars for pure TS and React TSX files."""
    ts_language = tree_sitter.Language(ts_lang.language_typescript())
    tsx_language = tree_sitter.Language(ts_lang.language_tsx())
    
    return tree_sitter.Parser(ts_language), tree_sitter.Parser(tsx_language)

def extract_ts_context(file_path: str, is_tsx: bool = False) -> str:
    with open(file_path, "r", encoding="utf-8") as f:
        source_code = f.read()

    ts_parser, tsx_parser = get_ts_parsers()
    parser = tsx_parser if is_tsx else ts_parser
    
    tree = parser.parse(bytes(source_code, "utf8"))
    root_node = tree.root_node

    compressed_lines = []

    def traverse(node):
        # Capture import declarations to map dependencies
        if node.type == 'import_statement' or node.type == 'import_alias_declaration':
            compressed_lines.append(source_code[node.start_byte:node.end_byte])

        # Capture Types and Interfaces (Crucial for LLMs to understand data shapes)
        elif node.type in ['interface_declaration', 'type_alias_declaration']:
            name_node = node.child_by_field_name('name')
            name = source_code[name_node.start_byte:name_node.end_byte] if name_node else "Unknown"
            compressed_lines.append(f"\ntype/interface {name} {{ ... details encapsulated }}")

        # Capture React Component & Function signatures
        elif node.type in ['function_declaration', 'lexical_declaration']:
            node_str = source_code[node.start_byte:node.end_byte]
            
            # Look for indicators of an exported item
            is_export = "export" in node_str
            
            # Cleanly capture just the first line/signature of the function
            first_line = node_str.split('\n')[0].split('{')[0].strip()
            
            if is_export or "Component" in first_line:
                compressed_lines.append(f"{first_line} {{ ... (body hidden to save tokens) }}")
                return # Skip traversing deep inside the heavy UI rendering or logic block

        for child in node.children:
            traverse(child)

    traverse(root_node)
    return "\n".join(compressed_lines)

# Example Usage:
# print(extract_ts_context("src/components/Button.tsx", is_tsx=True))
