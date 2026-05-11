# Saffron Recipe Export Format

Saffron exports recipes as plain text files (.txt) with field-based structure.

## Fields

| Field | Description |
|-------|-------------|
| `Title` | Recipe name |
| `Description` | Full recipe description/intro |
| `Source` | Author or contributor |
| `Original URL` | Link to original recipe |
| `Yield` | Number of servings/portions |
| `Prep` | Prep time (e.g., "15 minutes") |
| `Cook` | Cook time (e.g., "6 hours") |
| `Total` | Total time (when Prep/Cook not separate) |
| `Cookbook` | Source cookbook name |
| `Section` | Category/section in cookbook |
| `Image` | Image filename or path (often blank) |
| `Ingredients` | Tab-indented list, one ingredient per line |
| `Instructions` | Tab-indented list, one step per line |

## Example

```
Title: 5-Minute Hummus
Description: How do you improve on something that's already pretty beloved?...
Source: Krysten Chambrot
Original URL: https://cooking.nytimes.com/recipes/1019619-5-minute-hummus
Yield: 4 generous cups
Total: 5 minutes
Cookbook: Andrew's Cookbook
Section: Appetizers & Dips
Image:
Ingredients:
	1/4 garlic clove
	Juice of 1 lemon, about 1/4 cup
	1 (16-ounce) jar tahini
	1 tablespoon kosher salt
	1 teaspoon ground cumin
	1 to 1 1/2 cups ice water
	2 (15-ounce) cans chickpeas, drained and rinsed
Instructions:
	Drop the 1/4 garlic clove into a food processor...
```

## Notes

- Ingredients and Instructions use tab indentation
- Time fields may be `Prep`, `Cook`, `Total`, or combinations
- Fields are always at the start of a line (no leading whitespace)
