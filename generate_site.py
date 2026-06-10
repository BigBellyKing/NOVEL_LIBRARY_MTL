import os
import re
import shutil
import markdown

INPUT_DIR = "novels"
OUTPUT_DIR = "docs"

CSS = """
:root {
    --bg-color: #f4f4f4;
    --container-bg: #fff;
    --text-color: #333;
    --heading-color: #2c3e50;
    --link-color: #3498db;
    --nav-border: #eee;
    --chapter-link-bg: #f9f9f9;
    --chapter-link-hover: #e9e9e9;
}

[data-theme="dark"] {
    --bg-color: #1a1a1a;
    --container-bg: #2d2d2d;
    --text-color: #e0e0e0;
    --heading-color: #ecf0f1;
    --link-color: #5dade2;
    --nav-border: #444;
    --chapter-link-bg: #3d3d3d;
    --chapter-link-hover: #4d4d4d;
}

body {
    font-family: 'Merriweather', Georgia, serif;
    line-height: 1.8;
    max-width: 800px;
    margin: 0 auto;
    padding: 20px;
    background-color: var(--bg-color);
    color: var(--text-color);
    transition: background-color 0.3s, color 0.3s;
}
.container {
    background-color: var(--container-bg);
    padding: 30px;
    border-radius: 8px;
    box-shadow: 0 2px 5px rgba(0,0,0,0.1);
    transition: background-color 0.3s;
}
h1, h2 {
    text-align: center;
    color: var(--heading-color);
    margin-bottom: 20px;
}
p {
    margin-bottom: 1.5em;
}
.nav {
    display: flex;
    justify-content: space-between;
    margin-top: 40px;
    padding-top: 20px;
    border-top: 1px solid var(--nav-border);
}
.nav a {
    text-decoration: none;
    color: var(--link-color);
    font-weight: bold;
}
.nav a:hover { text-decoration: underline; }
.chapter-list { list-style: none; padding: 0; }
.chapter-list li { margin-bottom: 10px; }
.chapter-list a {
    text-decoration: none;
    color: var(--text-color);
    display: block;
    padding: 10px;
    background: var(--chapter-link-bg);
    border-radius: 4px;
    transition: background 0.2s;
}
.chapter-list a:hover { background: var(--chapter-link-hover); }
.theme-toggle {
    position: fixed; top: 20px; right: 20px; padding: 10px;
    border-radius: 50%; background: var(--container-bg);
    border: 1px solid var(--nav-border); cursor: pointer;
    box-shadow: 0 2px 5px rgba(0,0,0,0.1); font-size: 1.2em; z-index: 100;
}
"""

JS_SCRIPT = """
<script>
    const toggleButton = document.getElementById('theme-toggle');
    const currentTheme = localStorage.getItem('theme');
    if (currentTheme) {
        document.documentElement.setAttribute('data-theme', currentTheme);
        toggleButton.textContent = currentTheme === 'dark' ? '☀️' : '🌙';
    }
    toggleButton.addEventListener('click', () => {
        let theme = document.documentElement.getAttribute('data-theme');
        if (theme === 'dark') {
            document.documentElement.setAttribute('data-theme', 'light');
            localStorage.setItem('theme', 'light');
            toggleButton.textContent = '🌙';
        } else {
            document.documentElement.setAttribute('data-theme', 'dark');
            localStorage.setItem('theme', 'dark');
            toggleButton.textContent = '☀️';
        }
    });
</script>
"""

def natural_sort_key(s):
    """Sorts strings containing numbers logically (e.g., 2 before 10)."""
    return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', s)]

def build_html_page(title, body_content, level=0):
    """Wraps content in standard HTML boilerplate. Level dictates CSS path depth."""
    css_path = "../" * level + "style.css"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <link rel="stylesheet" href="{css_path}">
</head>
<body>
    <button id="theme-toggle" class="theme-toggle">🌙</button>
    <div class="container">
        {body_content}
    </div>
    {JS_SCRIPT}
