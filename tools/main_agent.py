import os
import shutil
import psutil
import time
import re
from datetime import timedelta
from colorama import Fore, Style, init

init(autoreset=True)

# ===========================
#   KONFIGURASI FOLDER
# ===========================
user_base = os.path.expanduser("~")
onedrive_base = os.path.join(user_base, "OneDrive")

ALIAS_MAP = {
    "downloads": ["downloads", "download", "unduhan", os.path.join(onedrive_base, "Downloads")],
    "documents": ["documents", "document", "dokumen", "docs", os.path.join(onedrive_base, "Documents")],
    "desktop": ["desktop", "layar depan", os.path.join(onedrive_base, "Desktop")],
}

# ===========================
#   HELPER: Logging
# ===========================
def thinking_log(msg):
    # KUNING (Thinking)
    print(Fore.YELLOW + f"[AI-VA Thinking]: {msg}")

def tool_log(msg):
    # CYAN (Output Jawaban)
    print(Fore.CYAN + f"[AI-VA Output]: {msg}" + Style.RESET_ALL)

def find_folder_path(folder_name):
    fname = folder_name.lower().strip()
    possible_paths = ALIAS_MAP.get(fname, [])
    for path in possible_paths:
        if os.path.isabs(path) and os.path.isdir(path): return path
    direct_path = os.path.join(user_base, fname)
    if os.path.isdir(direct_path): return direct_path
    return None

# ===========================
#   TOOL 1: PDF Organizer
# ===========================
def organize_pdfs(folder_name):
    target_dir = find_folder_path(folder_name)
    if not target_dir: return False, f"Folder '{folder_name}' tidak ditemukan."

    dest_dir = os.path.join(target_dir, "PDF_Organized")
    if not os.path.exists(dest_dir): os.makedirs(dest_dir)

    moved, errors = 0, 0
    try:
        files = os.listdir(target_dir)
        for filename in files:
            if filename.lower().endswith(".pdf"):
                try:
                    shutil.move(os.path.join(target_dir, filename), os.path.join(dest_dir, filename))
                    moved += 1
                except: errors += 1
        return True, f"✅ Berhasil memindahkan {moved} file PDF ke 'PDF_Organized'."
    except Exception as e: return False, f"Error: {str(e)}"

# ===========================
#   TOOL 2: Shutdown Otomatis
# ===========================
def schedule_shutdown(command):
    nums = re.findall(r'\d+', command)
    if not nums: 
        return False, "Sebutkan waktunya. Contoh: 'Matikan dalam 1 jam'."
    
    val = int(nums[0])
    
    if "jam" in command or "hour" in command:
        sec = val * 3600
        unit = "Jam"
    elif "menit" in command or "minute" in command:
        sec = val * 60
        unit = "Menit"
    else:
        sec = val * 60
        unit = "Menit"

    os.system(f"shutdown /s /f /t {sec}")
    return True, f"⚠️ Shutdown otomatis dalam {val} {unit}."

# ===========================
#   TOOL 3: Uptime
# ===========================
def check_uptime():
    up = int(time.time() - psutil.boot_time())
    return True, f"Laptop sudah menyala selama: {str(timedelta(seconds=up))}"

# ===========================
#   AI BRAIN
# ===========================
def ai_process(user_input):
    text = user_input.lower()

    # --- Tool 1: File Mover ---
    if ("pindah" in text or "rapikan" in text) and "pdf" in text:
        folder = text.split("folder")[-1].strip().replace("?", "") if "folder" in text else "downloads"
        thinking_log(f"Menjalankan Organizer PDF di: {folder}")
        _, res = organize_pdfs(folder)
        tool_log(res)
        return

    # --- Tool 2: Shutdown ---
    if ("shutdown" in text or "matikan" in text) and "batal" not in text: 
        thinking_log("Mengatur jadwal Shutdown"); 
        tool_log(schedule_shutdown(text)[1]); 
        return
    
    if "batal" in text and ("shutdown" in text or "matikan" in text): 
        os.system("shutdown /a"); 
        tool_log("Shutdown dibatalkan."); 
        return

    # --- Tool 3: Uptime ---
    if "uptime" in text or "nyala" in text or "lama" in text: 
        thinking_log("Mengecek Waktu Nyala"); 
        tool_log(check_uptime()[1]); 
        return

    # Fallback
    print(Fore.CYAN + "Perintah tidak dikenal. Coba: 'Rapikan PDF', 'Matikan dalam 1 jam', atau 'Cek Uptime'." + Style.RESET_ALL)

# ===========================
#   MAIN LOOP
# ===========================
# MENGGUNAKAN WARNA MAGENTA (UNGU) UNTUK HEADER
print(Fore.MAGENTA + Style.BRIGHT + r"""
      _    ___      __     __ _    
     / \  |_ _|____ \ \   / // \   
    / _ \  | ||____| \ \ / // _ \  
   / ___ \ | |        \ V // ___ \ 
  /_/   \_\___|        \_//_/   \_\
""")

print(Fore.WHITE + "System Ready. (PDF Organizer | Shutdown | Uptime)")

while True:
    try:
        # User = Hijau
        user = input(Fore.GREEN + "\nAI-VA > " + Style.RESET_ALL)
        if user.lower() in ["exit", "keluar"]: 
            print(Fore.MAGENTA + "Shutting down..."); break
        ai_process(user)
    except KeyboardInterrupt: break