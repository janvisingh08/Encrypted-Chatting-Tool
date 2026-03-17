import tkinter as tk
from tkinter import ttk
from queue import Queue
import threading
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import time
from PIL import Image, ImageTk

# AES Key (16 bytes for AES-128)
AES_KEY = b"16bytepassword!!"

# AES Encryption
def encrypt_aes(message):
    cipher = AES.new(AES_KEY, AES.MODE_ECB)
    encrypted_message = cipher.encrypt(pad(message.encode("utf-8"), AES.block_size))
    return encrypted_message

# AES Decryption
def decrypt_aes(encrypted_message):
    cipher = AES.new(AES_KEY, AES.MODE_ECB)
    decrypted_message = unpad(cipher.decrypt(encrypted_message), AES.block_size).decode("utf-8")
    return decrypted_message

# Function for User Chat Window
def user_chat(user_name, send_queue, recv_queue, admin_queue):
    def send_message():
        message = input_field.get()
        input_field.delete(0, tk.END)
        encrypted_message = encrypt_aes(message)
        send_queue.put(encrypted_message)
        admin_queue.put((user_name, encrypted_message))  # Send encrypted message to Admin
        chat_area.insert(tk.END, f"You: {message}\n")
        chat_area.see(tk.END)

    def receive_messages():
        while True:
            if not recv_queue.empty():
                encrypted_message = recv_queue.get()
                decrypted_message = decrypt_aes(encrypted_message)
                chat_area.insert(tk.END, f"Other: {decrypted_message}\n")
                chat_area.see(tk.END)
            time.sleep(0.1)

    # Tkinter GUI
    window = tk.Tk()
    window.title(f"{user_name} Chat")

    # Styling
    window.configure(bg="#e8f4f8")
    frame = tk.Frame(window, bg="#e8f4f8")
    frame.pack(pady=10)

    chat_area = tk.Text(frame, height=20, width=50, bg="#fefefe", fg="#333", font=("Arial", 12), wrap="word")
    chat_area.config(state=tk.NORMAL)
    chat_area.pack(side=tk.LEFT, padx=5, pady=5)

    # Scrollbar
    scrollbar = tk.Scrollbar(frame, command=chat_area.yview)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    chat_area['yscrollcommand'] = scrollbar.set

    input_frame = tk.Frame(window, bg="#e8f4f8")
    input_frame.pack(pady=10)

    input_field = tk.Entry(input_frame, width=40, font=("Arial", 12))
    input_field.pack(side=tk.LEFT, padx=5)

    send_button = tk.Button(input_frame, text="Send", command=send_message, bg="#4caf50", fg="white", font=("Arial", 12))
    send_button.pack(side=tk.RIGHT, padx=5)

    # Start a thread to receive messages
    threading.Thread(target=receive_messages, daemon=True).start()

    window.mainloop()

# Function for Admin Window
def admin_window(admin_queue):
    def monitor_encrypted_messages():
        while True:
            if not admin_queue.empty():
                user_name, encrypted_message = admin_queue.get()
                admin_area.insert(tk.END, f"{user_name}: {encrypted_message.hex()}\n")
                admin_area.see(tk.END)
            time.sleep(0.1)

    # Tkinter GUI
    window = tk.Tk()
    window.title("Admin - Encrypted Messages")
    window.configure(bg="#f8e8e8")

    admin_area = tk.Text(window, height=20, width=50, bg="#fefefe", fg="#333", font=("Arial", 12), wrap="word")
    admin_area.pack(side=tk.LEFT, padx=10, pady=10)

    # Scrollbar
    scrollbar = tk.Scrollbar(window, command=admin_area.yview)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    admin_area['yscrollcommand'] = scrollbar.set

    # Start monitoring messages in a background thread
    threading.Thread(target=monitor_encrypted_messages, daemon=True).start()

    window.mainloop()

# Introductory Page
def intro_page():
    def open_user1():
        threading.Thread(target=user_chat, args=("User 1", user1_to_user2, user2_to_user1, admin_queue), daemon=True).start()

    def open_user2():
        threading.Thread(target=user_chat, args=("User 2", user2_to_user1, user1_to_user2, admin_queue), daemon=True).start()

    def open_admin():
        threading.Thread(target=admin_window, args=(admin_queue,), daemon=True).start()

    # Tkinter GUI for Intro Page
    window = tk.Tk()
    window.title("Welcome to SkyJan")
    window.geometry("500x500")
    window.configure(bg="#d6eaf8")

    # Load and display logo
    logo_image = Image.open(r"C:\Users\hp\OneDrive\Documents\project\sky_logo.png")
    logo_image = logo_image.resize((200, 100), Image.Resampling.LANCZOS)

    logo_photo = ImageTk.PhotoImage(logo_image)

    logo_label = tk.Label(window, image=logo_photo, bg="#d6eaf8")
    logo_label.image = logo_photo
    logo_label.pack(pady=10)

    welcome_label = tk.Label(window, text="Welcome to SkyJan", font=("Arial", 18, "bold"), bg="#d6eaf8", fg="#154360")
    welcome_label.pack(pady=10)

    user1_button = tk.Button(window, text="Open User 1 Chat", command=open_user1, bg="#5dade2", fg="white", font=("Arial", 12))
    user1_button.pack(pady=10)

    user2_button = tk.Button(window, text="Open User 2 Chat", command=open_user2, bg="#5dade2", fg="white", font=("Arial", 12))
    user2_button.pack(pady=10)

    admin_button = tk.Button(window, text="Open Admin Panel", command=open_admin, bg="#5dade2", fg="white", font=("Arial", 12))
    admin_button.pack(pady=10)

    window.mainloop()

# Main Function
if __name__ == "__main__":
    # Communication Queues
    user1_to_user2 = Queue()
    user2_to_user1 = Queue()
    admin_queue = Queue()  # Queue for Admin to monitor encrypted messages

    # Launch the introductory page
    intro_page()

    # Keep the main thread alive
    while True:
        time.sleep(1)