</body>
</html>"""

def generate_site():
    if not os.path.exists(INPUT_DIR):
        print(f"Creating '{INPUT_DIR}' directory. Put your novel folders here!")
        os.makedirs(INPUT_DIR)
        return

    # Reset output directory
    if os.path.exists(OUTPUT_DIR):
        shutil.rmtree(OUTPUT_DIR)
    os.makedirs(OUTPUT_DIR)

    # Write global CSS
    with open(os.path.join(OUTPUT_DIR, "style.css"), "w", encoding="utf-8") as f:
        f.write(CSS)

    novels = [d for d in os.listdir(INPUT_DIR) if os.path.isdir(os.path.join(INPUT_DIR, d))]
    
    if not novels:
        print(f"No novels found in '{INPUT_DIR}'. Add some folders with txt files.")
        return

    # 1. Build Main Library Index
    library_links = ""
    for novel in novels:
        library_links += f'<li><a href="{novel}/index.html">{novel}</a></li>\n'
    
    library_body = f"<h1>My Translated Novels</h1>\n<ul class='chapter-list'>\n{library_links}</ul>"
    with open(os.path.join(OUTPUT_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(build_html_page("Novel Library", library_body, level=0))

    # 2. Process Each Novel
    for novel in novels:
        print(f"Processing novel: {novel}")
        novel_in_dir = os.path.join(INPUT_DIR, novel)
        novel_out_dir = os.path.join(OUTPUT_DIR, novel)
        os.makedirs(novel_out_dir, exist_ok=True)

        # Get and sort chapter files naturally
        files = [f for f in os.listdir(novel_in_dir) if f.endswith(('.txt', '.md'))]
        files.sort(key=natural_sort_key)

        chapter_links = ""
        html_files = []

        # 3. Build Chapter Pages
        for i, filename in enumerate(files):
            chapter_name = os.path.splitext(filename)[0]
            html_filename = f"{chapter_name}.html"
            html_files.append(html_filename)
            
            chapter_links += f'<li><a href="{html_filename}">{chapter_name}</a></li>\n'

            with open(os.path.join(novel_in_dir, filename), "r", encoding="utf-8") as f:
                md_content = f.read()

            parsed_html = markdown.markdown(md_content)

            # Pagination links
            prev_link = f'<a href="{html_files[i-1]}">← Previous</a>' if i > 0 else '<span style="color:transparent">← Previous</span>'
            next_link = f'<a href="{chapter_name[:-1]}??" >Next →</a>' # Placeholder, fixed below
            
            body_content = f"""
            <div class="nav"><a href="index.html">← Table of Contents</a></div>
            <h1>{chapter_name}</h1>
            {parsed_html}
            <div class="nav">
                {prev_link}
                <a href="NEXT_PLACEHOLDER" id="next-{i}">Next →</a>
            </div>
            """
            
            with open(os.path.join(novel_out_dir, html_filename), "w", encoding="utf-8") as f:
                f.write(build_html_page(chapter_name, body_content, level=1))

        # Fix Next Links (Second Pass)
        for i, html_filename in enumerate(html_files):
            filepath = os.path.join(novel_out_dir, html_filename)
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            
            next_link = html_files[i+1] if i < len(html_files) - 1 else "#"
            next_display = f'<a href="{next_link}">Next →</a>' if next_link != "#" else '<span style="color:transparent">Next →</span>'
            
            content = content.replace(f'<a href="NEXT_PLACEHOLDER" id="next-{i}">Next →</a>', next_display)
            
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)

        # 4. Build Novel Index (TOC)
        toc_body = f"""
        <div class="nav"><a href="../index.html">← Back to Library</a></div>
        <h1>{novel}</h1>
        <ul class='chapter-list'>\n{chapter_links}</ul>
        """
        with open(os.path.join(novel_out_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(build_html_page(novel, toc_body, level=1))

    print(f"\nSite generated successfully in '{OUTPUT_DIR}'!")

if __name__ == "__main__":
    generate_site()