import os
import shutil
import tkinter as tk
from tkinter import filedialog, ttk, messagebox
from threading import Thread
import time
from PIL import Image, ImageTk
import webbrowser
import requests
from io import BytesIO
import tempfile


# -------------------------------
# Descompresor ELF KOF2002
# -------------------------------
def decompress2_elf(data: bytes) -> bytes:
    src = 0
    dst = bytearray()
    while src < len(data):
        code = data[src]
        length = code & 0x3F
        if (code & 0xC0) != 0xC0:
            dst.append(code)
            src += 1
            continue
        if length == 0:
            break
        if length == 1:
            if src + 1 >= len(data):
                break
            dst.append(data[src + 1])
            src += 2
            continue
        if src + 1 >= len(data):
            break
        offset = data[src + 1]
        src += 2
        ref = len(dst) - offset
        for i in range(length):
            if 0 <= ref + i < len(dst):
                dst.append(dst[ref + i])
            else:
                dst.append(0)
    return bytes(dst)


def set_progress_green():
    style.configure("TProgressbar", troughcolor='#1a1a2e', background='green')

def set_progress_red():
    style.configure("TProgressbar", troughcolor='#1a1a2e', background='red')

def simulate_failed_progress(message):
    set_progress_red()
    progress_var.set(0)
    root.update_idletasks()
    for i in range(101):
        progress_var.set(i)
        root.update_idletasks()
        time.sleep(0.005)
    status_label.config(text=message, foreground="red")


def extract_dat_blocks(dat_file, output_dir, progress_var, status_label):
    try:
        with open(dat_file, "rb") as f:
            data = f.read()
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        set_progress_green()
        block_count = 0
        pos = 0
        size = len(data)

        while pos < size:
            progress_var.set(int((pos / size) * 100))
            root.update_idletasks()
            if data[pos] & 0xC0 == 0xC0:
                block_start = pos
                while pos < size - 1:
                    if data[pos] == 0xC0 and data[pos + 1] == 0x00:
                        pos += 2
                        break
                    pos += 1
                block_data = data[block_start:pos]
                if len(block_data) < 4:
                    continue
                decomp = decompress2_elf(block_data)
                if len(decomp) > 0:
                    out_file = os.path.join(output_dir, f"file_{block_count}.bin")
                    with open(out_file, "wb") as f:
                        f.write(decomp)
                    block_count += 1
            else:
                pos += 1

        progress_var.set(100)
        status_label.config(text=f"Extraction complete: {block_count} blocks decompressed", foreground="green")
    except Exception as e:
        simulate_failed_progress(f"Error: {str(e)}")


def select_dat_file():
    file_path = filedialog.askopenfilename(title="Select .DAT file", filetypes=[("DAT files","*.dat")])
    if file_path and file_path.lower().endswith(".dat") and os.path.isfile(file_path):
        dat_entry.delete(0, tk.END)
        dat_entry.insert(0, file_path)
        set_progress_green()
        status_label.config(text="File selected", foreground="green")
    else:
        dat_entry.delete(0, tk.END)
        simulate_failed_progress("No file selected or invalid .DAT!")

def select_output_dir():
    dir_path = filedialog.askdirectory(title="Select output folder")
    if dir_path:
        output_entry.delete(0, tk.END)
        output_entry.insert(0, dir_path)
        set_progress_green()
        status_label.config(text="Output folder selected", foreground="green")
    else:
        simulate_failed_progress("No output folder selected!")

def start_extraction():
    dat_file = dat_entry.get()
    output_dir = output_entry.get()
    if not dat_file.lower().endswith(".dat") or not os.path.isfile(dat_file):
        simulate_failed_progress("Please select a valid .DAT file")
        return
    if not os.path.isdir(output_dir):
        simulate_failed_progress("Please select a valid output directory")
        return
    status_label.config(text="Extracting...", foreground="white")
    progress_var.set(0)
    Thread(target=extract_dat_blocks, args=(dat_file, output_dir, progress_var, status_label), daemon=True).start()

def delete_output_folder():
    output_dir = output_entry.get()
    if not os.path.isdir(output_dir):
        simulate_failed_progress("No valid output folder to delete!")
        return
    confirm = messagebox.askyesno("Confirm Deletion", f"Are you sure you want to delete:\n{output_dir}?")
    if confirm:
        try:
            shutil.rmtree(output_dir)
            progress_var.set(0)
            set_progress_green()
            status_label.config(text="Output folder deleted successfully", foreground="green")
            output_entry.delete(0, tk.END)
        except Exception as e:
            simulate_failed_progress(f"Error deleting folder: {str(e)}")


def open_discord_server():
    webbrowser.open("https://discord.gg/muctMgr4Dv")

    

def set_app_icon():
    try:
        icon_url = "https://www.creativeuncut.com/gallery-04/art/kof02-logo.jpg"
        response = requests.get(icon_url)
        icon_data = Image.open(BytesIO(response.content))
        icon_data = icon_data.resize((256, 256))  # tamaño icono
        icon_tk = ImageTk.PhotoImage(icon_data)
        root.iconphoto(True, icon_tk)
    except Exception as e:
        print(f"Error loading icon: {e}")


