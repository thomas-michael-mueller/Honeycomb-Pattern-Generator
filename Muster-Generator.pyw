import math
import ezdxf
import tkinter as tk
from tkinter import filedialog, messagebox

def pointy_hex_points(s):
    """
    Erzeugt die 6 Eckpunkte eines 'pointy top' Hexagons (Seitenlänge s),
    zentriert um (0,0). Wir starten oben (Winkel 90°) und gehen CCW.
    """
    points = []
    for i in range(6):
        angle_deg = 90 + i*60
        angle_rad = math.radians(angle_deg)
        x = s * math.cos(angle_rad)
        y = s * math.sin(angle_rad)
        points.append((x, y))
    return points

def create_honeycomb_dxf(s, g, cols, rows, center_mode, filename):
    """
    Erzeugt ein 'pointy top' Honeycomb-Muster als DXF.
    
    :param s: Seitenlänge der Hexagone (mm).
    :param g: Abstand (mm) zwischen benachbarten Hex-Kanten.
              g=0 => keine Lücke, Hexagone berühren sich direkt.
    :param cols: Anzahl Spalten.
    :param rows: Anzahl Reihen.
    :param center_mode: 'global', 'polygon' oder 'none' für keine Markierung.
    :param filename: Name/Pfad der zu speichernden DXF-Datei.
    """

    # 1) Neues DXF-Dokument in mm
    doc = ezdxf.new(dxfversion='R2010')
    doc.header["$INSUNITS"] = 4  # 4 = Millimeter
    msp = doc.modelspace()

    # 2) Eckpunkte eines pointy-top Hexagons mit Seitenlänge s
    hex_pts_local = pointy_hex_points(s)

    # 3) Effektive Seitenlänge für die Positionierung => s_eff
    #    Dadurch entsteht der gewünschte Spalt g zwischen allen benachbarten Kanten.
    s_eff = s + g / math.sqrt(3)

    # 4) Anordnung in einem 'odd-r horizontal layout'
    #    Standardformeln (vgl. Red Blob Games: Hex Grids):
    #      x_center = sqrt(3) * (col + 0.5*(row%2)) * s_eff
    #      y_center = (3/2) * row * s_eff
    #    => Dies erzeugt ein typisches Wabenmuster, 
    #       mit Ecken nach oben (pointy top) und 
    #       Spalt g zwischen benachbarten Kanten.
    
    centers = []
    for row in range(rows):
        for col in range(cols):
            x_center = math.sqrt(3) * (col + 0.5*(row % 2)) * s_eff
            y_center = (3/2) * row * s_eff

            # Lokale Hex-Ecken aufs Zentrum verschieben
            hex_pts_world = [(x + x_center, y + y_center) for (x, y) in hex_pts_local]

            # Zeichnen als geschlossene Polylinie
            msp.add_lwpolyline(hex_pts_world + [hex_pts_world[0]], close=True)

            centers.append((x_center, y_center))

    # 5) Mittelpunkt markieren?
    if center_mode != "none" and centers:
        min_x = min(c[0] for c in centers)
        max_x = max(c[0] for c in centers)
        min_y = min(c[1] for c in centers)
        max_y = max(c[1] for c in centers)

        if center_mode == "global":
            mid_x = (min_x + max_x) / 2
            mid_y = (min_y + max_y) / 2
        else:  # Mittelpunkt des mittlersten Polygons
            global_mid_x = (min_x + max_x) / 2
            global_mid_y = (min_y + max_y) / 2
            mid_x, mid_y = min(
                centers,
                key=lambda c: (c[0] - global_mid_x) ** 2 + (c[1] - global_mid_y) ** 2,
            )

        plus_size = s / 4.0  # Größe des '+'
        msp.add_line((mid_x - plus_size, mid_y), (mid_x + plus_size, mid_y))
        msp.add_line((mid_x, mid_y - plus_size), (mid_x, mid_y + plus_size))

    # 6) DXF speichern
    doc.saveas(filename)
    print(f"DXF gespeichert: {filename}")

def save_file():
    filename = filedialog.asksaveasfilename(
        defaultextension=".dxf",
        filetypes=[("DXF files", "*.dxf")]
    )
    if filename:
        try:
            s_val = float(hex_size_entry.get())
            g_val = float(gap_entry.get())
            c_val = int(cols_entry.get())
            r_val = int(rows_entry.get())
            mark_center = center_mark_var.get()
            mode = center_mode_var.get() if mark_center else "none"

            create_honeycomb_dxf(s_val, g_val, c_val, r_val, mode, filename)
            messagebox.showinfo("Fertig", f"DXF wurde gespeichert: {filename}")
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Erzeugen der DXF:\n{e}")


