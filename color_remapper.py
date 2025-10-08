import xmltodict
import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox

def parse_xsq(file_path):
    with open(file_path, 'r') as f:
        xml_content = f.read()
    data = xmltodict.parse(xml_content)
    return data, xml_content

def get_used_palettes(data):
    used_palettes = set()
    element_effects = data['xsequence'].get('ElementEffects', {})
    for element in element_effects.get('Element', []):
        effect_layers = element.get('EffectLayer')
        if effect_layers is not None:
            if isinstance(effect_layers, list):
                for layer in effect_layers:
                    if isinstance(layer, dict):
                        effects = layer.get('Effect', [])
                        for effect in effects:
                            if isinstance(effect, dict):
                                palette_index = effect.get('@palette')
                                if palette_index:
                                    try:
                                        used_palettes.add(int(palette_index))
                                    except ValueError:
                                        pass
            elif isinstance(effect_layers, dict):
                effects = effect_layers.get('Effect', [])
                for effect in effects:
                    if isinstance(effect, dict):
                        palette_index = effect.get('@palette')
                        if palette_index:
                            try:
                                used_palettes.add(int(palette_index))
                            except ValueError:
                                pass
    return used_palettes

def extract_colors(data):
    color_palettes = data['xsequence'].get('ColorPalettes', {})
    palette_list = color_palettes.get('ColorPalette', [])
    used_palettes = get_used_palettes(data)
    colors = set()
    for index in used_palettes:
        if 1 <= index <= len(palette_list):
            palette = palette_list[index - 1]
            if isinstance(palette, str):
                # Parse the palette string into a dict of key-value pairs
                palette_dict = {}
                pairs = palette.split(',')
                for pair in pairs:
                    if '=' in pair:
                        key, value = pair.split('=', 1)
                        palette_dict[key] = value
                # Extract active colors (where C_CHECKBOX_PaletteN=1)
                for n in range(1, 9):  # xLights palettes have up to 8 colors
                    checkbox_key = f'C_CHECKBOX_Palette{n}'
                    color_key = f'C_BUTTON_Palette{n}'
                    if palette_dict.get(checkbox_key) == '1' and color_key in palette_dict:
                        color_value = palette_dict[color_key]
                        if color_value.startswith('#'):
                            colors.add(color_value)
    return sorted(colors)

def replace_colors(xml_content, replacements):
    for old_color, new_color in replacements.items():
        xml_content = xml_content.replace(old_color, new_color)
    return xml_content

def is_valid_hex(color):
    if len(color) != 7 or not color.startswith('#'):
        return False
    try:
        int(color[1:], 16)
        return True
    except ValueError:
        return False

def get_text_color(bg_color):
    # Convert hex to RGB
    r = int(bg_color[1:3], 16)
    g = int(bg_color[3:5], 16)
    b = int(bg_color[5:7], 16)
    # Calculate luminance
    luminance = (0.299 * r + 0.587 * g + 0.114 * b)
    # Return white if dark, black if light
    return "#FFFFFF" if luminance < 128 else "#000000"

