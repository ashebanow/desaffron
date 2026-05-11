This folder is

The recipes to be converted are exported from mysaffronapp.com, and are stored in the saffron_recipes subfolder. The format is not documented, so the first step is to deduce and document the format in SAFFRON_EXPORT_FORMAT.md if that file doesn't already exist.

Each recipe should be converted to Paprika's single recipe yaml format in the paprika_recipes subfolder, using the format documented in PAPRIKA_RECIPE_FORMAT.md. if that file doesn't already exist, you should create it from the content at https://www.paprikaapp.com/help/mac/#importrecipes. If there is no 'notes' field or equivalent in the saffron recipe, create a summary of the content in the recipe describing the most important facts and history behing the original recipe, using both the recipe and the content located at the "Original URL" if non-blank.

Ideally the conversion should be done using a Python script and the uv package manager, but I'm open to a better technical solution if you have a better idea.

If you aren't sure how to convert a particular field, ask the user.