def update_preview():
    try:
        s_val = float(hex_size_entry.get())
        g_val = float(gap_entry.get())
        c_val = int(cols_entry.get())
        r_val = int(rows_entry.get())
        mark_center = center_mark_var.get()
        mode = center_mode_var.get() if mark_center else "none"
    except Exception:
        return

    preview_canvas.delete("all")

    hex_pts_local = pointy_hex_points(s_val)
    s_eff = s_val + g_val / math.sqrt(3)

    centers = []
    polygons = []
    for row in range(r_val):
        for col in range(c_val):
            x_center = math.sqrt(3) * (col + 0.5 * (row % 2)) * s_eff
            y_center = (3 / 2) * row * s_eff
            hex_pts_world = [(x + x_center, y + y_center) for (x, y) in hex_pts_local]
            polygons.append(hex_pts_world)
            centers.append((x_center, y_center))

    if not polygons:
        return

    min_x = min(x for poly in polygons for (x, _) in poly)
    max_x = max(x for poly in polygons for (x, _) in poly)
    min_y = min(y for poly in polygons for (_, y) in poly)
    max_y = max(y for poly in polygons for (_, y) in poly)

    width = max_x - min_x
    height = max_y - min_y
    canvas_w = int(preview_canvas["width"])
    canvas_h = int(preview_canvas["height"])
    if width == 0 or height == 0:
        scale = 1
    else:
        scale = min((canvas_w - 20) / width, (canvas_h - 20) / height)

    offset_x = (canvas_w - width * scale) / 2 - min_x * scale
    offset_y = (canvas_h - height * scale) / 2 - min_y * scale

    for poly in polygons:
        coords = []
        for x, y in poly:
            coords.extend([x * scale + offset_x, y * scale + offset_y])
        preview_canvas.create_polygon(coords, outline="black", fill="")

    if mode != "none" and centers:
        if mode == "global":
            mid_x = (min_x + max_x) / 2
            mid_y = (min_y + max_y) / 2
        else:
            global_mid_x = (min_x + max_x) / 2
            global_mid_y = (min_y + max_y) / 2
            mid_x, mid_y = min(
                centers,
                key=lambda c: (c[0] - global_mid_x) ** 2 + (c[1] - global_mid_y) ** 2,
            )

        cx = mid_x * scale + offset_x
        cy = mid_y * scale + offset_y
        plus = (s_val / 4.0) * scale
        preview_canvas.create_line(cx - plus, cy, cx + plus, cy)
        preview_canvas.create_line(cx, cy - plus, cx, cy + plus)

# ---------------------------------------------------
# Einfaches tkinter-UI
# ---------------------------------------------------
root = tk.Tk()
root.title("Honeycomb DXF Generator (Pointy Top)")

tk.Label(root, text="Hexagon-Seitenlänge (mm):").grid(row=0, column=0, padx=5, pady=5, sticky="w")
hex_size_entry = tk.Entry(root)
hex_size_entry.grid(row=0, column=1, padx=5, pady=5)
hex_size_entry.insert(0, "10")

tk.Label(root, text="Spalt (mm) zwischen benachbarten Hex-Kanten:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
gap_entry = tk.Entry(root)
gap_entry.grid(row=1, column=1, padx=5, pady=5)
gap_entry.insert(0, "0")

tk.Label(root, text="Anzahl Spalten:").grid(row=2, column=0, padx=5, pady=5, sticky="w")
cols_entry = tk.Entry(root)
cols_entry.grid(row=2, column=1, padx=5, pady=5)
cols_entry.insert(0, "5")

tk.Label(root, text="Anzahl Reihen:").grid(row=3, column=0, padx=5, pady=5, sticky="w")
rows_entry = tk.Entry(root)
rows_entry.grid(row=3, column=1, padx=5, pady=5)
rows_entry.insert(0, "5")

center_mark_var = tk.BooleanVar()
tk.Checkbutton(root, text="Mittelpunkt markieren", variable=center_mark_var)\
    .grid(row=4, columnspan=2, padx=5, pady=5)

center_mode_var = tk.StringVar(value="global")
tk.Radiobutton(root, text="Global", variable=center_mode_var, value="global")\
    .grid(row=5, column=0, padx=5, pady=5, sticky="w")
tk.Radiobutton(root, text="Mittlerstes Hexagon", variable=center_mode_var, value="polygon")\
    .grid(row=5, column=1, padx=5, pady=5, sticky="w")

tk.Button(root, text="Vorschau aktualisieren", command=update_preview)\
    .grid(row=6, columnspan=2, padx=5, pady=5)

tk.Button(root, text="DXF speichern", command=save_file)\
    .grid(row=7, columnspan=2, padx=5, pady=10)

preview_canvas = tk.Canvas(root, width=400, height=400, bg="white")
preview_canvas.grid(row=0, column=2, rowspan=8, padx=10, pady=5)

root.mainloop()
