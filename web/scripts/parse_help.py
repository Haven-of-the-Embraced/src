import os
import re
import shutil

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
input_file = os.environ.get(
    "HELP_DAT_PATH",
    os.path.normpath(os.path.join(SCRIPT_DIR, "..", "..", "data", "help.dat")),
)
output_dir = os.environ.get(
    "PARSED_HELPS_DIR",
    os.path.normpath(os.path.join(SCRIPT_DIR, "..", "parsed_helps")),
)

color_map = {
    'r': '#aa0000', # dark red
    'g': '#00aa00', # dark green
    'y': '#aaaa00', # dark yellow
    'b': '#0000aa', # dark blue
    'm': '#aa00aa', # dark magenta
    'c': '#00aaaa', # dark cyan
    'w': '#aaaaaa', # gray/white
    'D': '#555555', # dark gray
    'R': '#ff5555', # bright red
    'G': '#55ff55', # bright green
    'Y': '#ffff55', # bright yellow
    'B': '#5f87d7', # cornflower
    'M': '#ff55ff', # bright magenta
    'C': '#55ffff', # bright cyan
    'W': '#ffffff', # bright white
    'v': '#af5fff', # 135 violet
    'V': '#d75fff', # 171 br violet
    'P': '#ff0087', # 198 pink
    'p': '#ffd787', # 222 peach
    'o': '#ff8700', # 208 orange
    'O': '#ffaf00', # 214 br orange
    'l': '#87ff00', # 118 lime
    'L': '#87ff87', # 120 br lime
    't': '#008787', # 30 teal
    'T': '#00d7d7', # 44 turquoise
    'a': '#0087ff', # 33 azure
    'A': '#87d7ff', # 117 sky
    'n': '#000087', # 18 navy
    'N': '#00005f', # 17 midnight
    'e': '#00af5f', # 35 emerald
    'E': '#00ff87', # 48 br emerald
    'f': '#005f00', # 22 forest
    'F': '#008700', # 28 fern
    's': '#b2b2b2', # 249 silver
    'S': '#8a8a8a', # 245 steel
    'I': '#5f5fd7', # 62 indigo
    'i': '#afffff', # 159 ice
    'j': '#00875f', # 29 jade
    'J': '#00d787', # 42 br jade
    'k': '#afaf5f', # 143 khaki
    'K': '#d7af00', # 178 gold
    'u': '#af5f00', # 130 rust
    'U': '#875f00', # 94 umber
    'q': '#ffffd7', # 230 quartz
    'Q': '#ffffaf', # 229 cream
    'h': '#d78700', # 172 honey
    'H': '#d7afff', # 183 lavender
    'd': '#d78787', # 174 dusty rose
    'z': '#d70000', # 160 crimson
    'Z': '#ff0000', # 196 scarlet
}

def parse_colors(text):
    # To handle Markdown properly with inline HTML spans, we need to ensure
    # spans don't cross block-level boundaries like double newlines if possible,
    # but for simple rendering, basic span wrapping works.
    
    # Split text into tokens: either a color code {x or regular text
    tokens = re.split(r'(\{([a-zA-Z*]))', text)
    
    result = []
    span_open = False
    
    i = 0
    while i < len(tokens):
        if i % 3 == 0:
            # Regular text
            if tokens[i]:
                result.append(tokens[i])
            i += 1
        else:
            # Color code
            full_match = tokens[i]
            code = tokens[i+1]
            
            if code == 'x' or code == 'X':
                if span_open:
                    result.append('</span>')
                    span_open = False
            elif code in color_map:
                if span_open:
                    result.append('</span>')
                result.append(f'<span style="color: {color_map[code]}">')
                span_open = True
            elif code == '*':
                # sometimes {* is used for blinking or special formats. MUDs differ.
                # User asked "stripped of {* color codes". We can just strip it.
                pass
            else:
                # Not a valid color code, just treat as text
                result.append(full_match)
                
            i += 2

    if span_open:
        result.append('</span>')
        
    # Replace markdown newlines properly so code blocks or pre-formatted text looks good.
    # We can wrap the whole body in a <pre> block for MUD help files to preserve ASCII art,
    # but markdown handles it okay if we use ``` or simply let markdown parse it.
    # A lot of MUD help files have strict spacing, so <pre> is actually perfect.
    
    return "".join(result)

# Clear out the existing parsed files
if os.path.exists(output_dir):
    shutil.rmtree(output_dir)
os.makedirs(output_dir, exist_ok=True)

with open(input_file, 'r', encoding='utf-8', errors='ignore') as f:
    content = f.read()

entries = content.split('\n~\n')

count = 0
for entry in entries:
    entry = entry.strip()
    if not entry:
        continue
    
    lines = entry.split('\n', 1)
    if len(lines) == 0:
        continue
        
    header = lines[0].strip()
    body = lines[1] if len(lines) > 1 else ""
    
    header_clean = header.rstrip('~').strip()
    
    parts = header_clean.split(' ', 1)
    if len(parts) < 2:
        continue
    
    level = parts[0]
    keywords = parts[1].strip()
    
    if keywords.startswith("'"):
        end_quote = keywords.find("'", 1)
        if end_quote != -1:
            filename_base = keywords[1:end_quote]
        else:
            filename_base = keywords[1:] # fallback
    else:
        filename_base = keywords.split(' ')[0]
        
    safe_filename = re.sub(r'[\\/*?:"<>|]', "", filename_base).strip()
    
    if not safe_filename:
        continue
        
    # Process body for colors
    colored_body = parse_colors(body)
    
    out_path = os.path.join(output_dir, f"{safe_filename}.md")
    with open(out_path, 'w', encoding='utf-8') as out_f:
        out_f.write(f"# {filename_base}\n\n")
        # Wrapping in <pre> to preserve MUD ASCII spacing and linebreaks
        out_f.write("<pre>\n")
        out_f.write(colored_body)
        out_f.write("\n</pre>\n")
    count += 1

print(f"Successfully parsed {count} help files with HTML coloring.")
