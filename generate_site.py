import os
import re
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

* {
    /* Ensures padding doesn't push elements off-screen on mobile */
    box-sizing: border-box; 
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
    /* Prevents horizontal scroll on mobile */
    overflow-x: hidden; 
}

.container {
    background-color: var(--container-bg);
    padding: 30px;
    border-radius: 8px;
    box-shadow: 0 2px 5px rgba(0,0,0,0.1);
    transition: background-color 0.3s;
    width: 100%;
}

h1, h2 {
    text-align: center;
    color: var(--heading-color);
    margin-bottom: 20px;
    /* Forces long, unbroken chapter titles to wrap to the next line */
    overflow-wrap: break-word;
    word-wrap: break-word;
    hyphens: auto;
    line-height: 1.3;
}

p { margin-bottom: 1.5em; }

/* Ensure images/videos in markdown don't break mobile layout */
img, video { max-width: 100%; height: auto; }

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
    overflow-wrap: break-word;
}
.chapter-list a:hover { background: var(--chapter-link-hover); }

.theme-toggle {
    position: fixed; top: 20px; right: 20px; padding: 10px;
    border-radius: 50%; background: var(--container-bg);
    border: 1px solid var(--nav-border); cursor: pointer;
    box-shadow: 0 2px 5px rgba(0,0,0,0.1); font-size: 1.2em; z-index: 100;
}

/* Mobile adjustments */
@media (max-width: 600px) {
    .container { padding: 15px; }
    h1 { font-size: 1.5rem; }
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
    """Wraps content in standard HTML boilerplate."""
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

    # Create output dir without wiping it
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Write global CSS unconditionally (so CSS updates apply immediately)
    with open(os.path.join(OUTPUT_DIR, "style.css"), "w", encoding="utf-8") as f:
        f.write(CSS)

    novels = [d for d in os.listdir(INPUT_DIR) if os.path.isdir(os.path.join(INPUT_DIR, d))]
    
    if not novels:
        print(f"No novels found in '{INPUT_DIR}'. Add some folders with txt files.")
        return

    # Always rebuild main index so new novels show up
    library_links = "".join([f'<li><a href="{novel}/index.html">{novel}</a></li>\n' for novel in novels])
    library_body = f"<h1>My Translated Novels</h1>\n<ul class='chapter-list'>\n{library_links}</ul>"
    with open(os.path.join(OUTPUT_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(build_html_page("Novel Library", library_body, level=0))

    # Process each novel
    for novel in novels:
        novel_in_dir = os.path.join(INPUT_DIR, novel)
        novel_out_dir = os.path.join(OUTPUT_DIR, novel)
        os.makedirs(novel_out_dir, exist_ok=True)

        files = [f for f in os.listdir(novel_in_dir) if f.endswith(('.txt', '.md'))]
        files.sort(key=natural_sort_key)
        
        # Pre-calculate output filenames so we know Next/Prev links instantly
        html_files = [f"{os.path.splitext(f)[0]}.html" for f in files]
        
        chapter_links = ""
        rebuild_flags = [False] * len(files)

        # First, determine exactly what needs rebuilding
        for i in range(len(files)):
            md_path = os.path.join(novel_in_dir, files[i])
            html_path = os.path.join(novel_out_dir, html_files[i])
            
            # Rebuild if HTML is missing, OR if the markdown was edited
            if not os.path.exists(html_path) or os.path.getmtime(md_path) > os.path.getmtime(html_path):
                rebuild_flags[i] = True
                # Crucial step: if this chapter is new, we MUST rebuild the PREVIOUS chapter
                # so its "Next ->" link gets updated.
                if i > 0:
                    rebuild_flags[i-1] = True

        rebuild_count = 0

        # Build Chapter Pages
        for i, filename in enumerate(files):
            chapter_name = os.path.splitext(filename)[0]
            html_filename = html_files[i]
            html_path = os.path.join(novel_out_dir, html_filename)
            
            # Always append to TOC links
            chapter_links += f'<li><a href="{html_filename}">{chapter_name}</a></li>\n'

            # Skip generation if file is cached and unchanged
            if not rebuild_flags[i]:
                continue
                
            rebuild_count += 1
            with open(os.path.join(novel_in_dir, filename), "r", encoding="utf-8") as f:
                md_content = f.read()

            parsed_html = markdown.markdown(md_content)

            # Assign exact links on the first pass
            prev_link = f'<a href="{html_files[i-1]}">← Previous</a>' if i > 0 else '<span style="color:transparent">← Previous</span>'
            next_link = f'<a href="{html_files[i+1]}">Next →</a>' if i < len(html_files) - 1 else '<span style="color:transparent">Next →</span>'
            
            body_content = f"""
            <div class="nav"><a href="index.html">← Table of Contents</a></div>
            <h1>{chapter_name}</h1>
            {parsed_html}
            <div class="nav">
                {prev_link}
                {next_link}
            </div>
            """
            
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(build_html_page(chapter_name, body_content, level=1))

        # Always rebuild the novel's Table of Contents to catch new links
        toc_body = f"""
        <div class="nav"><a href="../index.html">← Back to Library</a></div>
        <h1>{novel}</h1>
        <ul class='chapter-list'>\n{chapter_links}</ul>
        """
        with open(os.path.join(novel_out_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(build_html_page(novel, toc_body, level=1))

        if rebuild_count > 0:
            print(f"[{novel}] Built {rebuild_count} new/updated chapters.")
        else:
            print(f"[{novel}] Up to date.")

    print(f"\nSite generation complete in '{OUTPUT_DIR}'!")

if __name__ == "__main__":
    generate_site()