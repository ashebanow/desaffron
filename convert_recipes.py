#!/usr/bin/env python3
"""
Convert Saffron recipe exports to Paprika multi-recipe YAML format.
"""

import re
import sys
from pathlib import Path
from typing import Optional, List

# Category assignment rules: (keywords_or_none, categories)
# If keywords match (case-insensitive in name or ingredients), use those categories
# Otherwise fall back to the section-based categories
CATEGORY_RULES = [
    # Specific recipe types that should override section
    (['bao', 'buns', 'steamed buns', 'dim sum', 'dumplings', 'potstickers', 'gyoza', 'mandu', 'momo'], '[Breads]'),
    (['crackers', 'crispbread', 'water crackers', 'ritz'], '[Crackers]'),
    (['pizza'], '[Pizza]'),
    (['smoothie', 'milkshake', 'lemonade', 'iced tea', 'cocktail', 'drink', 'beverage'], '[Beverages]'),
    (['salad', 'slaw', 'coleslaw', 'potato salad', 'pasta salad'], '[Salads]'),
    (['soup', 'stew', 'chili', 'chowder', 'bisque'], '[Soups]'),
    (['ice cream', 'sorbet', 'gelato', 'frozen yogurt', 'granita'], '[Desserts, Ice Cream]'),
    (['pie', 'cobbler', 'crumble', 'tart', 'galette'], '[Desserts, Pies & Tarts]'),
    (['cake', 'cupcake', 'muffin', 'scone', 'pastry'], '[Desserts, Cakes & Cupcakes]'),
    (['cookie', 'brownie', 'bar', 'biscotti'], '[Desserts, Cookies]'),
    (['bread', 'loaf', 'roll', 'brioche', 'sourdough', 'pita', 'naan', 'tortilla', 'focaccia', 'ciabatta'], '[Breads]'),
    (['pancake', 'waffle', 'french toast', 'crepe', 'omelette', 'scrambled eggs', 'eggs benedict'], '[Breakfast]'),
    (['cocktail', 'martini', 'mojito', 'margarita', 'old fashioned', 'whiskey', 'vodka', 'gin', 'rum'], '[Beverages]'),
    (['sandwich', 'burger', 'hot dog', 'sub', 'taco', 'burrito', 'quesadilla'], '[Sandwiches]'),
    (['steak', 'beef', 'ribeye', 'sirloin', 'filet', 'brisket', 'pot roast', 'meatloaf'], '[Beef]'),
    (['lamb', 'rack of lamb', 'lamb chop', 'lamb leg', 'mutton'], '[Lamb]'),
    (['chicken breast', 'chicken thigh', 'chicken wing', 'chicken legs', 'ground chicken', 'turkey breast', 'ground turkey', 'duck', 'goose'], '[Poultry]'),
    (['pork', 'bacon', 'ham', 'sausage', 'ribs', 'pork belly', 'porchetta'], '[Pork]'),
    (['fish', 'salmon', 'tuna', 'cod', 'halibut', 'tilapia', 'trout', 'seafood', 'shrimp', 'lobster', 'crab', 'scallop', 'mussel', 'clam', 'oyster'], '[Seafood]'),
    (['pasta', 'spaghetti', 'fettuccine', 'linguine', 'penne', 'rigatoni', 'lasagna', 'macaroni', 'gnocchi', 'ravioli', 'tagliatelle'], '[Pasta]'),
    (['vegetable', 'veggie', 'vegetarian', 'vegan', 'plant-based'], '[Vegetarian]'),
]

