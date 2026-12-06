"""Every keyboard shortcut in one table (id -> menu text, keys, scope).

scope: "all"      active on both tabs
       "editor"   only on the Gallery editor tab
       "composer" only on the Composer tab
Two actions whose scopes can be active together must not share a key
(checked by the tests).
"""

SHORTCUTS = {
    # file
    "new_drawing":     ("New drawing...",                  ("Ctrl+N",), "all"),
    "save_all":        ("Save (drawing + project)",        ("Ctrl+S",), "all"),
    "save_project_as": ("Save project as...",              ("Ctrl+Shift+S",), "all"),
    "open_project":    ("Open project...",                 ("Ctrl+O",), "all"),
    "quit":            ("Quit",                            ("Ctrl+Q",), "all"),
    # edit
    "undo":            ("Undo",                            ("Ctrl+Z",), "all"),
    "redo":            ("Redo",                            ("Ctrl+Y", "Ctrl+Shift+Z"), "all"),
    "copy":            ("Copy drawing",                    ("Ctrl+C",), "all"),
    "paste":           ("Paste onto open drawing",         ("Ctrl+V",), "all"),
    "paste_replace":   ("Paste, replacing open drawing",   ("Ctrl+Shift+V",), "all"),
    "duplicate":       ("Duplicate drawing / layer",       ("Ctrl+D",), "all"),
    "rename":          ("Rename drawing / layer",          ("F2",), "all"),
    # view
    "tab_editor":      ("Gallery editor",                  ("Ctrl+1",), "all"),
    "tab_composer":    ("Composer",                        ("Ctrl+2",), "all"),
    # export
    "export_sv":       ("Brick SystemVerilog module (.sv)...", ("Ctrl+E",), "all"),
    "export_mif":      ("Mask ROM (.mif)...",              ("Ctrl+M",), "all"),
    "export_masks":    ("Mask package for FPGA (.sv)...",  ("Ctrl+Shift+E",), "all"),
    # tools (editor tab)
    "tool_pencil":      ("Pencil",      ("P",),       "editor"),
    "tool_eraser":      ("Eraser",      ("E",),       "editor"),
    "tool_fill":        ("Fill",        ("F",),       "editor"),
    "tool_line":        ("Line",        ("L",),       "editor"),
    "tool_rect":        ("Rectangle",   ("R",),       "editor"),
    "tool_rect_filled": ("Filled rect", ("Shift+R",), "editor"),
    # layers (composer tab)
    "add_layer":       ("Add selected drawing as layer",   ("Ctrl+L",), "composer"),
    "delete_layer":    ("Delete layer",                    ("Delete",), "composer"),
    "layer_up":        ("Move layer up",                   ("Ctrl+]",), "composer"),
    "layer_down":      ("Move layer down",                 ("Ctrl+[",), "composer"),
    "toggle_visible":  ("Show / hide layer",               ("Ctrl+H",), "composer"),
    "new_variant":     ("New variant...",                  ("Ctrl+Shift+N",), "composer"),
}

# Not menu actions: handled by the Composer canvas while it has focus.
CANVAS_KEYS = "Arrow keys: move active layer 1 px (Shift: 8 px)"