def show_about():
    about_win = tk.Toplevel(root)
    about_win.title("Acerca de - KOF 2002 Extractor Beta")
    about_win.geometry("600x700")
    about_win.configure(bg="#1a1a2e")

    try:
        img_url = "https://scontent.feze12-1.fna.fbcdn.net/v/t39.30808-6/470222341_122200822316210694_466107450875419134_n.jpg?_nc_cat=104&ccb=1-7&_nc_sid=833d8c&_nc_ohc=VafbB6QxGzEQ7kNvwGDwty9&_nc_oc=AdmbleL_vS1smD_vRLxyRTWx7MzE3IglAizwVouLQcDV38NBarSYqHBV0Fmg74vc42X_E4D0QwaZureU41wSAST6&_nc_zt=23&_nc_ht=scontent.feze12-1.fna&_nc_gid=0590O93Jzz5NiUxp7WVrSQ&oh=00_AfX4VGsYlbo_pHnccJlKS5h3ZcAzqNM7IGGr7Ukd0_a1BA&oe=68BB2BE1"
        response = requests.get(img_url)
        img_data = Image.open(BytesIO(response.content))
        img_data = img_data.resize((250, 350))
        img_tk = ImageTk.PhotoImage(img_data)
        img_label = tk.Label(about_win, image=img_tk, bg="#1a1a2e")
        img_label.image = img_tk
        img_label.pack(pady=10)
    except:
        tk.Label(about_win, text="Imagen no disponible", bg="#1a1a2e", fg="white").pack(pady=10)

    discord_label = tk.Label(about_win, text="Discord: lojefeconlojefe", fg="cyan", bg="#1a1a2e", font=("Arial", 12, "bold"))
    discord_label.pack(pady=5)

    def open_youtube(event=None):
        webbrowser.open("https://www.youtube.com/@phxtom1412")

    yt_label = tk.Label(about_win, text="Visit My YouTube channel", fg="blue", cursor="hand2", bg="#1a1a2e", font=("Arial", 12, "underline"))
    yt_label.pack(pady=5)
    yt_label.bind("<Button-1>", open_youtube)


    version_label = tk.Label(about_win, text="Version: Beta\nBased on ELF code of KOF 2002.\nRepacker coming soon!", fg="white", bg="#1a1a2e", font=("Arial", 12))
    version_label.pack(pady=10)




root = tk.Tk()
root.title("KOF 2002 DAT Extractor - Created by NocturnalRhys")
root.geometry("600x480")
root.configure(bg="#1a1a2e")
set_app_icon() 


menu_bar = tk.Menu(root)
menu_bar.add_command(label="Join our research server!", command=open_discord_server)
menu_bar.add_command(label="About", command=show_about)
root.config(menu=menu_bar)


style = ttk.Style(root)
style.theme_use("clam")
set_progress_green()


group = tk.LabelFrame(root, text="KOF 2002", bg="#1a1a2e", fg="white", font=("Arial", 14, "bold"), padx=10, pady=10)
group.pack(fill="both", expand=True, padx=20, pady=20)


tk.Label(group, text="Select DAT file:", bg="#1a1a2e", fg="white").grid(row=0, column=0, sticky="w", pady=5)
dat_entry = tk.Entry(group, width=50, bg="#121224", fg="white", insertbackground="white")
dat_entry.grid(row=0, column=1, pady=5, padx=5)
tk.Button(group, text="Browse", command=select_dat_file).grid(row=0, column=2, padx=5)

tk.Label(group, text="Output folder:", bg="#1a1a2e", fg="white").grid(row=1, column=0, sticky="w", pady=5)
output_entry = tk.Entry(group, width=50, bg="#121224", fg="white", insertbackground="white")
output_entry.grid(row=1, column=1, pady=5, padx=5)
tk.Button(group, text="Browse", command=select_output_dir).grid(row=1, column=2, padx=5)


tk.Button(group, text="Start Extraction", command=start_extraction, bg="#162447", fg="white", width=20).grid(row=2, column=1, pady=10)


tk.Button(group, text="Delete Output Folder", command=delete_output_folder, bg="#6c0a0a", fg="white", width=20).grid(row=3, column=1, pady=10)


progress_var = tk.IntVar()
progress_bar = ttk.Progressbar(group, orient="horizontal", length=400, mode="determinate", variable=progress_var, style="TProgressbar")
progress_bar.grid(row=4, column=0, columnspan=3, pady=10)


status_label = tk.Label(group, text="", bg="#1a1a2e", fg="white", font=("Arial", 10))
status_label.grid(row=5, column=0, columnspan=3, pady=10)


footer = tk.Label(root, text="Created By NocturnalRhys", bg="#1a1a2e", fg="white", font=("Arial", 10, "italic"))
footer.pack(side="bottom", pady=5)

root.mainloop()