def determine_categories(recipe: dict) -> str:
    """Determine Paprika categories based on recipe content, not just section."""
    name = recipe.get('Title', '').lower()
    ingredients = recipe.get('Ingredients', '').lower()
    instructions = recipe.get('Instructions', '').lower()
    section = recipe.get('Section', '')
    combined = f"{name} {ingredients} {instructions}"

    matched_categories = set()

    for keywords, categories in CATEGORY_RULES:
        for keyword in keywords:
            # Use word boundary matching to avoid substring matches
            # e.g., "tart" shouldn't match "start", "hart", etc.
            pattern = r'\b' + re.escape(keyword) + r'\b'
            if re.search(pattern, combined):
                # Extract category names from the template like '[Breads, Crackers]'
                cat_list = categories[1:-1].split(', ')
                matched_categories.update(cat_list)
                break  # Move to next rule once matched

    # If no specific matches, use section-based defaults
    if not matched_categories:
        section_defaults = {
            'Soups, Salads, & Sides': ['Soups', 'Salads', 'Sides'],
            'Veggie Dishes': ['Vegetables', 'Vegetarian'],
            'Sweets': ['Desserts'],
            'Poultry Dishes': ['Poultry'],
            'Beef & Lamb Dishes': ['Beef', 'Lamb'],
            'Condiments & Ingredients': ['Condiments', 'Pantry'],
            'Appetizers & Dips': ['Appetizers', 'Dips'],
            'Pies, Tarts, and Cobblers': ['Desserts', 'Pies & Tarts'],
            'Pasta': ['Pasta'],
            'Breads and Crackers': ['Breads'],
            'Burgers & BBQ': ['Burgers', 'BBQ'],
            'Pork Dishes': ['Pork'],
            'Seafood Dishes': ['Seafood'],
            'Breakfast': ['Breakfast'],
            'Beverages': ['Beverages'],
            'Sandwiches': ['Sandwiches'],
            'Ice Cream': ['Desserts', 'Ice Cream'],
            'Pizza': ['Pizza'],
            'pasta': ['Pasta'],
            'Salads': ['Salads'],
        }
        matched_categories = set(section_defaults.get(section, ['Sides']))

    # Limit to most relevant categories (max 3)
    priority = ['Beef', 'Lamb', 'Poultry', 'Pork', 'Seafood', 'Vegetarian', 'Vegetables',
                'Pasta', 'Breads', 'Crackers', 'Pizza', 'Burgers', 'BBQ',
                'Appetizers', 'Dips', 'Soups', 'Salads', 'Sides',
                'Desserts', 'Cakes & Cupcakes', 'Cookies', 'Pies & Tarts', 'Ice Cream',
                'Breakfast', 'Beverages', 'Sandwiches', 'Condiments', 'Pantry']

    result = []
    for cat in priority:
        if cat in matched_categories:
            result.append(cat)
            if len(result) >= 3:
                break

    return f"[{', '.join(result)}]"

def parse_saffron_recipe(content: str) -> dict:
    """Parse a saffron recipe text file into a dictionary."""
    lines = content.strip().split('\n')
    recipe = {}
    current_section = None
    section_content = []  # For Ingredients/Instructions
    inline_content = None  # For Description and similar single-line-that-can-span

    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Field line (no leading whitespace)
        if line and not line[0].isspace():
            # Save previous section
            if current_section:
                if current_section in ("Ingredients", "Instructions"):
                    if section_content:
                        recipe[current_section] = '\n'.join(section_content)
                elif inline_content is not None:
                    if section_content:
                        recipe[current_section] = inline_content + '\n' + '\n'.join(section_content)
                    else:
                        recipe[current_section] = inline_content

            # Parse this field
            colon_idx = line.find(':')
            if colon_idx > 0:
                field_name = line[:colon_idx].strip()
                field_value = line[colon_idx + 1:].strip()

                if field_name in ("Ingredients", "Instructions"):
                    current_section = field_name
                    section_content = [field_value] if field_value else []
                    inline_content = None
                else:
                    current_section = field_name
                    inline_content = field_value if field_value else ''
                    section_content = []
            else:
                # Continuation line (no colon, no leading whitespace)
                if current_section and current_section not in ("Ingredients", "Instructions"):
                    section_content.append(line)

        elif stripped:
            # Tab-indented continuation
            if current_section and current_section in ("Ingredients", "Instructions"):
                section_content.append(stripped)
        elif current_section and (inline_content or section_content):
            # Blank line within a multi-line field - preserve paragraph break
            section_content.append('')

        i += 1

    # Save last section
    if current_section:
        if current_section in ("Ingredients", "Instructions"):
            if section_content:
                recipe[current_section] = '\n'.join(section_content)
        elif inline_content is not None:
            if section_content:
                recipe[current_section] = inline_content + '\n' + '\n'.join(section_content)
            else:
                recipe[current_section] = inline_content

    return recipe


def extract_notes_from_instructions(instructions: str) -> tuple[str, Optional[str]]:
    """Extract notes section from instructions if present."""
    notes_pattern = re.compile(r'^\s*notes:\s*(.*?)$', re.IGNORECASE | re.MULTILINE)
    match = notes_pattern.search(instructions)

    if match:
        notes_content = match.group(1).strip()
        new_instructions = instructions[:match.start()].strip()

        if not notes_content:
            rest = instructions[match.end():]
            lines = rest.split('\n')
            note_lines = []
            for line in lines:
                stripped = line.strip()
                if stripped and (line.startswith('  ') or line.startswith('\t') or line.startswith('    ')):
                    note_lines.append(stripped)
                elif not stripped:
                    if note_lines:
                        break
                else:
                    break
            notes_content = '\n'.join(note_lines).strip() if note_lines else ''

        return new_instructions, notes_content if notes_content else None

    return instructions, None


