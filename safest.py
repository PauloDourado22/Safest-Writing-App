import tkinter as tk
from tkinter import filedialog, messagebox
import time

TIME_LIMIT = 5
SAVE_UNLOCK_TIME = 15

class SafestApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Safest Writing App")

        now = time.time()
        self.last_key_time = now
        self.session_start_time = now
        self.save_unlocked = False
        self.timer_job = None

        # Timer label
        self.timer_label = tk.Label(
            root,
            text=f"Time left: {TIME_LIMIT}s",
            font=("Helvetica", 20),
            fg="red"
        )
        self.timer_label.pack(pady=(10, 0))

        # Text area
        self.text_area = tk.Text(
            root,
            wrap="word",
            font=("Helvetica", 14),
            width=80,
            height=25
        )
        self.text_area.pack(padx=20, pady=20)

        #Progress label
        self.progress_label = tk.Label(
            root,
            text="Save unlock: 0/300s",
            font=("Helvetica", 12)
        )
        self.progress_label.pack(pady=(0, 10))
        
        # Save button
        self.save_button = tk.Button(
            root,
            text="Save progress",
            state=tk.DISABLED,
            command=self.save_text
        )
        self.save_button.pack(pady=(0, 10))

        # Reset button
        self.reset_button = tk.Button(
            root,
            text="Reset",
            state=tk.DISABLED,
            command=self.reset_session
        )
        self.reset_button.pack(pady=(0, 10))

        # Detect key press
        self.text_area.bind("<Key>", self.on_key_press)

        # Start timer
        self.check_timers()
    
    def on_key_press(self, event):
        self.last_key_time = time.time()
        self.timer_label.config(text=f"Time left: {TIME_LIMIT}s")
    
    def check_timers(self):
        if self.save_unlocked:
            return
        
        now = time.time()

        # Inactivity timer
        elapsed_time = now - self.last_key_time
        time_remaining = TIME_LIMIT - elapsed_time

        if time_remaining <= 0:
            self.timer_label.config(text="Inactivity: 0s")
            self.wipe_text()
            return

        self.timer_label.config(text=f"Inactivity: {round(time_remaining, 1)}s")
        
        # Save timer
        session_elapsed = int(now - self.session_start_time)
        self.progress_label.config(text=f"Save unlock: {session_elapsed}/{SAVE_UNLOCK_TIME}s")

        if session_elapsed >= SAVE_UNLOCK_TIME and not self.save_unlocked:
            self.unlock_save()
        
        self.timer_job = self.root.after(100, self.check_timers)
    
    def wipe_text(self):
        self.text_area.delete("1.0", tk.END)
        now = time.time()
        self.last_key_time = now
        self.session_start_time = now
        self.save_unlocked = False
        self.save_button.config(state=tk.DISABLED)
        self.progress_label.config(text="Save unlock: 0/300s")
        self.reset_button.config(state=tk.NORMAL)

        if self.timer_job is not None:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None

    def reset_session(self):
        now = time.time()
        self.last_key_time = now
        self.session_start_time = now
        self.save_unlocked = False

        self.reset_button.config(state=tk.DISABLED)
        self.save_button.config(state=tk.DISABLED)
        self.timer_label.config(text=f"Time left: {TIME_LIMIT}s")

        if self.timer_job is None:
            self.check_timers()
    
    def unlock_save(self):
        self.save_unlocked = True
        self.save_button.config(state=tk.NORMAL)
        self.progress_label.config(text="Save unlocked! You can save your progress.")
        self.timer_label.config(text="Inactivity: Stopped")

        if self.timer_job is not None:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None
    
    def save_text(self):
        content = self.text_area.get("1.0", tk.END).strip()

        if not content:
            messagebox.showwarning("Warning", "Nothing to save.")
            return
        
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt")]
        )

        if path:
            with open(path, "w", encoding="utf-8") as file:
                file.write(content)
            messagebox.showinfo("Saved!", "Your progress has been saved.")


if __name__ == "__main__":
    root = tk.Tk()
    app = SafestApp(root)
    root.mainloop()
