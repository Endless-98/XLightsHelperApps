import xmltodict
import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox

def parse_xsq(file_path):
    with open(file_path, 'r') as f:
        xml_content = f.read()
    data = xmltodict.parse(xml_content)
    return data, xml_content

def extract_colors(data):
    color_palettes = data['xsequence'].get('ColorPalettes', {})
    colors = set()
    for palette in color_palettes.get('ColorPalette', []):
        if isinstance(palette, str):
            pairs = palette.split(',')
            for pair in pairs:
                if '=' in pair:
                    key, value = pair.split('=', 1)
                    if value.startswith('#'):
                        colors.add(value)
    return sorted(colors)

def replace_colors(xml_content, replacements):
    for old_color, new_color in replacements.items():
        xml_content = xml_content.replace(old_color, new_color)
    return xml_content

def main():
    root = tk.Tk()
    root.title("xLights Color Remapper")
    root.geometry("700x400")  # Increased width for button text

    # File selection
    input_file = filedialog.askopenfilename(title="Select .xsq File", filetypes=[("xLights Sequence", "*.xsq")])
    if not input_file:
        root.destroy()
        return

    data, xml_content = parse_xsq(input_file)
    original_colors = extract_colors(data)

    # Left side: Original colors with colored rectangles
    left_frame = tk.Frame(root)
    left_frame.pack(side=tk.LEFT, padx=10, pady=10, fill=tk.Y)
    tk.Label(left_frame, text="Original Colors").pack()
    original_scroll = tk.Scrollbar(left_frame)
    original_canvas = tk.Canvas(left_frame, yscrollcommand=original_scroll.set, width=200, height=300)
    original_scroll.pack(side=tk.RIGHT, fill=tk.Y)
    original_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    original_scroll.config(command=original_canvas.yview)
    original_inner = tk.Frame(original_canvas)
    original_canvas.create_window((0, 0), window=original_inner, anchor=tk.NW)

    for color in original_colors:
        frame = tk.Frame(original_inner)
        frame.pack(pady=2)
        color_rect = tk.Label(frame, bg=color, width=3, height=1)
        color_rect.pack(side=tk.LEFT, padx=2)
        tk.Label(frame, text=color).pack(side=tk.LEFT)

    original_inner.bind("<Configure>", lambda e: original_canvas.configure(scrollregion=original_canvas.bbox("all")))

    # Right side: Replacement color pickers
    right_frame = tk.Frame(root)
    right_frame.pack(side=tk.RIGHT, padx=10, pady=10, fill=tk.Y)
    tk.Label(right_frame, text="Replacement Colors").pack()
    replacement_scroll = tk.Scrollbar(right_frame)
    replacement_canvas = tk.Canvas(right_frame, yscrollcommand=replacement_scroll.set, width=200, height=300)
    replacement_scroll.pack(side=tk.RIGHT, fill=tk.Y)
    replacement_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    replacement_scroll.config(command=replacement_canvas.yview)
    replacement_inner = tk.Frame(replacement_canvas)
    replacement_canvas.create_window((0, 0), window=replacement_inner, anchor=tk.NW)

    replacements = {}
    replacement_labels = {}
    for color in original_colors:
        frame = tk.Frame(replacement_inner)
        frame.pack(pady=2)
        label = tk.Label(frame, text=color, bg=color, width=10)
        label.pack(side=tk.LEFT)
        replacement_labels[color] = label
        replacements[color] = color  # Initial replacement is the same

        def pick_replacement(c=color):
            new_color = colorchooser.askcolor(title=f"Replace {c}", initialcolor=c)[1]
            if new_color:
                replacements[c] = new_color
                replacement_labels[c].config(bg=new_color, text=new_color)

        btn = tk.Button(frame, text="Pick", command=pick_replacement)
        btn.pack(side=tk.LEFT)

    replacement_inner.bind("<Configure>", lambda e: replacement_canvas.configure(scrollregion=replacement_canvas.bbox("all")))

    # Button to write new file
    def write_new_file():
        new_xml = replace_colors(xml_content, replacements)
        output_file = filedialog.asksaveasfilename(title="Save Remapped .xsq", defaultextension=".xsq", filetypes=[("xLights Sequence", "*.xsq")])
        if output_file:
            with open(output_file, 'w') as f:
                f.write(new_xml)
            messagebox.showinfo("Success", f"Modified file saved to {output_file}")

    btn_save = tk.Button(root, text="Write New File with Replacements", command=write_new_file)
    btn_save.pack(pady=20)

    root.mainloop()

if __name__ == "__main__":
    main()