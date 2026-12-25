import base64
import hashlib
import os
import socket
import ssl
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Block:
    def __init__(self, index, previous_hash, timestamp, transactions, proof):
        self.index = index
        self.previous_hash = previous_hash
        self.timestamp = timestamp
        self.transactions = transactions
        self.proof = proof
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        data = (
            str(self.index)
            + str(self.previous_hash)
            + str(self.timestamp)
            + str(self.transactions)
            + str(self.proof)
        )
        return hashlib.sha256(data.encode()).hexdigest()


class Blockchain:
    def __init__(self):
        self.chain = []
        self.current_transactions = []
        self.create_block(proof=1, previous_hash="0")

    def create_block(self, proof, previous_hash):
        block = Block(
            len(self.chain) + 1,
            previous_hash,
            time.time(),
            self.current_transactions,
            proof,
        )
        self.current_transactions = []
        self.chain.append(block)
        return block

    def get_previous_block(self):
        return self.chain[-1]

    def proof_of_work(self, previous_proof):
        new_proof = 1
        while True:
            hash_op = hashlib.sha256(
                str(new_proof**2 - previous_proof**2).encode()
            ).hexdigest()
            if hash_op[:4] == "0000":
                return new_proof
            new_proof += 1

    def add_transaction(self, sender, receiver, amount):
        self.current_transactions.append(
            {"sender": sender, "receiver": receiver, "amount": amount}
        )
        return self.get_previous_block().index + 1

    def is_chain_valid(self, chain):
        prev_block = chain[0]
        for i in range(1, len(chain)):
            block = chain[i]
            if block.previous_hash != prev_block.hash:
                return False
            hash_op = hashlib.sha256(
                str(block.proof**2 - prev_block.proof**2).encode()
            ).hexdigest()
            if hash_op[:4] != "0000":
                return False
            prev_block = block
        return True


