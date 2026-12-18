import json
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox

from case import d_close, d_open, finish, generateur, piege, teleport, wall, fan


MAP_DIRECTORY = Path(__file__).resolve().parent / "maps"
CELL_SIZE = 32
MAX_DIMENSION = 100

TILE_PALETTE = (
    ("Vide", " ", "#f8fafc"),
    ("Mur", wall[0], "#64748b"),
    ("Générateur", generateur[0], "#fb923c"),
    ("Sortie", finish[0], "#facc15"),
    ("Piège", piege[0], "#ef4444"),
    ("Porte fermée", d_close[0], "#92400e"),
    ("Porte ouverte", d_open[0], "#38bdf8"),
    ("Téléporteur", teleport[0], "#a855f7"),
)
TILE_CHARACTERS = {tile[1] for tile in TILE_PALETTE}


class MapEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("Éditeur de cartes — Lemmings")
        self.root.geometry("1100x720")
        self.root.minsize(800, 560)

        self.grid = [[" " for _ in range(20)] for _ in range(12)]
        self.current_path = None
        self.dirty = False
        self.undo_stack = []
        self.brush = tk.StringVar(value=" ")
        self.metadata_entries = {}
        self.palette_buttons = {}
        self.status = tk.StringVar()
        self.rows_var = tk.StringVar(value="12")
        self.columns_var = tk.StringVar(value="20")
        self.initial_map_id = self._next_map_id()

        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.root.bind_all("<Control-z>", self.undo)
        self.root.bind_all("<Control-Z>", self.undo)
        self._build_interface()
        self._draw_grid()
        self._update_undo_button()
        self._update_status()

    def _next_map_id(self):
        # Le prochain ID est calculé à partir de toutes les cartes déjà présentes.
        ids = []
        if MAP_DIRECTORY.exists():
            for path in MAP_DIRECTORY.glob("*.json"):
                try:
                    data = json.loads(path.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError) as error:
                    raise ValueError(
                        f"Impossible de lire l'ID de {path.name} : {error}"
                    ) from error
                map_id = data.get("id") if isinstance(data, dict) else None
                if type(map_id) is not int or map_id < 1:
                    raise ValueError(f"L'ID de {path.name} doit être un entier positif.")
                ids.append(map_id)
        return max(ids, default=0) + 1

    def _build_interface(self):
        toolbar = tk.Frame(self.root, bg="#1e293b", padx=10, pady=9)
        toolbar.pack(fill=tk.X)
        self._toolbar_button(toolbar, "Nouvelle carte", self.new_map)
        self._toolbar_button(toolbar, "Ouvrir", self.open_map)
        self._toolbar_button(toolbar, "Enregistrer", self.save_map)
        self._toolbar_button(
            toolbar,
            "Enregistrer sous…",
            lambda: self.save_map(save_as=True)
        )
        self.undo_button = self._toolbar_button(
            toolbar,
            "Annuler (Ctrl+Z)",
            self.undo
        )

        body = tk.Frame(self.root, bg="#e2e8f0")
        body.pack(fill=tk.BOTH, expand=True)

        sidebar = tk.Frame(body, bg="#f1f5f9", width=270, padx=14, pady=14)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="Propriétés de la carte",
            font=("Segoe UI", 13, "bold"),
            bg="#f1f5f9",
            fg="#0f172a"
        ).pack(anchor="w", pady=(0, 8))

        for key, label, value in (
            ("name", "Nom", "Nouvelle carte"),
            ("id", "ID unique (automatique)", str(self.initial_map_id)),
            ("objectif", "Objectif", "1"),
            ("min", "Minimum pour le score maximal", "1"),
            ("ag", "Compétences AG", "0"),
            ("bl", "Compétences BL", "0"),
            ("gp", "Compétences GP", "0"),
        ):
            self._metadata_field(sidebar, key, label, value)

        tk.Label(
            sidebar,
            text="Taille de la grille",
            font=("Segoe UI", 11, "bold"),
            bg="#f1f5f9",
            fg="#0f172a"
        ).pack(anchor="w", pady=(16, 5))

        dimensions = tk.Frame(sidebar, bg="#f1f5f9")
        dimensions.pack(fill=tk.X)
        tk.Label(dimensions, text="Lignes", bg="#f1f5f9").pack(side=tk.LEFT)
        tk.Spinbox(
            dimensions,
            from_=1,
            to=MAX_DIMENSION,
            textvariable=self.rows_var,
            width=5
        ).pack(side=tk.LEFT, padx=(4, 12))
        tk.Label(dimensions, text="Colonnes", bg="#f1f5f9").pack(side=tk.LEFT)
        tk.Spinbox(
            dimensions,
            from_=1,
            to=MAX_DIMENSION,
            textvariable=self.columns_var,
            width=5
        ).pack(side=tk.LEFT, padx=4)
        tk.Button(
            sidebar,
            text="Appliquer la taille",
            command=self.resize_grid,
            cursor="hand2"
        ).pack(fill=tk.X, pady=(7, 0))

        placeables = tk.Frame(body, bg="#f1f5f9", width=190, padx=12, pady=14)
        placeables.pack(side=tk.RIGHT, fill=tk.Y)
        placeables.pack_propagate(False)
        tk.Label(
            placeables,
            text="Tiles à placer",
            font=("Segoe UI", 11, "bold"),
            bg="#f1f5f9",
            fg="#0f172a"
        ).pack(anchor="w", pady=(0, 8))

        for name, character, color in TILE_PALETTE:
            button = tk.Button(
                placeables,
                text=f"{character if character.strip() else '□'}  {name}",
                command=lambda tile=character: self.select_brush(tile),
                anchor="center",
                bg=color,
                fg="#0f172a",
                activebackground=color,
                relief=tk.RAISED,
                bd=2,
                padx=6,
                pady=7,
                cursor="hand2"
            )
            button.pack(fill=tk.X, pady=4)
            self.palette_buttons[character] = button
        self._update_palette()

        tk.Label(
            placeables,
            text="Clic ou glisser-déposer sur la grille.\n\nDépart : générateur G.",
            font=("Segoe UI", 9),
            bg="#f1f5f9",
            fg="#475569",
            wraplength=160,
            justify=tk.LEFT
        ).pack(anchor="w", pady=(10, 0))

        canvas_frame = tk.Frame(body, bg="#cbd5e1")
        canvas_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        canvas_frame.rowconfigure(0, weight=1)
        canvas_frame.columnconfigure(0, weight=1)

        self.canvas = tk.Canvas(
            canvas_frame,
            bg="#cbd5e1",
            highlightthickness=0
        )
        horizontal_scroll = tk.Scrollbar(
            canvas_frame,
            orient=tk.HORIZONTAL,
            command=self.canvas.xview
        )
        vertical_scroll = tk.Scrollbar(
            canvas_frame,
            orient=tk.VERTICAL,
            command=self.canvas.yview
        )
        self.canvas.configure(
            xscrollcommand=horizontal_scroll.set,
            yscrollcommand=vertical_scroll.set
        )
        self.canvas.grid(row=0, column=0, sticky="nsew")
        vertical_scroll.grid(row=0, column=1, sticky="ns")
        horizontal_scroll.grid(row=1, column=0, sticky="ew")
        self.canvas.bind("<Button-1>", self.paint_cell)
        self.canvas.bind("<B1-Motion>", self.paint_cell)

        status_bar = tk.Label(
            self.root,
            textvariable=self.status,
            anchor="w",
            bg="#e2e8f0",
            fg="#334155",
            padx=10,
            pady=5
        )
        status_bar.pack(fill=tk.X)

    def _toolbar_button(self, parent, text, command):
        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg="#334155",
            fg="white",
            activebackground="#475569",
            activeforeground="white",
            relief=tk.FLAT,
            bd=0,
            padx=12,
            pady=7,
            cursor="hand2"
        )
        button.pack(side=tk.LEFT, padx=4)
        return button

    def _metadata_field(self, parent, key, label, value):
        tk.Label(
            parent,
            text=label,
            bg="#f1f5f9",
            fg="#334155",
            anchor="w"
        ).pack(fill=tk.X, pady=(5, 2))
        entry = tk.Entry(
            parent,
            relief=tk.FLAT,
            bd=1
        )
        entry.insert(0, value)
        if key == "id":
            entry.configure(state=tk.DISABLED)
        entry.pack(fill=tk.X, ipady=4)
        entry.bind("<KeyRelease>", self._metadata_changed)
        self.metadata_entries[key] = entry

    def _metadata_changed(self, _event=None):
        self._set_dirty()

    def _set_dirty(self):
        self.dirty = True
        self._update_status()

    def _update_undo_button(self):
        self.undo_button.configure(
            state=tk.NORMAL if self.undo_stack else tk.DISABLED
        )

    def undo(self, _event=None):
        if self.undo_stack:
            changes = self.undo_stack.pop()
            for row, column, previous_character in reversed(changes):
                self.grid[row][column] = previous_character
            self._set_dirty()
            self._draw_grid()
            self._update_undo_button()
        return "break"

    def _clear_undo_history(self):
        self.undo_stack.clear()
        self._update_undo_button()

    def _update_status(self):
        filename = self.current_path.name if self.current_path else "Nouvelle carte"
        marker = " — modifications non enregistrées" if self.dirty else ""
        self.status.set(f"{filename}{marker}")
        self.root.title(f"Éditeur de cartes — {filename}{'*' if self.dirty else ''}")

    def _confirm_discard(self):
        if not self.dirty:
            return True
        return messagebox.askyesno(
            "Modifications non enregistrées",
            "Abandonner les modifications en cours ?",
            parent=self.root
        )

    def close(self):
        if self._confirm_discard():
            self.root.destroy()

    def _set_metadata(self, values):
        for key, value in values.items():
            entry = self.metadata_entries[key]
            if key == "id":
                entry.configure(state=tk.NORMAL)
            entry.delete(0, tk.END)
            entry.insert(0, str(value))
            if key == "id":
                entry.configure(state=tk.DISABLED)

    def _read_metadata(self):
        name = self.metadata_entries["name"].get().strip()
        if not name:
            raise ValueError("Le nom de la carte ne peut pas être vide.")

        def read_integer(key, label, minimum):
            try:
                value = int(self.metadata_entries[key].get())
            except ValueError as error:
                raise ValueError(f"« {label} » doit être un nombre entier.") from error
            if value < minimum:
                raise ValueError(f"« {label} » doit être supérieur ou égal à {minimum}.")
            return value

        return {
            "name": name,
            "id": read_integer("id", "ID unique", 1),
            "objectif": read_integer("objectif", "Objectif", 1),
            "min": read_integer("min", "Minimum pour le score maximal", 1),
            "val": {
                "ag": read_integer("ag", "Compétences AG", 0),
                "bl": read_integer("bl", "Compétences BL", 0),
                "gp": read_integer("gp", "Compétences GP", 0),
            }
        }

    def _read_dimensions(self):
        try:
            rows = int(self.rows_var.get())
            columns = int(self.columns_var.get())
        except ValueError as error:
            raise ValueError("La taille doit être indiquée avec des nombres entiers.") from error
        if not 1 <= rows <= MAX_DIMENSION or not 1 <= columns <= MAX_DIMENSION:
            raise ValueError(
                f"Les dimensions doivent être comprises entre 1 et {MAX_DIMENSION}."
            )
        return rows, columns

    def new_map(self):
        if not self._confirm_discard():
            return
        try:
            rows, columns = self._read_dimensions()
            map_id = self._next_map_id()
        except ValueError as error:
            messagebox.showerror("Nouvelle carte impossible", str(error), parent=self.root)
            return

        self.grid = [[" " for _ in range(columns)] for _ in range(rows)]
        self._clear_undo_history()
        self.current_path = None
        self._set_metadata({
            "name": "Nouvelle carte",
            "id": map_id,
            "objectif": 1,
            "min": 1,
            "ag": 0,
            "bl": 0,
            "gp": 0
        })
        self.dirty = False
        self._draw_grid()
        self._update_status()

    def resize_grid(self):
        try:
            rows, columns = self._read_dimensions()
        except ValueError as error:
            messagebox.showerror("Taille invalide", str(error), parent=self.root)
            return
        if not messagebox.askyesno(
            "Redimensionner",
            "La grille actuelle sera remplacée par une grille vide. Continuer ?",
            parent=self.root
        ):
            return

        self.grid = [[" " for _ in range(columns)] for _ in range(rows)]
        self._clear_undo_history()
        self._set_dirty()
        self._draw_grid()

    def select_brush(self, character):
        self.brush.set(character)
        self._update_palette()

    def _update_palette(self):
        for name, character, _color in TILE_PALETTE:
            self.palette_buttons[character].configure(
                relief=tk.SUNKEN if self.brush.get() == character else tk.RAISED
            )

    def paint_cell(self, event):
        column = int(self.canvas.canvasx(event.x) // CELL_SIZE)
        row = int(self.canvas.canvasy(event.y) // CELL_SIZE)
        if not (0 <= row < len(self.grid) and 0 <= column < len(self.grid[row])):
            return
        character = self.brush.get()
        if self.grid[row][column] == character:
            return
        changes = []
        if character == generateur[0]:
            # Placer un nouveau générateur le déplace, sans en créer un second.
            for old_row, cells in enumerate(self.grid):
                for old_column, old_character in enumerate(cells):
                    if old_character == generateur[0]:
                        changes.append((old_row, old_column, old_character))
                        self.grid[old_row][old_column] = " "
                        break
                if changes:
                    break
        changes.append((row, column, self.grid[row][column]))
        # Une action peut changer deux cases ; Ctrl+Z doit annuler les deux ensemble.
        self.undo_stack.append(changes)
        self.grid[row][column] = character
        self._set_dirty()
        self._update_undo_button()
        self._draw_grid()

    def _draw_grid(self):
        self.canvas.delete("all")
        colors = {character: color for _name, character, color in TILE_PALETTE}
        for row_index, row in enumerate(self.grid):
            for column_index, character in enumerate(row):
                x1 = column_index * CELL_SIZE
                y1 = row_index * CELL_SIZE
                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE
                self.canvas.create_rectangle(
                    x1,
                    y1,
                    x2,
                    y2,
                    fill=colors[character],
                    outline="#94a3b8"
                )
                if character != " ":
                    self.canvas.create_text(
                        x1 + CELL_SIZE // 2,
                        y1 + CELL_SIZE // 2,
                        text=character,
                        font=("Segoe UI Symbol", 16, "bold"),
                        fill="#0f172a"
                    )
        self.canvas.configure(
            scrollregion=(0, 0, len(self.grid[0]) * CELL_SIZE, len(self.grid) * CELL_SIZE)
        )

    def open_map(self):
        if not self._confirm_discard():
            return
        filename = filedialog.askopenfilename(
            parent=self.root,
            initialdir=MAP_DIRECTORY,
            title="Ouvrir une carte",
            filetypes=(("Cartes JSON", "*.json"), ("Tous les fichiers", "*.*"))
        )
        if not filename:
            return

        json_path = Path(filename).resolve()
        try:
            data = json.loads(json_path.read_text(encoding="utf-8"))
            map_name = data["map"]
            if not isinstance(map_name, str) or not map_name:
                raise ValueError("Le champ « map » doit désigner un fichier texte.")
            map_path = json_path.parent / map_name
            lines = map_path.read_text(encoding="utf-8").splitlines()
            if not lines:
                raise ValueError("La carte ne contient aucune ligne.")

            width = max(len(line) for line in lines)
            if len(lines) > MAX_DIMENSION or width > MAX_DIMENSION:
                raise ValueError(
                    f"La carte dépasse la taille maximale de {MAX_DIMENSION} × {MAX_DIMENSION}."
                )
            invalid_characters = {
                character
                for line in lines
                for character in line
                if character not in TILE_CHARACTERS
            }
            if invalid_characters:
                raise ValueError(
                    "Caractères de terrain inconnus : "
                    + ", ".join(sorted(invalid_characters))
                )
            generator_count = sum(
                line.count(generateur[0])
                for line in lines
            )
            if generator_count != 1:
                raise ValueError("Chaque carte doit contenir exactement un générateur (G).")

            val = data["val"]
            if not isinstance(val, dict):
                raise ValueError("Le champ « val » doit contenir les compétences.")
            values = {
                "name": data["name"],
                "id": data["id"],
                "objectif": data["objectif"],
                "min": data["min"],
                "ag": val["ag"],
                "bl": val["bl"],
                "gp": val["gp"]
            }
            if not isinstance(values["name"], str) or not values["name"].strip():
                raise ValueError("Le nom de la carte est invalide.")
            for key in ("id", "objectif", "min", "ag", "bl", "gp"):
                if type(values[key]) is not int:
                    raise ValueError(f"La valeur « {key} » doit être un nombre entier.")
            if values["id"] < 1 or values["objectif"] < 1 or values["min"] < 1:
                raise ValueError("L'ID, l'objectif et le minimum doivent être positifs.")
            if any(values[key] < 0 for key in ("ag", "bl", "gp")):
                raise ValueError("Le nombre de compétences ne peut pas être négatif.")
        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
            messagebox.showerror(
                "Impossible d'ouvrir la carte",
                str(error),
                parent=self.root
            )
            return

        self.grid = [list(line.ljust(width)) for line in lines]
        self._clear_undo_history()
        self.rows_var.set(str(len(self.grid)))
        self.columns_var.set(str(width))
        self._set_metadata(values)
        self.current_path = json_path
        self.dirty = False
        self._draw_grid()
        self._update_status()

    def _check_unique_id(self, map_id, target_path):
        target_path = target_path.resolve()
        if not MAP_DIRECTORY.exists():
            return
        for candidate in MAP_DIRECTORY.glob("*.json"):
            if candidate.resolve() == target_path:
                continue
            try:
                data = json.loads(candidate.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as error:
                raise ValueError(
                    f"Impossible de vérifier l'ID : {candidate.name} est illisible ({error})."
                ) from error
            if data.get("id") == map_id:
                raise ValueError(
                    f"L'ID {map_id} est déjà utilisé par {candidate.name}."
                )

    def save_map(self, save_as=False):
        try:
            metadata = self._read_metadata()
            if not self.grid or not any(finish[0] in row for row in self.grid):
                raise ValueError("Ajoute au moins une sortie (O) à la carte.")
            generator_count = sum(
                row.count(generateur[0])
                for row in self.grid
            )
            if generator_count != 1:
                raise ValueError("Chaque carte doit contenir exactement un générateur (G).")

            if save_as or self.current_path is None:
                filename = filedialog.asksaveasfilename(
                    parent=self.root,
                    initialdir=MAP_DIRECTORY,
                    initialfile=f"grotte_{metadata['id']}.json",
                    title="Enregistrer la carte",
                    defaultextension=".json",
                    filetypes=(("Cartes JSON", "*.json"),)
                )
                if not filename:
                    return
                json_path = Path(filename).with_suffix(".json").resolve()
                if self.current_path is None or json_path != self.current_path:
                    metadata["id"] = self._next_map_id()
            else:
                json_path = self.current_path

            self._check_unique_id(metadata["id"], json_path)
            text_path = json_path.with_suffix(".txt")
            metadata["map"] = text_path.name
            map_text = "\n".join("".join(row) for row in self.grid) + "\n"

            text_path.write_text(map_text, encoding="utf-8")
            json_path.write_text(
                json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8"
            )
        except (OSError, ValueError, TypeError) as error:
            messagebox.showerror(
                "Impossible d'enregistrer la carte",
                str(error),
                parent=self.root
            )
            return

        self.current_path = json_path
        self._set_metadata({"id": metadata["id"]})
        self.dirty = False
        self._update_status()


if __name__ == "__main__":
    fenetre = tk.Tk()
    MapEditor(fenetre)
    fenetre.mainloop()
