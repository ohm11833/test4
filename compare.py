import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import filedialog, messagebox
import PIL.Image
from google import genai
import pandas as pd
import json
import os

# --- Configuration ---
# ⚠️ ข้อควรระวัง: อย่าใส่ API Key ไว้ในโค้ดตรงๆ เวลาเผยแพร่ แนะนำให้ใช้ .env
API_KEY = "AIzaSyDBcgOEjNPhvAy6AKRLjPTo3uTST4tYye0"  
MODEL_NAME = "gemini-3.1-pro-preview" 

class ModernApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Document Analytics")
        self.root.geometry("1150x750")
        
        # 1. เปลี่ยน Theme เป็น 'litera' ให้ความรู้สึกคลีน ขอบมน สไตล์ iOS / Modern Web
        self.style = tb.Style(theme="litera") 
        
        # 2. ปรับแต่งฟอนต์พื้นฐานและตารางให้โปร่งขึ้น (สไตล์ Apple จะเน้นช่องว่าง)
        self.style.configure(".", font=("Helvetica Neue", 11))
        self.style.configure("Treeview", rowheight=40, font=("Helvetica Neue", 10)) # เพิ่มความสูงของแถว
        self.style.configure("Treeview.Heading", font=("Helvetica Neue", 11, "bold"))
        
        self.path1 = ""
        self.path2 = ""
        self.data_list = []

        self.setup_ui()

    def setup_ui(self):
        # --- Header Section ---
        # ใช้สีสว่างและฟอนต์เรียบหรู คล้าย Navigation Bar ของ iOS
        header_frame = tb.Frame(self.root, padding=(20, 15))
        header_frame.pack(fill=X)
        
        tb.Label(header_frame, text="􀤆 Document Analytics", 
                 font=("Helvetica Neue", 22, "bold"), 
                 foreground="#1c1c1e").pack(side=LEFT, padx=10)
                 
        tb.Label(header_frame, text="Powered by Gemini", 
                 font=("Helvetica Neue", 10), 
                 foreground="#8e8e93").pack(side=RIGHT, padx=10, pady=10)

        # เส้นคั่นบางๆ สไตล์ iOS
        tb.Separator(self.root, bootstyle="default").pack(fill=X, padx=20)

        # --- Main Layout ---
        main_container = tb.Frame(self.root, padding=20)
        main_container.pack(fill=BOTH, expand=True)

        # --- Sidebar (Control Panel) ---
        sidebar = tb.Frame(main_container, width=320)
        sidebar.pack(side=LEFT, fill=Y, padx=(0, 20))

        # สร้าง Card สำหรับอัปโหลดไฟล์
        self.create_file_card(sidebar, "📄 เอกสารหลัก (Alpha)", "lbl1", self.select_img1)
        self.create_file_card(sidebar, "📄 เอกสารเปรียบเทียบ (Beta)", "lbl2", self.select_img2)

        # ปุ่ม Action หลัก ใช้สีน้ำเงินคล้ายปุ่มหลักของ Apple
        self.run_btn = tb.Button(sidebar, text="􀊄 Start AI Analysis", 
                                 command=self.process, bootstyle="primary", width=25)
        self.run_btn.pack(pady=(30, 10), ipady=5) # เพิ่ม ipady ให้ปุ่มดูหนาขึ้น กดง่ายขึ้น

        # ปุ่ม Action รอง
        self.export_btn = tb.Button(sidebar, text="􀈿 Export to Excel", 
                                   command=self.export_excel, bootstyle="secondary-outline", state=DISABLED, width=25)
        self.export_btn.pack(pady=5, ipady=5)

        # --- Results Table ---
        # ห่อตารางด้วย Frame ที่ดูคล้าย Card
        table_container = tb.Frame(main_container)
        table_container.pack(side=RIGHT, fill=BOTH, expand=True)

        columns = ("item", "val1", "val2", "diff", "status")
        column_names = ("รายการ", "เอกสาร 1", "เอกสาร 2", "ส่วนต่าง", "สถานะ")
        
        self.tree = tb.Treeview(table_container, columns=columns, show="headings", bootstyle="primary")
        for col, name in zip(columns, column_names):
            self.tree.heading(col, text=name)
            # ปรับความกว้างคอลัมน์ให้สมดุล
            width = 250 if col == "item" else 120
            self.tree.column(col, anchor=CENTER, width=width)
        
        # Scrollbar ที่กลมกลืน
        scrollbar = tb.Scrollbar(table_container, orient=VERTICAL, command=self.tree.yview, bootstyle="round-light")
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.pack(side=RIGHT, fill=Y)

    def create_file_card(self, parent, title, label_attr, command):
        # ดีไซน์ Card ให้ดูคลีน ไม่มีกรอบหนา
        frame = tb.Frame(parent, padding=10)
        frame.pack(fill=X, pady=10)
        
        # หัวข้อ Card
        tb.Label(frame, text=title, font=("Helvetica Neue", 11, "bold"), foreground="#3a3a3c").pack(anchor=W, pady=(0, 10))
        
        # ปุ่มเลือกไฟล์สไตล์มินิมอล
        btn = tb.Button(frame, text="Browse Image...", command=command, bootstyle="light")
        btn.pack(fill=X, ipady=3)
        
        # ชื่อไฟล์
        lbl = tb.Label(frame, text="No file selected", font=("Helvetica Neue", 9), foreground="#8e8e93")
        lbl.pack(pady=(5, 0), anchor=W)
        setattr(self, label_attr, lbl)

    def select_img1(self):
        path = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.jpeg *.png")])
        if path:
            self.path1 = path
            self.lbl1.config(text=os.path.basename(path), foreground="#007aff") # ใช้สีฟ้า Apple เมื่อมีไฟล์

    def select_img2(self):
        path = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.jpeg *.png")])
        if path:
            self.path2 = path
            self.lbl2.config(text=os.path.basename(path), foreground="#007aff")

    def process(self):
        if not self.path1 or not self.path2:
            messagebox.showwarning("ข้อมูลไม่ครบ", "กรุณาเลือกรูปภาพให้ครบทั้ง 2 ใบ")
            return

        try:
            self.run_btn.config(text="􀊄 Processing...", state=DISABLED)
            self.root.update()

            target_size = (1024, 1024) 
            img1 = PIL.Image.open(self.path1).convert("RGB").resize(target_size, PIL.Image.LANCZOS)
            img2 = PIL.Image.open(self.path2).convert("RGB").resize(target_size, PIL.Image.LANCZOS)

            client = genai.Client(api_key=API_KEY)
            
            prompt = "Compare numeric data in these 2 images. Return JSON array only. Format: [{'item': 'ชื่อรายการ', 'val1': 100, 'val2': 90, 'diff': 10, 'status': 'ไม่ตรงกัน'}]"

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=[prompt, img1, img2],
                config={"response_mime_type": "application/json"}
            )

            self.data_list = json.loads(response.text)

            for row in self.tree.get_children(): self.tree.delete(row)

            for d in self.data_list:
                status_text = d.get('status', '-')
                tag = 'mismatch' if "ไม่" in str(status_text) else 'match'
                self.tree.insert("", END, values=(
                    d.get('item', '-'), d.get('val1', 0), d.get('val2', 0), d.get('diff', 0), status_text
                ), tags=(tag,))
            
            # ปรับสี Highlight ของตารางให้ดูซอฟต์ (Pastel) คล้าย UI สมัยใหม่
            self.tree.tag_configure('mismatch', background='#ffe5e5', foreground='#d32f2f') 
            self.tree.tag_configure('match', background='#e5f5ea', foreground='#2e7d32')    
            
            self.export_btn.config(state=NORMAL)
            messagebox.showinfo("สำเร็จ", "วิเคราะห์ข้อมูลเสร็จสิ้น!")

        except Exception as e:
            messagebox.showerror("Error", f"เกิดข้อผิดพลาด: {str(e)}")
        finally:
            self.run_btn.config(text="􀊄 Start AI Analysis", state=NORMAL)

    def export_excel(self):
        if not self.data_list: return
        save_path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel", "*.xlsx")])
        if not save_path: return
        df = pd.DataFrame(self.data_list)
        df.columns = ["รายการ", "เอกสาร 1", "เอกสาร 2", "ส่วนต่าง", "สถานะ"]
        df.to_excel(save_path, index=False)
        messagebox.showinfo("สำเร็จ", f"บันทึกไฟล์เรียบร้อยที่:\n{save_path}")

if __name__ == "__main__":
    # ใช้ theme 'litera' เป็นหลักสำหรับความคลีน
    app_root = tb.Window(themename="litera") 
    gui = ModernApp(app_root)
    app_root.mainloop()