def normalize_time(time_str: Optional[str]) -> Optional[str]:
    """Normalize time string to Paprika format."""
    if not time_str:
        return None

    time_str = time_str.lower().strip()

    if re.match(r'^\d+\s*(min|minutes|hour|hours|hr|hrs)$', time_str):
        return time_str

    hours_match = re.search(r'(\d+)\s*(hour|hours|hr|hrs)', time_str)
    mins_match = re.search(r'(\d+)\s*(minute|minutes|min|mins)', time_str)

    parts = []
    if hours_match:
        parts.append(f"{hours_match.group(1)} hour{'s' if hours_match.group(1) != '1' and not 'hr' in hours_match.group(2) else ''}")
    if mins_match:
        parts.append(f"{mins_match.group(1)} min")

    return ' '.join(parts) if parts else time_str


def generate_notes_summary(recipe: dict) -> Optional[str]:
    """Generate notes from source/original URL when no notes/description exists."""
    if recipe.get('Description'):
        return recipe['Description']

    source = recipe.get('Source', '')
    original_url = recipe.get('Original URL', '')

    if original_url:
        return f"Source: {source}\nOriginal: {original_url}"

    return None


def enforce_paragraph_spacing(text: str, field: str) -> str:
    """Enforce blank lines between paragraphs in directions/notes fields."""
    if not text or field not in ('directions', 'notes'):
        return text

    lines = text.split('\n')
    if len(lines) <= 2:
        return text

    result = [lines[0]] if lines else []

    for i in range(1, len(lines)):
        line = lines[i]
        stripped = line.strip()

        # Always preserve empty lines
        if not stripped:
            result.append(line)
            continue

        # Determine if this line starts a new paragraph/step
        is_new_paragraph = False

        # Step indicators that suggest a new paragraph
        step_prefixes = (
            'for the ', 'for ', 'to ', 'To ', 'First', 'First,', 'Second', 'Second,',
            'Next', 'Next,', 'Then', 'Then,', 'Finally', 'Finally,', 'Step ',
            '1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.',
            '•', '- ', '* ', '▸'
        )

        if any(stripped.lower().startswith(p.lower()) for p in step_prefixes):
            is_new_paragraph = True
        # Line starts with capital letter after a sentence-ending punctuation
        elif stripped and stripped[0].isupper() and i > 0:
            prev_stripped = lines[i-1].strip()
            if prev_stripped and prev_stripped[-1] in '.!?':
                is_new_paragraph = True

        if is_new_paragraph and result and result[-1].strip():
            result.append('')  # Add blank line before new paragraph

        result.append(line)

    return '\n'.join(result)


def convert_to_paprika(saffron_recipe: dict) -> dict:
    """Convert a saffron recipe dict to Paprika YAML format."""
    paprika = {}

    paprika['name'] = saffron_recipe.get('Title', 'Untitled Recipe')

    instructions = saffron_recipe.get('Instructions', '')
    ingredients = saffron_recipe.get('Ingredients', '')

    instructions, extracted_notes = extract_notes_from_instructions(instructions)

    # Enforce paragraph spacing in directions
    instructions = enforce_paragraph_spacing(instructions, 'directions')

    paprika['ingredients'] = ingredients
    paprika['directions'] = instructions

    if saffron_recipe.get('Source'):
        paprika['source'] = saffron_recipe['Source']

    if saffron_recipe.get('Original URL'):
        paprika['source_url'] = saffron_recipe['Original URL']

    if saffron_recipe.get('Yield'):
        paprika['servings'] = saffron_recipe['Yield']

    prep_time = saffron_recipe.get('Prep') or saffron_recipe.get('Total')
    cook_time = saffron_recipe.get('Cook')

    if prep_time:
        paprika['prep_time'] = normalize_time(prep_time)
    if cook_time:
        paprika['cook_time'] = normalize_time(cook_time)

    if saffron_recipe.get('Section'):
        paprika['categories'] = determine_categories(saffron_recipe)

    # Notes: use extracted notes, then Description, then generate from source/url
    notes = extracted_notes or saffron_recipe.get('Description')
    if not notes:
        notes = generate_notes_summary(saffron_recipe)

    if notes:
        # Enforce paragraph spacing in notes
        notes = enforce_paragraph_spacing(notes, 'notes')
        paprika['notes'] = notes

    return paprika


def needs_block_style(value: str) -> bool:
    """Check if a value should use block style (for multi-line or special content)."""
    if '\n' in value:
        return True
    if any(c in value for c in [':', '[', ']', '{', '}', '!', '&', '*', '|', '>', '"', "'"]):
        return True
    return False


