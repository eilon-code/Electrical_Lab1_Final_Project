from pathlib import Path
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QComboBox, QLabel,
    QSpinBox, QMessageBox, QFileDialog, QInputDialog, QTabWidget, QSplitter,
)
from PySide6.QtGui import QAction, QActionGroup, QKeySequence, QColor
from PySide6.QtCore import Qt

from assets.asset_manager import AssetManager
from assets.gallery import valid_name
from assets.project import Project
from editor.bitmap_document import BitmapDocument
from editor.canvas import BitmapCanvas
from editor.color_palette import ColorPalette
from editor.compose_canvas import ComposeCanvas
from editor.document import Document
from editor.gallery_panel import GalleryList, NewAssetDialog
from editor.layer_panel import LayerPanel
from editor.mif_dialog import MifExportDialog
from editor.shortcuts import SHORTCUTS
from editor.tools import TOOLS, PENCIL, ERASER, FILL, LINE, RECT, RECT_FILLED
from exporters.bmp_exporter import export_bmp
from exporters.hex_exporter import export_hex
from exporters.image_exporter import export_image
from exporters.layer_exporter import export_layer_masks, export_asset_mask
from exporters.mask_package_exporter import export_mask_package
from exporters.mif_exporter import export_mif, export_mask_mif
from exporters.sv_exporter import export_brick_sv


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Brick Breaker Bitmap Editor")
        self.resize(1200, 760)
        self.manager = AssetManager()
        self.gallery = self.manager.gallery
        if self.gallery.errors:
            QMessageBox.warning(None, "Some gallery files could not be read", "\n".join(self.gallery.errors))
        self.project_path = self.manager.project_path
        try:
            project = self.manager.load_or_create_project()
        except Exception as exc:  # corrupt file: don't crash on startup
            QMessageBox.warning(None, "Could not open project", f"{exc}\nStarting a new brick project.")
            project = Project.new_brick(self.gallery)
        self.doc = Document(project)                     # part 2: composition
        self.asset_doc = BitmapDocument(self.gallery)    # part 1: one drawing
        self._mif_order, self._mif_checked, self._mif_pad = None, None, True   # remembered for the MIF dialog
        self.clipboard_bitmap = None                     # filled by Copy (either tab), used by Paste (editor only)
        self._scoped = {"editor": [], "composer": []}
        self._build_ui()
        self._build_menu()

        self.doc.structure_changed.connect(self._sync_composer)
        self.doc.active_changed.connect(self._sync_composer)
        self.asset_doc.structure_changed.connect(self._sync_editor)
        self.asset_doc.changed.connect(self._asset_edited)
        self.tabs.currentChanged.connect(self._update_scopes)
        self._update_scopes(self.tabs.currentIndex())
        self._sync_composer()
        self._sync_editor()
        names = self.gallery.names()
        if names:
            self.editor_gallery.select(names[0], notify=True)

    # ------------------------------------------------------------------ UI
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_editor_tab(), "1. Gallery editor")
        self.tabs.addTab(self._build_composer_tab(), "2. Composer")
        root.addWidget(self.tabs, 1)

        bottom = QHBoxLayout()
        save_btn = QPushButton("Save project")
        save_btn.clicked.connect(self.save_project)
        bottom.addWidget(save_btn)
        sv_btn = QPushButton("Export brick SystemVerilog")
        sv_btn.clicked.connect(self.export_sv)
        bottom.addWidget(sv_btn)
        bottom.addStretch()
        self.status = QLabel("Ready")
        bottom.addWidget(self.status)
        root.addLayout(bottom)

    def _build_editor_tab(self):
        tab = QWidget()
        row = QHBoxLayout(tab)

        left = QVBoxLayout()
        self.editor_gallery = GalleryList(self.gallery, "Gallery (gallery/ folder)")
        self.editor_gallery.asset_selected.connect(self._asset_picked)
        left.addWidget(self.editor_gallery, 1)
        btns = QHBoxLayout()
        for text, slot in (("New", self.new_asset), ("Duplicate", self.duplicate_asset),
                           ("Rename", self.rename_asset), ("Delete", self.delete_asset)):
            b = QPushButton(text)
            b.clicked.connect(slot)
            btns.addWidget(b)
        left.addLayout(btns)
        left_w = QWidget()
        left_w.setLayout(left)
        left_w.setFixedWidth(320)
        row.addWidget(left_w)

        right = QVBoxLayout()
        bar = QHBoxLayout()
        bar.addWidget(QLabel("Tool:"))
        self.tool_combo = QComboBox()
        self.tool_combo.addItems(TOOLS)
        self.tool_combo.currentTextChanged.connect(lambda t: self.asset_canvas.set_tool(t))
        bar.addWidget(self.tool_combo)
        self.asset_palette = ColorPalette()
        self.asset_palette.preview.setText("Default color")
        self.asset_palette.color_changed.connect(
            lambda c: self.asset_doc.set_default_color((c.red(), c.green(), c.blue())))
        bar.addWidget(self.asset_palette)
        bar.addWidget(QLabel("W:"))
        self.asset_w = QSpinBox()
        self.asset_w.setRange(1, 256)
        bar.addWidget(self.asset_w)
        bar.addWidget(QLabel("H:"))
        self.asset_h = QSpinBox()
        self.asset_h.setRange(1, 256)
        bar.addWidget(self.asset_h)
        rs = QPushButton("Resize")
        rs.clicked.connect(lambda: self.asset_doc.resize(self.asset_w.value(), self.asset_h.value()))
        bar.addWidget(rs)
        save = QPushButton("Save drawing")
        save.clicked.connect(self.save_asset)
        bar.addWidget(save)
        copy_b = QPushButton("Copy")
        copy_b.setToolTip("Copy the open drawing (Ctrl+C)")
        copy_b.clicked.connect(self.copy_open_drawing)
        bar.addWidget(copy_b)
        paste_b = QPushButton("Paste")
        paste_b.setToolTip("Paste the copied drawing onto the open one (Ctrl+V; Ctrl+Shift+V replaces)")
        paste_b.clicked.connect(lambda: self.paste_into_asset(replace=False))
        bar.addWidget(paste_b)
        bar.addStretch()
        right.addLayout(bar)
        right.addWidget(QLabel("Left mouse = draw, right mouse = erase.  The color is only the "
                               "default for new layers; the geometry is what is stored.  "
                               "Shortcuts: P E F L R / Shift+R select tools."))
        self.asset_canvas = BitmapCanvas(self.asset_doc)
        self.asset_canvas.cursor_moved.connect(self._cursor_moved)
        right.addWidget(self.asset_canvas, 1)
        row.addLayout(right, 1)
        return tab

    def _build_composer_tab(self):
        tab = QWidget()
        col = QVBoxLayout(tab)

        top = QHBoxLayout()
        top.addWidget(QLabel("Variant:"))
        self.variant_combo = QComboBox()
        self.variant_combo.currentTextChanged.connect(self._variant_picked)
        top.addWidget(self.variant_combo)
        for text, slot in (("Add", self.add_variant), ("Rename", self.rename_variant),
                           ("Delete", self.delete_variant)):
            b = QPushButton(text)
            b.clicked.connect(slot)
            top.addWidget(b)
        top.addSpacing(16)
        top.addWidget(QLabel("Canvas W:"))
        self.width_spin = QSpinBox()
        self.width_spin.setRange(1, 1024)
        top.addWidget(self.width_spin)
        top.addWidget(QLabel("H:"))
        self.height_spin = QSpinBox()
        self.height_spin.setRange(1, 1024)
        top.addWidget(self.height_spin)
        rs = QPushButton("Resize")
        rs.clicked.connect(lambda: self.doc.resize(self.width_spin.value(), self.height_spin.value()))
        top.addWidget(rs)
        top.addSpacing(16)
        self.layer_palette = ColorPalette()
        self.layer_palette.preview.setText("Layer color")
        self.layer_palette.color_changed.connect(
            lambda c: self.doc.set_layer_color(self.doc.active, (c.red(), c.green(), c.blue())))
        top.addWidget(self.layer_palette)
        top.addStretch()
        col.addLayout(top)

        mid = QHBoxLayout()
        self.compose_canvas = ComposeCanvas(self.doc)
        self.compose_canvas.cursor_moved.connect(self._cursor_moved)
        mid.addWidget(self.compose_canvas, 1)

        side = QSplitter(Qt.Vertical)
        gal = QWidget()
        gl = QVBoxLayout(gal)
        gl.setContentsMargins(0, 0, 0, 0)
        self.compose_gallery = GalleryList(self.gallery, "Gallery - double-click to add as a layer")
        self.compose_gallery.asset_activated.connect(self.doc.add_layer)
        gl.addWidget(self.compose_gallery, 1)
        add = QPushButton("Add selected drawing as layer")
        add.clicked.connect(self._add_selected_as_layer)
        gl.addWidget(add)
        side.addWidget(gal)
        self.layer_panel = LayerPanel(self.doc)
        self.layer_panel.copy_requested.connect(self.copy_layer_drawing)
        side.addWidget(self.layer_panel)
        side.setFixedWidth(300)
        mid.addWidget(side)
        col.addLayout(mid, 1)
        col.addWidget(QLabel("Drag on the canvas to move the active layer; click a pixel to select its layer; "
                             "arrow keys nudge it (Shift = 8 px)."))
        return tab

    def _build_menu(self):
        def act(menu, key, slot, checkable=False):
            text, keys, scope = SHORTCUTS[key]
            a = QAction(text, self)
            a.setShortcuts([QKeySequence(k) for k in keys])
            a.setCheckable(checkable)
            a.triggered.connect(lambda _checked=False, f=slot: f())
            menu.addAction(a)
            self.addAction(a)                      # keeps the shortcut alive even if the menu is hidden
            if scope in self._scoped:
                self._scoped[scope].append(a)
            return a

        def plain(menu, text, slot):
            a = QAction(text, self)
            a.triggered.connect(lambda _checked=False, f=slot: f())
            menu.addAction(a)

        file_menu = self.menuBar().addMenu("&File")
        act(file_menu, "new_drawing", self.new_asset)
        act(file_menu, "open_project", self.open_project)
        act(file_menu, "save_all", self.save_all)
        act(file_menu, "save_project_as", self.save_project_as)
        plain(file_menu, "Save drawing only", self.save_asset)
        plain(file_menu, "New brick project", self.new_brick_project)
        file_menu.addSeparator()
        act(file_menu, "quit", self.close)

        edit = self.menuBar().addMenu("&Edit")
        act(edit, "undo", lambda: self._current_doc().undo())
        act(edit, "redo", lambda: self._current_doc().redo())
        edit.addSeparator()
        act(edit, "copy", self.copy_current)
        act(edit, "paste", lambda: self.paste_current(replace=False))
        act(edit, "paste_replace", lambda: self.paste_current(replace=True))
        edit.addSeparator()
        act(edit, "duplicate", self.duplicate_current)
        act(edit, "rename", self.rename_current)

        tools = self.menuBar().addMenu("&Tools")
        group = QActionGroup(self)
        self._tool_actions = {}
        for key, tool in (("tool_pencil", PENCIL), ("tool_eraser", ERASER), ("tool_fill", FILL),
                          ("tool_line", LINE), ("tool_rect", RECT), ("tool_rect_filled", RECT_FILLED)):
            a = act(tools, key, lambda t=tool: self.tool_combo.setCurrentText(t), checkable=True)
            group.addAction(a)
            self._tool_actions[tool] = a
        self.tool_combo.currentTextChanged.connect(self._tool_changed)
        self._tool_changed(self.tool_combo.currentText())

        layer = self.menuBar().addMenu("&Layer")
        act(layer, "add_layer", self._add_selected_as_layer)
        act(layer, "delete_layer", self.doc.remove_layer)
        act(layer, "layer_up", lambda: self.doc.move_layer(+1))
        act(layer, "layer_down", lambda: self.doc.move_layer(-1))
        act(layer, "toggle_visible", self.toggle_layer_visible)
        act(layer, "new_variant", self.add_variant)

        view = self.menuBar().addMenu("&View")
        act(view, "tab_editor", lambda: self.tabs.setCurrentIndex(0))
        act(view, "tab_composer", lambda: self.tabs.setCurrentIndex(1))

        exp = self.menuBar().addMenu("E&xport")
        act(exp, "export_mif", self.export_mif_masks)
        act(exp, "export_masks", self.export_masks)
        act(exp, "export_sv", self.export_sv)
        plain(exp, "Layer masks + colors (.mem/.svh)...", self.export_layers)
        plain(exp, "Selected drawing as mask (.mem)...", self.export_asset)
        plain(exp, "Image of current variant (PNG)...", lambda: self.export_file("png"))
        plain(exp, "BMP...", lambda: self.export_file("bmp"))
        plain(exp, "RGB444 HEX (flattened)...", lambda: self.export_file("hex"))
        plain(exp, "RGB444 MIF (flattened)...", lambda: self.export_file("mif"))

    def _update_scopes(self, index):
        """Tool shortcuts only work on the editor tab, layer shortcuts only on the composer tab."""
        for a in self._scoped["editor"]:
            a.setEnabled(index == 0)
        for a in self._scoped["composer"]:
            a.setEnabled(index == 1)

    def _tool_changed(self, tool):
        if tool in self._tool_actions:
            self._tool_actions[tool].setChecked(True)

    def _current_doc(self):
        return self.asset_doc if self.tabs.currentIndex() == 0 else self.doc

    # ---- context-aware commands (same shortcut, depends on the tab) ----
    def duplicate_current(self):
        if self.tabs.currentIndex() == 0:
            self.duplicate_asset()
        else:
            self.doc.duplicate_layer()

    def rename_current(self):
        if self.tabs.currentIndex() == 0:
            self.rename_asset()
        else:
            self.layer_panel.rename_active()

    def toggle_layer_visible(self):
        layer = self.doc.active_layer
        if layer is not None:
            self.doc.set_layer_visible(self.doc.active, not layer.visible)

    def save_all(self):
        """Ctrl+S: the open drawing (if edited) and the project."""
        self.save_project()

    # ---- copy / paste: copy from either tab, paste only in the gallery editor ----
    def _copied(self, bitmap, label):
        self.clipboard_bitmap = bitmap.copy()
        self.status.setText(f"Copied '{label}' ({bitmap.width}x{bitmap.height}). "
                            f"Paste it in the Gallery editor (Ctrl+V).")

    def copy_open_drawing(self):
        asset = self.asset_doc.asset
        if asset is None:
            self.status.setText("Nothing to copy: open a drawing first")
            return
        self._copied(asset.bitmap, asset.name)

    def copy_layer_drawing(self):
        layer = self.doc.active_layer
        asset = self.gallery.get(layer.asset) if layer else None
        if asset is None:
            self.status.setText("Nothing to copy: select a layer with a drawing")
            return
        self._copied(asset.bitmap, asset.name)

    def copy_current(self):
        if self.tabs.currentIndex() == 0:
            self.copy_open_drawing()
        else:
            self.copy_layer_drawing()

    def paste_current(self, replace=False):
        if self.tabs.currentIndex() != 0:
            self.status.setText("Paste is only available in the Gallery editor (Ctrl+1)")
            return
        self.paste_into_asset(replace)

    def paste_into_asset(self, replace=False):
        if self.clipboard_bitmap is None:
            self.status.setText("Clipboard is empty: copy a drawing first (Ctrl+C)")
            return
        if self.asset_doc.asset is None:
            self.status.setText("Open a drawing in the gallery to paste onto")
            return
        if self.asset_doc.paste(self.clipboard_bitmap, replace=replace):
            self.status.setText("Pasted" + (" (replaced)" if replace else " onto the open drawing"))
        else:
            self.status.setText("Paste changed nothing")

    # ------------------------------------------------------------ syncing
    def _sync_composer(self):
        self.variant_combo.blockSignals(True)
        self.variant_combo.clear()
        self.variant_combo.addItems(list(self.doc.project.variants))
        self.variant_combo.setCurrentText(self.doc.variant)
        self.variant_combo.blockSignals(False)
        self.width_spin.setValue(self.doc.project.width)
        self.height_spin.setValue(self.doc.project.height)
        layer = self.doc.active_layer
        if layer is not None:
            self.layer_palette.set_color(QColor(*layer.color))
        self._idle_status()

    def _sync_editor(self):
        asset = self.asset_doc.asset
        for w in (self.asset_w, self.asset_h):
            w.blockSignals(True)
        if asset is not None:
            self.asset_w.setValue(asset.bitmap.width)
            self.asset_h.setValue(asset.bitmap.height)
            self.asset_palette.set_color(QColor(*asset.default_color))
        for w in (self.asset_w, self.asset_h):
            w.blockSignals(False)
        self._asset_edited()

    def _asset_edited(self):
        name = self.asset_doc.name
        if name:
            self.editor_gallery.update_thumb(name)
            self.compose_gallery.update_thumb(name)
            self.asset_palette.set_color(QColor(*self.asset_doc.asset.default_color))
        self.compose_canvas.update()
        self.setWindowTitle("Brick Breaker Bitmap Editor" +
                            (f" - {name}{' *' if self.asset_doc.dirty else ''}" if name else ""))

    def _idle_status(self):
        p = self.doc.project
        missing = p.missing_assets()
        extra = f"   MISSING drawings: {', '.join(missing)}" if missing else ""
        self.status.setText(f"Canvas {p.width} x {p.height}, {len(self.doc.layers)} layer(s){extra}")

    def _cursor_moved(self, x, y):
        if x < 0:
            self._idle_status()
        else:
            self.status.setText(f"x={x}  y={y}")

    # ------------------------------------------------- part 1: the gallery
    def _confirm_leave_asset(self) -> bool:
        """Offer to save unsaved edits of the open drawing. False = cancel."""
        if not self.asset_doc.dirty:
            return True
        r = QMessageBox.question(self, "Unsaved drawing", f"Save changes to '{self.asset_doc.name}'?",
                                 QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel)
        if r == QMessageBox.Cancel:
            return False
        if r == QMessageBox.Save:
            self.asset_doc.save()
        else:
            self.gallery.reload(self.asset_doc.name)
            self.asset_doc.dirty = False
        return True

    def _asset_picked(self, name):
        if name == self.asset_doc.name:
            return
        if not self._confirm_leave_asset():
            self.editor_gallery.select(self.asset_doc.name)
            return
        self.asset_doc.open(name)

    def new_asset(self):
        self.tabs.setCurrentIndex(0)
        dlg = NewAssetDialog(self, self.gallery.unique_name("new_drawing"))
        accepted = []
        dlg.accepted.connect(lambda: accepted.append(True))   # independent of exec()'s return type
        dlg.exec()
        if not accepted:
            return
        name, w, h = dlg.values()
        if not valid_name(name):
            QMessageBox.warning(self, "New drawing", "Use only letters, digits, space, '_' and '-'.")
            return
        if not self._confirm_leave_asset():
            return
        try:
            self.gallery.create(name, w, h)
        except ValueError as exc:
            QMessageBox.warning(self, "New drawing", str(exc))
            return
        self.editor_gallery.select(name)
        self.asset_doc.open(name)
        self.status.setText(f"Created '{name}' ({w}x{h})")

    def duplicate_asset(self):
        src = self.asset_doc.name
        if not src:
            return
        name, ok = QInputDialog.getText(self, "Duplicate drawing", "New name:",
                                        text=self.gallery.unique_name(src + "_copy"))
        if ok and name.strip():
            try:
                self.gallery.duplicate(src, name.strip())
            except ValueError as exc:
                QMessageBox.warning(self, "Duplicate", str(exc))

    def rename_asset(self):
        old = self.asset_doc.name
        if not old:
            return
        new, ok = QInputDialog.getText(self, "Rename drawing", "New name:", text=old)
        new = new.strip()
        if not ok or not new or new == old:
            return
        try:
            self.gallery.rename(old, new)
        except ValueError as exc:
            QMessageBox.warning(self, "Rename", str(exc))
            return
        self.asset_doc.name = new
        self.doc.rename_asset(old, new)          # compositions follow the new name
        self.editor_gallery.select(new)
        self._asset_edited()

    def delete_asset(self):
        name = self.asset_doc.name
        if not name:
            return
        used = " It is used by the current project - those layers will show as missing." \
            if self.doc.project.uses_asset(name) else ""
        if QMessageBox.question(self, "Delete drawing", f"Delete '{name}' from the gallery?{used}") != QMessageBox.Yes:
            return
        self.asset_doc.close()
        self.gallery.delete(name)
        self.doc.structure_changed.emit()
        self.doc.changed.emit()

    def save_asset(self):
        if self.asset_doc.name:
            self.asset_doc.save()
            self._asset_edited()
            self.status.setText(f"Saved drawing: {self.asset_doc.name}")

    # ---------------------------------------------- part 2: the composer
    def _add_selected_as_layer(self):
        name = self.compose_gallery.current_name()
        if name:
            self.doc.add_layer(name)
        else:
            self.status.setText("Select a drawing in the gallery first")

    def _variant_picked(self, name):
        if name:
            self.doc.set_variant(name)

    def add_variant(self):
        name, ok = QInputDialog.getText(self, "New variant", "Name (copies the current one):")
        name = name.strip()
        if ok and name:
            try:
                self.doc.add_variant(name)
            except ValueError as exc:
                QMessageBox.warning(self, "Cannot add variant", str(exc))

    def rename_variant(self):
        name, ok = QInputDialog.getText(self, "Rename variant", "Name:", text=self.doc.variant)
        if ok and name.strip():
            try:
                self.doc.rename_variant(name.strip())
            except ValueError as exc:
                QMessageBox.warning(self, "Cannot rename", str(exc))

    def delete_variant(self):
        if len(self.doc.project.variants) <= 1:
            QMessageBox.information(self, "Delete variant", "A project needs at least one variant.")
            return
        if QMessageBox.question(self, "Delete variant", f"Delete '{self.doc.variant}'?") == QMessageBox.Yes:
            self.doc.remove_variant()

    # ---------------------------------------------------- project files
    def new_brick_project(self):
        self.doc.set_project(Project.new_brick(self.gallery))
        self.project_path = self.manager.project_path

    def open_project(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open project", str(self.manager.compositions_dir),
                                              "Bitmap project (*.bbproj.json);;JSON (*.json)")
        if not path:
            return
        try:
            self.doc.set_project(self.manager.load_project(path))
            self.project_path = Path(path)
        except Exception as exc:
            QMessageBox.critical(self, "Open failed", str(exc))

    def save_project(self):
        try:
            self.doc.project.save(self.project_path)
            if self.asset_doc.dirty:
                self.asset_doc.save()
            self.status.setText(f"Saved: {Path(self.project_path).name}")
        except Exception as exc:
            QMessageBox.critical(self, "Save failed", str(exc))

    def save_project_as(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save project as", str(self.project_path),
                                              "Bitmap project (*.bbproj.json)")
        if path:
            self.project_path = Path(path)
            self.save_project()

    def closeEvent(self, event):
        if self._confirm_leave_asset():
            event.accept()
        else:
            event.ignore()

    # ------------------------------------------------------------ export
    def export_sv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export brick module",
                                              str(self.manager.output_dir / "brick_bitmap.sv"),
                                              "SystemVerilog (*.sv)")
        if not path:
            return
        try:
            export_brick_sv(self.doc.project, path)
            self.status.setText(f"Exported: {Path(path).name}")
        except Exception as exc:
            QMessageBox.critical(self, "Export failed", str(exc))

    def export_mif_masks(self):
        """Gallery drawings -> one boolean ROM (.mif): 1-bit words, HEX addresses, BIN data."""
        dlg = MifExportDialog(self.gallery, self._mif_order, self._mif_checked, self._mif_pad, self)
        accepted = []
        dlg.accepted.connect(lambda: accepted.append(True))   # independent of exec()'s return type
        dlg.exec()
        if not accepted:
            return
        names = dlg.selected()
        self._mif_order, self._mif_checked, self._mif_pad = dlg.order(), set(names), dlg.pad_pow2()
        stem = names[0] if len(names) == 1 else "masks"
        path, _ = QFileDialog.getSaveFileName(self, "Export mask ROM",
                                              str(self.manager.output_dir / f"{stem}.mif"),
                                              "Memory initialization file (*.mif)")
        if not path:
            return
        try:
            export_mask_mif([(n, self.gallery.get(n).bitmap) for n in names], path, self._mif_pad)
            self.status.setText(f"Exported {len(names)} drawing(s): {Path(path).name}")
        except Exception as exc:
            QMessageBox.critical(self, "Export failed", str(exc))

    def export_masks(self):
        """All gallery drawings as constants of one SystemVerilog package (used by BitmapMask)."""
        if self.asset_doc.dirty:
            self.asset_doc.save()                    # export what is on screen
        default = self.manager.root / "fpga" / "brick_masks_pkg.sv"
        path, _ = QFileDialog.getSaveFileName(self, "Export mask package", str(default),
                                              "SystemVerilog package (*.sv)")
        if not path:
            return
        try:
            export_mask_package(self.gallery, path)
            self.status.setText(f"Exported {len(self.gallery.names())} masks: {Path(path).name}")
        except Exception as exc:
            QMessageBox.critical(self, "Export failed", str(exc))

    def export_layers(self):
        folder = QFileDialog.getExistingDirectory(self, "Folder for layer masks", str(self.manager.output_dir))
        if not folder:
            return
        try:
            files = export_layer_masks(self.doc.project, self.doc.variant, folder)
            self.status.setText(f"Exported {len(files)} files")
        except Exception as exc:
            QMessageBox.critical(self, "Export failed", str(exc))

    def export_asset(self):
        asset = self.asset_doc.asset
        if asset is None:
            QMessageBox.information(self, "Export", "Open a drawing in the gallery editor first.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export drawing mask",
                                              str(self.manager.output_dir / f"{asset.name}.mem"),
                                              "Memory file (*.mem)")
        if path:
            export_asset_mask(asset, path)
            self.status.setText(f"Exported: {Path(path).name}")

    def export_file(self, kind):
        filters = {"png": "PNG image (*.png)", "bmp": "Bitmap image (*.bmp)",
                   "hex": "HEX memory file (*.hex)", "mif": "Memory initialization file (*.mif)"}
        path, _ = QFileDialog.getSaveFileName(
            self, "Export", str(self.manager.output_dir / f"{self.doc.variant}.{kind}"), filters[kind])
        if not path:
            return
        proj, variant = self.doc.project, self.doc.variant
        try:
            if kind == "png":
                export_image(proj, variant, path, scale=1)
            elif kind == "bmp":
                export_bmp(proj, variant, path, scale=1)
            elif kind == "hex":
                export_hex(proj, variant, path)
            else:
                export_mif(proj, variant, path)
            self.status.setText(f"Exported: {Path(path).name}")
        except Exception as exc:
            QMessageBox.critical(self, "Export failed", str(exc))