def main():
    root = tk.Tk()
    root.title("xLights Color Remapper")
    root.geometry("500x500")  # Increased height to 500 pixels

    # Initial file selection
    input_file_var = tk.StringVar(value="")
    data_var = None
    xml_content_var = None
    original_colors_var = []
    replacements = {}
    replacement_labels = {}
    replacement_entries = {}

    # Main frame: Combined list in a scrollable canvas
    main_frame = tk.Frame(root)
    main_frame.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
    tk.Label(main_frame, text="Color Mappings (Original -> Replacement)").pack()

    scroll = tk.Scrollbar(main_frame)
    canvas = tk.Canvas(main_frame, yscrollcommand=scroll.set, width=500, height=300)
    scroll.pack(side=tk.RIGHT, fill=tk.Y)
    canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    scroll.config(command=canvas.yview)
    inner = tk.Frame(canvas)
    canvas.create_window((0, 0), window=inner, anchor=tk.NW)

    def load_file():
        nonlocal data_var, xml_content_var, original_colors_var
        input_file = filedialog.askopenfilename(title="Select .xsq File", filetypes=[("xLights Sequence", "*.xsq")])
        if not input_file:
            return
        input_file_var.set(input_file)
        data_var, xml_content_var = parse_xsq(input_file)
        original_colors_var = extract_colors(data_var)

        # Clear existing canvas content
        for widget in inner.winfo_children():
            widget.destroy()

        # Repopulate the canvas
        replacements.clear()
        replacement_labels.clear()
        replacement_entries.clear()
        for color in original_colors_var:
            frame = tk.Frame(inner)
            frame.pack(pady=2, anchor=tk.W)

            # Original color with background and text contrast
            orig_label = tk.Label(frame, text=color, bg=color, fg=get_text_color(color), width=10)
            orig_label.pack(side=tk.LEFT, padx=5)

            # Arrow for mapping
            tk.Label(frame, text="->").pack(side=tk.LEFT, padx=5)

            # Replacement label (initially same as original)
            label = tk.Label(frame, text=color, bg=color, fg=get_text_color(color), width=10)
            label.pack(side=tk.LEFT, padx=5)
            replacement_labels[color] = label
            replacements[color] = color  # Initial replacement is the same

            # Editable hex entry
            entry = tk.Entry(frame, width=10)
            entry.insert(0, color)
            entry.pack(side=tk.LEFT, padx=2)
            replacement_entries[color] = entry

            def update_from_entry(c=color):
                new_color = replacement_entries[c].get().strip().upper()
                if is_valid_hex(new_color):
                    replacements[c] = new_color
                    text_color = get_text_color(new_color)
                    replacement_labels[c].config(bg=new_color, fg=text_color, text=new_color)
                else:
                    messagebox.showerror("Invalid Color", f"{new_color} is not a valid hex color (e.g., #FF0000)")

            entry.bind("<Return>", lambda e, c=color: update_from_entry(c))
            entry.bind("<FocusOut>", lambda e, c=color: update_from_entry(c))

            def paste_overwrite(event, c=color):
                entry = replacement_entries[c]
                try:
                    entry.delete("sel.first", "sel.last")
                except tk.TclError:
                    pass  # No selection
                entry.insert("insert", root.clipboard_get())
                return "break"  # Prevent default paste

            entry.bind("<Control-v>", lambda e, c=color: paste_overwrite(e, c))

            # Pick button
            def pick_replacement(c=color):
                new_color = colorchooser.askcolor(title=f"Replace {c}", initialcolor=c)[1]
                if new_color:
                    replacements[c] = new_color.upper()
                    text_color = get_text_color(new_color)
                    replacement_labels[c].config(bg=new_color, fg=text_color, text=new_color)
                    replacement_entries[c].delete(0, tk.END)
                    replacement_entries[c].insert(0, new_color)

            btn = tk.Button(frame, text="Pick", command=pick_replacement)
            btn.pack(side=tk.LEFT)

        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

    # Bottom buttons frame (initially with only Select File)
    button_frame = tk.Frame(root)
    button_frame.pack(pady=10)

    btn_select = tk.Button(button_frame, text="Select File", command=load_file, width=20, height=2)
    btn_select.pack(expand=True)

    def write_new_file():
        if not xml_content_var:
            messagebox.showerror("No File", "No file loaded.")
            return
        new_xml = replace_colors(xml_content_var, replacements)
        output_file = filedialog.asksaveasfilename(title="Save Remapped .xsq", defaultextension=".xsq", filetypes=[("xLights Sequence", "*.xsq")])
        if output_file:
            with open(output_file, 'w') as f:
                f.write(new_xml)
            messagebox.showinfo("Success", f"Modified file saved to {output_file}")

    btn_save = None
    def add_save_button():
        nonlocal btn_save
        if btn_save is None:
            btn_save = tk.Button(button_frame, text="Save Remapped File", command=write_new_file, width=25, height=2)
            btn_save.pack(side=tk.LEFT, padx=10)

    load_file()  # Initial load
    if data_var:  # If file loaded successfully, add Save button
        add_save_button()

    # Bind mouse wheel scrolling
    def on_mouse_wheel(event):
        canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    root.bind_all("<MouseWheel>", on_mouse_wheel)
    root.bind_all("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
    root.bind_all("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))

    root.mainloop()

if __name__ == "__main__":
    main()