def yaml_escape(value: str, force_block: bool = False) -> str:
    """Escape a string for YAML output."""
    if not value:
        return '""'

    # Replace tabs with spaces (tabs not allowed in YAML flow content)
    value = value.replace('\t', ' ')

    # Use block style for multi-line strings
    if force_block or (isinstance(value, str) and '\n' in value):
        if not value.endswith('\n'):
            value += '\n'
        # Indent each line and filter out problematic characters
        lines = value.split('\n')
        indented_lines = []
        for line in lines:
            # Remove non-printable characters but keep valid unicode
            cleaned_line = ''.join(c for c in line if c.isprintable() or c in '\n\t')
            if cleaned_line.strip() or True:  # Keep even empty lines for block style
                indented_lines.append(cleaned_line)
        indented = '\n'.join('  ' + line for line in indented_lines)
        return f'|\n{indented}'

    # Values starting with - need quoting to avoid being interpreted as list items
    if value.startswith('-'):
        escaped = value.replace('"', '\\"')
        return f'"{escaped}"'

    # Filter non-printable characters
    value = ''.join(c for c in value if c.isprintable() or c in '\t\n')

    # Simple single-line strings without special chars don't need quoting
    if not any(c in value for c in [':', '#', '[', ']', '{', '}', ',', '&', '*', '!', '|', '>', "'", '"', '%', '@', '`']) and not value.startswith(' ') and not value.endswith(' '):
        return value

    # Escape and quote
    escaped = value.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')
    return f'"{escaped}"'


def write_yaml_recipe(recipe: dict) -> str:
    """Write a single recipe as YAML with proper formatting."""
    lines = [f"  name: {yaml_escape(recipe.get('name', 'Untitled'))}"]

    block_fields = ['ingredients', 'directions', 'notes']
    simple_fields = ['source', 'source_url', 'servings', 'prep_time', 'cook_time',
                     'categories', 'nutritional_info', 'difficulty', 'rating', 'photo', 'on_favorites']

    for key, value in recipe.items():
        if key == 'name':
            continue

        if key == 'categories':
            # Categories should be output as YAML array: [Category1, Category2]
            lines.append(f"  {key}: {value}")
        elif key in block_fields:
            if value:
                if '\n' in value:
                    # Use block style - preserve blank lines
                    if not value.endswith('\n'):
                        value += '\n'
                    lines.append(f"  {key}: |")
                    for line in value.split('\n'):
                        if line:
                            lines.append(f"    {line}")
                        else:
                            lines.append("    ")
                else:
                    lines.append(f"  {key}: {yaml_escape(value)}")
        elif key in simple_fields:
            if value:
                lines.append(f"  {key}: {yaml_escape(value)}")

    return '\n'.join(lines)


def write_multi_recipe_yaml(recipes: list, path: Path):
    """Write multiple recipes as a single Paprika-compatible YAML file."""
    with open(path, 'w', encoding='utf-8') as f:
        f.write("---\n")
        for i, recipe in enumerate(recipes):
            recipe_yaml = write_yaml_recipe(recipe)
            f.write(f"- {recipe_yaml[2:]}\n")  # Remove leading "  " from first line
            if i < len(recipes) - 1:
                f.write("\n")


def sanitize_filename(name: str) -> str:
    """Convert recipe name to safe filename."""
    name = re.sub(r'[<>:"/\\|?*]', '', name)
    name = name.strip()
    return name[:100]


def convert_file(saffron_path: Path) -> Optional[dict]:
    """Convert a single saffron file to Paprika recipe dict."""
    try:
        content = saffron_path.read_text(encoding='utf-8')
        saffron_recipe = parse_saffron_recipe(content)
        paprika_recipe = convert_to_paprika(saffron_recipe)
        return paprika_recipe
    except Exception as e:
        print(f"Error converting {saffron_path.name}: {e}")
        import traceback
        traceback.print_exc()
        return None


def main():
    saffron_dir = Path(__file__).parent / "saffron_recipes"
    output_path = Path(__file__).parent / "paprika_recipes.yaml"

    if not saffron_dir.exists():
        print(f"Saffron recipes directory not found: {saffron_dir}")
        sys.exit(1)

    saffron_files = list(saffron_dir.glob("*.txt"))
    print(f"Found {len(saffron_files)} saffron recipes")

    recipes = []
    failed = 0

    for saffron_path in sorted(saffron_files):
        result = convert_file(saffron_path)
        if result:
            recipes.append(result)
            print(f"  Converted: {result.get('name', saffron_path.name)}")
        else:
            failed += 1

    print(f"\nWriting {len(recipes)} recipes to {output_path}...")
    write_multi_recipe_yaml(recipes, output_path)
    print(f"Conversion complete: {len(recipes)} succeeded, {failed} failed")


if __name__ == "__main__":
    main()
