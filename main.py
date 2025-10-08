import cv2
import numpy as np
from tkinter import *
from tkinter import filedialog
from PIL import Image, ImageTk

# --- Global Variables ---
furniture_images = {}
placed_items = []
current_furniture = None
canvas_img = None
image_path = None

# --- Helper Functions ---
def load_furniture_images():
    global furniture_images
    items = ["chair", "table", "podium"]
    for item in items:
        img = cv2.imread(f"assets/{item}.png", cv2.IMREAD_UNCHANGED)
        furniture_images[item] = img

def upload_background():
    global canvas_img, image_path
    image_path = filedialog.askopenfilename(title="Select Classroom Image")
    if image_path:
        img = cv2.imread(image_path)
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        canvas_img = img
        update_display()

def select_furniture(item):
    global current_furniture
    current_furniture = item

def place_furniture(event):
    global placed_items
    if canvas_img is None or current_furniture is None:
        return
    x, y = event.x, event.y
    placed_items.append([current_furniture, x, y, 1.0])
    update_display()

def update_display():
    if canvas_img is None:
        return
    disp = canvas_img.copy()
    for item, x, y, scale in placed_items:
        overlay_furniture(disp, furniture_images[item], x, y, scale)
    imgtk = ImageTk.PhotoImage(Image.fromarray(disp))
    canvas.imgtk = imgtk
    canvas.create_image(0, 0, anchor='nw', image=imgtk)

def overlay_furniture(base, overlay, x, y, scale=1.0):
    h, w = int(overlay.shape[0] * scale), int(overlay.shape[1] * scale)
    resized = cv2.resize(overlay, (w, h))
    y1, y2 = y - h//2, y + h//2
    x1, x2 = x - w//2, x + w//2
    if y1 < 0 or x1 < 0 or y2 > base.shape[0] or x2 > base.shape[1]:
        return
    alpha = resized[:, :, 3] / 255.0
    for c in range(3):
        base[y1:y2, x1:x2, c] = alpha * resized[:, :, c] + (1 - alpha) * base[y1:y2, x1:x2, c]

def key_event(event):
    # Adjust scale of last item
    if not placed_items:
        return
    if event.char == '+':
        placed_items[-1][3] *= 1.1
    elif event.char == '-':
        placed_items[-1][3] /= 1.1
    update_display()

def save_layout():
    if canvas_img is None:
        return
    result = canvas_img.copy()
    for item, x, y, scale in placed_items:
        overlay_furniture(result, furniture_images[item], x, y, scale)
    save_path = filedialog.asksaveasfilename(defaultextension=".png")
    if save_path:
        cv2.imwrite(save_path, cv2.cvtColor(result, cv2.COLOR_RGB2BGR))
        print("Layout saved to:", save_path)

# --- GUI Setup ---
root = Tk()
root.title("AR Classroom Planner")
root.geometry("1000x700")

frame = Frame(root)
frame.pack(side=LEFT, fill=Y)

Button(frame, text="Upload Background", command=upload_background).pack(pady=5)
Button(frame, text="Chair", command=lambda: select_furniture("chair")).pack(pady=5)
Button(frame, text="Table", command=lambda: select_furniture("table")).pack(pady=5)
Button(frame, text="Podium", command=lambda: select_furniture("podium")).pack(pady=5)
Button(frame, text="Save Layout", command=save_layout).pack(pady=10)

canvas = Canvas(root, width=800, height=600, bg="gray")
canvas.pack(side=RIGHT)
canvas.bind("<Button-1>", place_furniture)
root.bind("<Key>", key_event)

load_furniture_images()
root.mainloop()
