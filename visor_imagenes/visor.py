import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, ImageOps, ImageEnhance
import os

class VisorImagenes:
    def __init__(self, root):
        self.root = root
        self.root.title("Visor de Imágenes Extendido")
        self.root.geometry("900x650")

        # Variables
        self.imagenes = []
        self.indice = 0
        self.imagen_actual = None
        self.imagen_original = None

        # --- Menú ---
        menubar = tk.Menu(root)
        root.config(menu=menubar)

        archivo_menu = tk.Menu(menubar, tearoff=0)
        archivo_menu.add_command(label="Abrir Directorio", command=self.abrir_directorio)
        archivo_menu.add_command(label="Guardar Imagen Editada", command=self.guardar_imagen)
        archivo_menu.add_separator()
        archivo_menu.add_command(label="Salir", command=root.quit)
        menubar.add_cascade(label="Archivo", menu=archivo_menu)

        efectos_menu = tk.Menu(menubar, tearoff=0)
        efectos_menu.add_command(label="Blanco y Negro", command=self.blanco_negro)
        efectos_menu.add_command(label="Sepia", command=self.sepia)
        efectos_menu.add_separator()
        efectos_menu.add_command(label="Rotar 90°", command=lambda: self.rotar(90))
        efectos_menu.add_command(label="Rotar 180°", command=lambda: self.rotar(180))
        efectos_menu.add_command(label="Rotar 270°", command=lambda: self.rotar(270))
        efectos_menu.add_separator()
        efectos_menu.add_command(label="Voltear Horizontal", command=self.voltear_horizontal)
        efectos_menu.add_command(label="Voltear Vertical", command=self.voltear_vertical)
        efectos_menu.add_separator()
        efectos_menu.add_command(label="Aumentar Brillo", command=lambda: self.ajustar_brillo(1.2))
        efectos_menu.add_command(label="Reducir Brillo", command=lambda: self.ajustar_brillo(0.8))
        efectos_menu.add_command(label="Aumentar Contraste", command=lambda: self.ajustar_contraste(1.2))
        efectos_menu.add_command(label="Reducir Contraste", command=lambda: self.ajustar_contraste(0.8))
        menubar.add_cascade(label="Efectos", menu=efectos_menu)

        # --- Área de visualización ---
        self.canvas = tk.Label(root, bg="black")
        self.canvas.pack(expand=True, fill="both")

        # --- Barra de botones ---
        frame_botones = tk.Frame(root)
        frame_botones.pack(side="bottom", fill="x")

        self.btn_anterior = tk.Button(frame_botones, text="⟨ Anterior", command=self.anterior)
        self.btn_anterior.pack(side="left", padx=5, pady=5)

        self.btn_siguiente = tk.Button(frame_botones, text="Siguiente ⟩", command=self.siguiente)
        self.btn_siguiente.pack(side="right", padx=5, pady=5)

        # --- Estado ---
        self.label_estado = tk.Label(root, text="Sin imágenes cargadas", anchor="center")
        self.label_estado.pack(side="bottom", fill="x")

        # --- Atajos de teclado ---
        root.bind("<Left>", lambda e: self.anterior())
        root.bind("<Right>", lambda e: self.siguiente())

    # --- Funciones principales ---
    def abrir_directorio(self):
        directorio = filedialog.askdirectory()
        if directorio:
            self.imagenes = [os.path.join(directorio, f) for f in os.listdir(directorio) 
                             if f.lower().endswith((".png", ".jpg", ".jpeg", ".gif"))]
            if not self.imagenes:
                messagebox.showwarning("Aviso", "No se encontraron imágenes en la carpeta.")
                return
            self.indice = 0
            self.mostrar_imagen()

    def mostrar_imagen(self):
        ruta = self.imagenes[self.indice]
        img = Image.open(ruta)
        self.imagen_original = img.copy()
        self.imagen_actual = img
        self.redibujar(img)
        self.label_estado.config(text=f"{os.path.basename(ruta)} ({self.indice+1}/{len(self.imagenes)})")

    def redibujar(self, img):
        w, h = self.root.winfo_width(), self.root.winfo_height() - 100
        img_resized = img.copy()
        img_resized.thumbnail((w, h))
        img_tk = ImageTk.PhotoImage(img_resized)
        self.canvas.config(image=img_tk)
        self.canvas.image = img_tk

    def anterior(self):
        if self.imagenes:
            self.indice = (self.indice - 1) % len(self.imagenes)
            self.mostrar_imagen()

    def siguiente(self):
        if self.imagenes:
            self.indice = (self.indice + 1) % len(self.imagenes)
            self.mostrar_imagen()

    def guardar_imagen(self):
        if self.imagen_actual:
            archivo = filedialog.asksaveasfilename(defaultextension=".png",
                                                   filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg"), ("Todos", "*.*")])
            if archivo:
                self.imagen_actual.save(archivo)
                messagebox.showinfo("Guardado", f"Imagen guardada en:\n{archivo}")

    # --- Efectos ---
    def blanco_negro(self):
        if self.imagen_actual:
            img = ImageOps.grayscale(self.imagen_actual)
            self.imagen_actual = img
            self.redibujar(img)

    def sepia(self):
        if self.imagen_actual:
            img = self.imagen_actual.convert("RGB")
            pixels = img.load()
            for y in range(img.size[1]):
                for x in range(img.size[0]):
                    r, g, b = img.getpixel((x, y))
                    tr = int(0.393 * r + 0.769 * g + 0.189 * b)
                    tg = int(0.349 * r + 0.686 * g + 0.168 * b)
                    tb = int(0.272 * r + 0.534 * g + 0.131 * b)
                    pixels[x, y] = (min(tr, 255), min(tg, 255), min(tb, 255))
            self.imagen_actual = img
            self.redibujar(img)

    def rotar(self, angulo):
        if self.imagen_actual:
            img = self.imagen_actual.rotate(angulo, expand=True)
            self.imagen_actual = img
            self.redibujar(img)

    def voltear_horizontal(self):
        if self.imagen_actual:
            img = self.imagen_actual.transpose(Image.FLIP_LEFT_RIGHT)
            self.imagen_actual = img
            self.redibujar(img)

    def voltear_vertical(self):
        if self.imagen_actual:
            img = self.imagen_actual.transpose(Image.FLIP_TOP_BOTTOM)
            self.imagen_actual = img
            self.redibujar(img)

    def ajustar_brillo(self, factor):
        if self.imagen_actual:
            enhancer = ImageEnhance.Brightness(self.imagen_actual)
            img = enhancer.enhance(factor)
            self.imagen_actual = img
            self.redibujar(img)

    def ajustar_contraste(self, factor):
        if self.imagen_actual:
            enhancer = ImageEnhance.Contrast(self.imagen_actual)
            img = enhancer.enhance(factor)
            self.imagen_actual = img
            self.redibujar(img)


if __name__ == "__main__":
    root = tk.Tk()
    app = VisorImagenes(root)
    root.mainloop()
