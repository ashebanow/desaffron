# Paprika Recipe YAML Format

Paprika accepts single recipe YAML files with the following fields.

## Fields

| Field | Description |
|-------|-------------|
| `name` | Recipe name (required) |
| `servings` | Number of servings (e.g., "4 servings") |
| `source` | Recipe source/author |
| `source_url` | Original URL |
| `prep_time` | Prep time (e.g., "10 min") |
| `cook_time` | Cook time |
| `on_favorites` | "yes" or "no" |
| `categories` | Bracketed list: `[Dinner, Holiday]` |
| `nutritional_info` | Nutrition data |
| `difficulty` | Easy/Medium/Hard |
| `rating` | 0-5 stars |
| `notes` | Block text with `|` |
| `photo` | Base-64 encoded image |
| `ingredients` | Block text (required) |
| `directions` | Block text (required) |

## Example

```yaml
name: My Tasty Recipe
servings: 4-6 servings
source: Food Network
source_url: http://www.google.com
prep_time: 10 min
cook_time: 30 min
on_favorites: yes
categories: [Dinner, Holiday]
nutritional_info: 500 calories
difficulty: Easy
rating: 5
notes: |
  This is delicious!!!
photo: (base-64 encoded image)
ingredients: |
  1/2 lb meat
  1/2 lb vegetables
  salt
  pepper
directions: |
  Mix things together.
  Eat.
```

## Key Points

- **Order doesn't matter** - fields can appear in any sequence
- **Block text uses pipe (`|`)** after the colon for multi-line fields
- **UTF-8 encoding required**
- **Whitespace matters** - use consistent indentation
- Validate with an online YAML validator before importing
