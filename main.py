import customtkinter as ctk
import os
import threading
from shell_manager import ShellManager
from ai_engine import AIEngine

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class AITerminalApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- Setup Logic ---
        self.shell = ShellManager(self.append_output)
        self.ai = AIEngine()
        self.command_history = ["git status", "git commit -m", "npm install", "pip install", "python main.py", "cd ..", "ls", "dir"] 
        self.current_suggestion = ""

        # --- GUI Configuration ---
        self.title("AI Powered Terminal (Python Edition)")
        self.geometry("1000x700")
        
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1) # Terminal takes most space

        # --- Sidebar (Controls) ---
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.grid(row=0, column=0, rowspan=3, sticky="nsew")
        
        # Logo
        self.logo_label = ctk.CTkLabel(self.sidebar, text="AI TERMINAL", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.pack(pady=20)

        # Shell Selector (RESTORED)
        self.shell_label = ctk.CTkLabel(self.sidebar, text="Select Shell:")
        self.shell_label.pack(pady=(10, 0))
        
        self.shell_option = ctk.CTkOptionMenu(
            self.sidebar, 
            values=["powershell", "cmd", "git-bash"], 
            command=self.change_shell
        )
        self.shell_option.pack(pady=5)

        # AI Tools
        self.ai_label = ctk.CTkLabel(self.sidebar, text="AI Tools:")
        self.ai_label.pack(pady=(30, 0))
        
        self.fix_btn = ctk.CTkButton(self.sidebar, text="✨ Fix Last Error", fg_color="purple", command=self.fix_error)
        self.fix_btn.pack(pady=10)

        # --- Main Terminal Area ---
        self.terminal_output = ctk.CTkTextbox(self, font=("Consolas", 14), fg_color="#1e1e1e", text_color="#cccccc")
        self.terminal_output.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        self.terminal_output.configure(state="disabled")

        # --- Autocomplete Suggestion Label ---
        self.suggestion_label = ctk.CTkLabel(self, text="", text_color="gray", font=("Consolas", 12, "italic"), anchor="w")
        self.suggestion_label.grid(row=1, column=1, padx=15, pady=(0,0), sticky="w")

        # --- Input Area ---
        self.input_frame = ctk.CTkFrame(self)
        self.input_frame.grid(row=2, column=1, padx=10, pady=(0, 10), sticky="ew")
        
        self.cmd_entry = ctk.CTkEntry(self.input_frame, placeholder_text="Type command here...", font=("Consolas", 14))
        self.cmd_entry.pack(side="left", fill="x", expand=True, padx=5, pady=5)
        
        # Bindings
        self.cmd_entry.bind("<KeyRelease>", self.on_key_release) 
        self.cmd_entry.bind("<Tab>", self.apply_suggestion)     
        self.cmd_entry.bind("<Return>", self.on_enter)           
        
        self.send_btn = ctk.CTkButton(self.input_frame, text="Run", width=60, command=self.run_command)
        self.send_btn.pack(side="right", padx=5)

    # --- Logic Methods ---

    def append_output(self, text):
        self.terminal_output.configure(state="normal")
        self.terminal_output.insert("end", text)
        self.terminal_output.see("end")
        self.terminal_output.configure(state="disabled")

    def change_shell(self, choice):
        """Callback for the dropdown menu"""
        self.shell.start_shell(choice)

    def run_command(self):
        cmd = self.cmd_entry.get()
        if not cmd: return
        
        # Add to history if unique
        if cmd not in self.command_history:
            self.command_history.append(cmd)
            
        self.cmd_entry.delete(0, "end")
        self.suggestion_label.configure(text="") 
        self.current_suggestion = ""
        
        if cmd.startswith("??"):
            self.run_ai_chat(cmd.replace("??", "").strip())
        else:
            self.shell.run_command(cmd)

    def on_enter(self, event):
        self.run_command()

    # --- AUTOCOMPLETE LOGIC ---
    def on_key_release(self, event):
        user_text = self.cmd_entry.get()
        
        if not user_text or event.keysym in ["Return", "BackSpace", "Tab"]:
            self.suggestion_label.configure(text="")
            self.current_suggestion = ""
            return

        found = False
        
        # 1. Search History
        for cmd in reversed(self.command_history):
            if cmd.startswith(user_text) and cmd != user_text:
                self.current_suggestion = cmd
                self.suggestion_label.configure(text=f"Suggestion: {cmd}  (Press Tab)")
                found = True
                break
        
        # 2. Search Files
        if not found:
            try:
                files = os.listdir(os.getcwd())
                last_word = user_text.split(" ")[-1]
                if last_word:
                    for f in files:
                        if f.startswith(last_word) and f != last_word:
                            base_cmd = user_text.rsplit(" ", 1)[0]
                            if " " in user_text:
                                full_suggestion = f"{base_cmd} {f}"
                            else:
                                full_suggestion = f
                            
                            self.current_suggestion = full_suggestion
                            self.suggestion_label.configure(text=f"File: {f}  (Press Tab)")
                            found = True
                            break
            except:
                pass

        if not found:
            self.suggestion_label.configure(text="")
            self.current_suggestion = ""

    def apply_suggestion(self, event):
        if self.current_suggestion:
            self.cmd_entry.delete(0, "end")
            self.cmd_entry.insert(0, self.current_suggestion)
            return "break" # Stop focus change

    # --- AI Logic ---
    def run_ai_chat(self, query):
        self.append_output(f"\n[AI Chat] User: {query}\n")
        def _thread():
            response = self.ai.chat(query)
            self.append_output(f"[AI Chat] Assistant: {response}\n") 
        threading.Thread(target=_thread).start()

    def fix_error(self):
        raw_text = self.terminal_output.get("end-20l", "end") 
        self.append_output("\n✨ AI is analyzing the error...\n")
        def _thread():
            # Use a placeholder for the last command since we aren't tracking it explicitly per run here
            # Ideally, track `self.last_command` in `run_command`
            fix = self.ai.suggest_fix(raw_text, "last_command")
            self.append_output(f"\n[AI Suggestion]: {fix}\n")
            
            # Use `after` to update UI from thread safely
            self.after(0, lambda: self.cmd_entry.insert(0, fix))
            
        threading.Thread(target=_thread).start()

if __name__ == "__main__":
    app = AITerminalApp()
    app.mainloop()