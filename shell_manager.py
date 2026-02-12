import subprocess
import threading
import os

class ShellManager:
    def __init__(self, output_callback):
        self.process = None
        self.output_callback = output_callback
        self.current_shell = "powershell"
        self.cwd = os.getcwd()

    def start_shell(self, shell_type="powershell"):
        """Starts a new shell session"""
        self.current_shell = shell_type
        # We don't spawn a persistent shell because interacting with stdin/stdout
        # in Python continuously is complex. We run one-off commands for stability.
        self.output_callback(f"--- Switched to {shell_type} ---\n")

    def run_command(self, command):
        """Runs a command and streams output to GUI"""
        
        # Handle 'cd' manually because subprocess resets cwd every time
        if command.strip().startswith("cd "):
            try:
                target_dir = command.split(" ", 1)[1].strip()
                os.chdir(target_dir)
                self.cwd = os.getcwd()
                self.output_callback(f"\n{self.cwd}> {command}\n")
                return
            except FileNotFoundError:
                self.output_callback(f"Error: Directory not found: {target_dir}\n")
                return

        # Run standard command in a thread
        thread = threading.Thread(target=self._execute, args=(command,))
        thread.start()

    def _execute(self, command):
        shell_cmd = command
        if self.current_shell == "powershell":
            shell_cmd = f"powershell -Command \"{command}\""
        elif self.current_shell == "git-bash":
            # Adjust path if Git is installed elsewhere
            shell_cmd = f"\"C:\\Program Files\\Git\\bin\\bash.exe\" -c \"{command}\""
        
        self.output_callback(f"\n{self.cwd}> {command}\n")

        try:
            # Use subprocess to run the command
            process = subprocess.Popen(
                shell_cmd,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                cwd=self.cwd
            )
            
            # Read Stdout
            for line in process.stdout:
                self.output_callback(line)
            
            # Read Stderr (Errors)
            err_output = ""
            for line in process.stderr:
                self.output_callback(line)
                err_output += line
            
            process.wait()
            
            # If error occurred, return it specifically (for AI to catch later)
            return err_output

        except Exception as e:
            self.output_callback(f"System Error: {str(e)}\n")