class Lab5App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("BMTT-NC - Lab 05 Desktop UI")
        self.geometry("760x560")

        self.blockchain = Blockchain()
        self.ssl_socket = None

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.tab_base64 = ttk.Frame(notebook)
        self.tab_ssl = ttk.Frame(notebook)
        self.tab_blockchain = ttk.Frame(notebook)
        self.tab_steg = ttk.Frame(notebook)

        notebook.add(self.tab_base64, text="1. Base64")
        notebook.add(self.tab_ssl, text="2. SSL Client")
        notebook.add(self.tab_blockchain, text="3. Blockchain")
        notebook.add(self.tab_steg, text="4. Giấu tin ảnh")

        self.build_base64_tab()
        self.build_ssl_tab()
        self.build_blockchain_tab()
        self.build_steg_tab()

    # ---------------- TAB 1: BASE64 ----------------
    def build_base64_tab(self):
        frame = self.tab_base64
        ttk.Label(frame, text="Nhập văn bản / chuỗi Base64:").pack(anchor="w", padx=10, pady=(10, 2))
        self.b64_input = scrolledtext.ScrolledText(frame, height=6)
        self.b64_input.pack(fill="x", padx=10)

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=8)
        ttk.Button(btn_frame, text="Mã hóa Base64", command=self.b64_encode).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Giải mã Base64", command=self.b64_decode).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Lưu vào base64/data.txt", command=self.b64_save).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Đọc từ base64/data.txt", command=self.b64_load).pack(side="left", padx=5)

        ttk.Label(frame, text="Kết quả:").pack(anchor="w", padx=10, pady=(4, 2))
        self.b64_output = scrolledtext.ScrolledText(frame, height=8)
        self.b64_output.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def b64_encode(self):
        text = self.b64_input.get("1.0", "end-1c")
        encoded = base64.b64encode(text.encode("utf-8")).decode("utf-8")
        self.b64_output.delete("1.0", "end")
        self.b64_output.insert("1.0", encoded)

    def b64_decode(self):
        text = self.b64_input.get("1.0", "end-1c").strip()
        try:
            decoded = base64.b64decode(text).decode("utf-8")
            self.b64_output.delete("1.0", "end")
            self.b64_output.insert("1.0", decoded)
        except Exception as e:
            messagebox.showerror("Lỗi giải mã", str(e))

    def b64_save(self):
        data = self.b64_output.get("1.0", "end-1c")
        path = os.path.join(BASE_DIR, "base64", "data.txt")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(data)
        messagebox.showinfo("Thành công", f"Đã lưu vào {path}")

    def b64_load(self):
        path = os.path.join(BASE_DIR, "base64", "data.txt")
        if not os.path.exists(path):
            messagebox.showwarning("Không tìm thấy", f"Chưa có file {path}")
            return
        with open(path, "r", encoding="utf-8") as f:
            content = f.read().strip()
        self.b64_input.delete("1.0", "end")
        self.b64_input.insert("1.0", content)

    # ---------------- TAB 2: SSL CLIENT ----------------
    def build_ssl_tab(self):
        frame = self.tab_ssl
        top = ttk.Frame(frame)
        top.pack(fill="x", padx=10, pady=10)

        ttk.Label(top, text="Host:").pack(side="left")
        self.ssl_host = ttk.Entry(top, width=18)
        self.ssl_host.insert(0, "localhost")
        self.ssl_host.pack(side="left", padx=5)

        ttk.Label(top, text="Port:").pack(side="left")
        self.ssl_port = ttk.Entry(top, width=8)
        self.ssl_port.insert(0, "12345")
        self.ssl_port.pack(side="left", padx=5)

        ttk.Button(top, text="Kết nối", command=self.ssl_connect).pack(side="left", padx=5)
        ttk.Button(top, text="Ngắt kết nối", command=self.ssl_disconnect).pack(side="left", padx=5)

        self.ssl_log = scrolledtext.ScrolledText(frame, height=18, state="disabled")
        self.ssl_log.pack(fill="both", expand=True, padx=10, pady=5)

        bottom = ttk.Frame(frame)
        bottom.pack(fill="x", padx=10, pady=(0, 10))
        self.ssl_msg = ttk.Entry(bottom)
        self.ssl_msg.pack(side="left", fill="x", expand=True, padx=(0, 5))
        self.ssl_msg.bind("<Return>", lambda e: self.ssl_send())
        ttk.Button(bottom, text="Gửi", command=self.ssl_send).pack(side="right")

    def ssl_append_log(self, text):
        self.ssl_log.config(state="normal")
        self.ssl_log.insert("end", text + "\n")
        self.ssl_log.see("end")
        self.ssl_log.config(state="disabled")

    def ssl_connect(self):
        if self.ssl_socket:
            return
        host = self.ssl_host.get().strip()
        port = int(self.ssl_port.get().strip())
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            self.ssl_socket = ctx.wrap_socket(sock, server_hostname=host)
            self.ssl_socket.connect((host, port))
            self.ssl_append_log(f"[Đã kết nối SSL tới {host}:{port}]")
            threading.Thread(target=self.ssl_receive_loop, daemon=True).start()
        except Exception as e:
            self.ssl_socket = None
            messagebox.showerror("Lỗi kết nối SSL", f"Hãy đảm bảo server.py đang chạy.\n\n{e}")

    def ssl_receive_loop(self):
        try:
            while self.ssl_socket:
                data = self.ssl_socket.recv(1024)
                if not data:
                    break
                self.after(0, self.ssl_append_log, f"Nhận: {data.decode('utf-8')}")
        except OSError:
            pass
        finally:
            self.after(0, self.ssl_append_log, "[Kết nối đã đóng]")
            self.ssl_socket = None

    def ssl_send(self):
        if not self.ssl_socket:
            messagebox.showwarning("Chưa kết nối", "Vui lòng bấm Kết nối trước.")
            return
        msg = self.ssl_msg.get().strip()
        if not msg:
            return
        try:
            self.ssl_socket.send(msg.encode("utf-8"))
            self.ssl_append_log(f"Bạn: {msg}")
            self.ssl_msg.delete(0, "end")
        except OSError as e:
            messagebox.showerror("Lỗi gửi", str(e))

    def ssl_disconnect(self):
        if self.ssl_socket:
            try:
                self.ssl_socket.close()
            except OSError:
                pass
            self.ssl_socket = None

    # ---------------- TAB 3: BLOCKCHAIN ----------------
    def build_blockchain_tab(self):
        frame = self.tab_blockchain
        form = ttk.Frame(frame)
        form.pack(fill="x", padx=10, pady=10)

        ttk.Label(form, text="Người gửi:").grid(row=0, column=0, padx=4)
        self.bc_sender = ttk.Entry(form, width=15)
        self.bc_sender.insert(0, "Alice")
        self.bc_sender.grid(row=0, column=1, padx=4)

        ttk.Label(form, text="Người nhận:").grid(row=0, column=2, padx=4)
        self.bc_receiver = ttk.Entry(form, width=15)
        self.bc_receiver.insert(0, "Bob")
        self.bc_receiver.grid(row=0, column=3, padx=4)

        ttk.Label(form, text="Số lượng:").grid(row=0, column=4, padx=4)
        self.bc_amount = ttk.Entry(form, width=10)
        self.bc_amount.insert(0, "10")
        self.bc_amount.grid(row=0, column=5, padx=4)

        btns = ttk.Frame(frame)
        btns.pack(pady=4)
        ttk.Button(btns, text="Thêm giao dịch", command=self.bc_add_tx).pack(side="left", padx=5)
        ttk.Button(btns, text="Đào block mới (Mine)", command=self.bc_mine).pack(side="left", padx=5)
        ttk.Button(btns, text="Kiểm tra hợp lệ", command=self.bc_validate).pack(side="left", padx=5)

        self.bc_output = scrolledtext.ScrolledText(frame, height=20)
        self.bc_output.pack(fill="both", expand=True, padx=10, pady=(6, 10))
        self.bc_render()

    def bc_add_tx(self):
        sender = self.bc_sender.get().strip()
        receiver = self.bc_receiver.get().strip()
        try:
            amount = float(self.bc_amount.get().strip())
        except ValueError:
            messagebox.showwarning("Sai định dạng", "Số lượng phải là số.")
            return
        idx = self.blockchain.add_transaction(sender, receiver, amount)
        messagebox.showinfo("Đã thêm", f"Giao dịch chờ đưa vào Block #{idx}")

    def bc_mine(self):
        prev = self.blockchain.get_previous_block()
        new_proof = self.blockchain.proof_of_work(prev.proof)
        self.blockchain.add_transaction("Genesis", "Miner", 1)
        self.blockchain.create_block(new_proof, prev.hash)
        self.bc_render()

    def bc_validate(self):
        valid = self.blockchain.is_chain_valid(self.blockchain.chain)
        messagebox.showinfo("Kết quả kiểm tra", f"Is Blockchain Valid: {valid}")

    def bc_render(self):
        self.bc_output.delete("1.0", "end")
        for b in self.blockchain.chain:
            self.bc_output.insert(
                "end",
                f"Block #{b.index}\n"
                f"Timestamp: {b.timestamp}\n"
                f"Transactions: {b.transactions}\n"
                f"Proof: {b.proof}\n"
                f"Previous Hash: {b.previous_hash}\n"
                f"Hash: {b.hash}\n"
                + "-" * 50 + "\n",
            )

    # ---------------- TAB 4: STEGANOGRAPHY ----------------
    def build_steg_tab(self):
        frame = self.tab_steg
        row1 = ttk.Frame(frame)
        row1.pack(fill="x", padx=10, pady=10)
        ttk.Label(row1, text="Đường dẫn ảnh:").pack(side="left")
        self.steg_path = ttk.Entry(row1)
        self.steg_path.pack(side="left", fill="x", expand=True, padx=6)
        ttk.Button(row1, text="Chọn ảnh...", command=self.steg_browse).pack(side="right")

        ttk.Label(frame, text="Thông điệp cần giấu:").pack(anchor="w", padx=10, pady=(4, 2))
        self.steg_msg = scrolledtext.ScrolledText(frame, height=5)
        self.steg_msg.pack(fill="x", padx=10)

        btns = ttk.Frame(frame)
        btns.pack(pady=8)
        ttk.Button(btns, text="Giấu tin -> encoded_image.png", command=self.steg_encode).pack(side="left", padx=5)
        ttk.Button(btns, text="Giải mã ảnh đã chọn", command=self.steg_decode).pack(side="left", padx=5)

        ttk.Label(frame, text="Kết quả giải mã:").pack(anchor="w", padx=10, pady=(4, 2))
        self.steg_output = scrolledtext.ScrolledText(frame, height=8)
        self.steg_output.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def steg_browse(self):
        path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp"), ("All files", "*.*")]
        )
        if path:
            self.steg_path.delete(0, "end")
            self.steg_path.insert(0, path)

    def steg_encode(self):
        path = self.steg_path.get().strip()
        msg = self.steg_msg.get("1.0", "end-1c")
        if not path or not os.path.exists(path):
            messagebox.showwarning("Thiếu ảnh", "Vui lòng chọn file ảnh hợp lệ.")
            return
        if not msg:
            messagebox.showwarning("Thiếu thông điệp", "Vui lòng nhập thông điệp cần giấu.")
            return

        img = Image.open(path).convert("RGB")
        width, height = img.size
        binary_msg = "".join(format(ord(c), "08b") for c in msg) + "1111111111111110"
        if len(binary_msg) > width * height * 3:
            messagebox.showerror("Lỗi", "Thông điệp quá dài so với kích thước ảnh.")
            return

        idx = 0
        for row in range(height):
            for col in range(width):
                pixel = list(img.getpixel((col, row)))
                for ch in range(3):
                    if idx < len(binary_msg):
                        pixel[ch] = int(format(pixel[ch], "08b")[:-1] + binary_msg[idx], 2)
                        idx += 1
                img.putpixel((col, row), tuple(pixel))
                if idx >= len(binary_msg):
                    break
            if idx >= len(binary_msg):
                break

        out_path = os.path.join(os.path.dirname(path), "encoded_image.png")
        img.save(out_path)
        messagebox.showinfo("Thành công", f"Đã lưu ảnh giấu tin tại:\n{out_path}")

    def steg_decode(self):
        path = self.steg_path.get().strip()
        if not path or not os.path.exists(path):
            messagebox.showwarning("Thiếu ảnh", "Vui lòng chọn file ảnh hợp lệ.")
            return

        img = Image.open(path).convert("RGB")
        width, height = img.size
        end_marker = "1111111111111110"
        binary_msg = ""

        for row in range(height):
            for col in range(width):
                pixel = img.getpixel((col, row))
                for ch in range(3):
                    binary_msg += format(pixel[ch], "08b")[-1]
                    if binary_msg.endswith(end_marker):
                        raw = binary_msg[:-len(end_marker)]
                        decoded = "".join(
                            chr(int(raw[i:i + 8], 2)) for i in range(0, len(raw), 8)
                        )
                        self.steg_output.delete("1.0", "end")
                        self.steg_output.insert("1.0", decoded)
                        return

        self.steg_output.delete("1.0", "end")
        self.steg_output.insert("1.0", "(Không tìm thấy dấu kết thúc thông điệp)")


if __name__ == "__main__":
    app = Lab5App()
    app.mainloop()