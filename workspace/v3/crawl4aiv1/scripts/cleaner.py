import re

def clean_content(content):
    """Clean and format content array"""
    if isinstance(content, str):
        # Remove extra quotes and brackets
        content = content.strip('[]"')
        # Split into list items
        items = [item.strip() for item in content.split('",')]
        # Remove empty items
        return [item for item in items if item]
    return content

def clean_file(input_path, output_path):
    with open(input_path, 'r', encoding='utf-8') as f:
        data = f.read()
    
    # Clean the markdown content
    data = re.sub(r'\n\s*\n', '\n', data)  # Remove extra newlines
    data = re.sub(r'\s{2,}', ' ', data)   # Reduce multiple spaces
    
    # If there are specific patterns to clean, adjust the regex here
    # For example, if items are bulleted, you can format them accordingly
    
    # Write cleaned output
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(data)

if __name__ == "__main__":
    input_path = "X:/Journeyman_Jobs/v3/crawl4ai/outputs/cleaned/cleaned_output.md"
    output_path = "X:/Journeyman_Jobs/v3/crawl4ai/outputs/cleaned/cleaner_output.md"
    clean_file(input_path, output_path)