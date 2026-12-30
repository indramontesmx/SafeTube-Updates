"""Account gate and profile menu for the Windows desktop application."""
import tkinter as tk
from tkinter import messagebox, simpledialog
import threading
import queue
import accounts
from account_storage import AccountStorage

BG = "#141922"
FG = "#eeeeef"
BLUE = "#168bea"

class AccountGate:
    def __init__(self, root, directory):
        self.root = root
        self.storage = AccountStorage(directory)
        self.session = None
        self.profile = None
        self.online = False
        self.cached = None
        self.button = None

    def run(self, parent, operation):
        # Keep Tk responsive while the network request runs.
        result = queue.Queue()
        done = tk.BooleanVar(master=parent, value=False)
        def worker():
            try:
                result.put((True, operation()))
            except Exception as exc:
                result.put((False, exc))
        def poll():
            if result.empty():
                parent.after(50, poll)
            else:
                done.set(True)
        threading.Thread(target=worker, daemon=True).start()
        parent.after(50, poll)
        parent.wait_variable(done)
        ok, value = result.get()
        if not ok:
            raise value
        return value

    def accept(self, session, profile):
        self.storage.save(session, profile, True)
        self.session, self.profile, self.online = session, profile, True
        self.cached = self.storage.load()

    def restore(self):
        try:
            self.cached = self.storage.load()
        except Exception:
            messagebox.showwarning("SafeTube", "Saved account could not be read. Please sign in again.", parent=self.root)
            return False
        if not self.cached:
            return False
        self.profile = self.cached["profile"]
        if not self.cached.get("online"):
            return True
        try:
            session = self.run(self.root, lambda: accounts.refresh(self.cached["refresh_token"]))
            self.accept(session, self.profile)
        except accounts.AccountError as exc:
            if exc.status in (400, 401, 403):
                self.profile = None
                return False
            self.online = False
        return True

    def gate(self):
        if self.restore():
            return True
        return self.dialog()

    def dialog(self):
        win = tk.Toplevel(self.root)
        win.title("SafeTube account")
        win.configure(bg=BG)
        win.resizable(False, False)
        win.geometry("460x640")
        win.update_idletasks()
        win.grab_set()
        result = [False]
        body = tk.Frame(win, bg=BG, padx=28, pady=20)
        body.pack(fill="both", expand=True)
        def label(text):
            tk.Label(body, text=text, bg=BG, fg=FG, font=("Segoe UI", 11), wraplength=390, justify="left").pack(anchor="w", pady=(5,2))
        def field(text, secret=False, value=""):
            label(text)
            e = tk.Entry(body, font=("Segoe UI", 12), show="*" if secret else "")
            e.insert(0, value)
            e.pack(fill="x", ipady=4)
            return e
        def button(text, command):
            tk.Button(body, text=text, command=command, bg=BLUE, fg="white", relief="flat", font=("Segoe UI", 11), padx=8, pady=5).pack(fill="x", pady=4)
        def clear(title):
            for child in body.winfo_children():
                child.destroy()
            tk.Label(body, text="SafeTube", bg=BG, fg=BLUE, font=("Segoe UI", 26, "bold")).pack(pady=(0,8))
            label(title)
        busy = [False]
        def action(fn):
            if busy[0]:
                return
            busy[0] = True
            try:
                fn()
            except Exception as exc:
                messagebox.showerror("SafeTube account", str(exc), parent=win)
            finally:
                busy[0] = False
        def finish(session, profile):
            self.accept(session, profile)
            result[0] = True
            win.destroy()
        def complete(session, defaults=("", "", "")):
            uid = session["user"]["id"]
            profile = self.run(win, lambda: accounts.profile(session["access_token"], uid))
            if profile:
                finish(session, profile)
                return
            clear("Choose your SafeTube identity")
            display = field("Display name", value=defaults[0])
            username = field("Username", value=defaults[1])
            digits = field("Five-digit discriminator", value=defaults[2])
            def create():
                d,u,n = display.get().strip(),username.get().strip().lower(),digits.get().strip()
                accounts.validate_identity(u,n,d)
                profile = self.run(win, lambda: accounts.create_profile(session["access_token"],uid,u,n,d))
                finish(session,profile)
            button("Create profile", lambda: action(create))
            button("Check ID availability", lambda: action(lambda: check(username,digits)))
        def check(username,digits):
            u,n = username.get().strip().lower(),digits.get().strip()
            accounts.validate_identity(u,n,"Name")
            free = self.run(win,lambda: accounts.available(u,n))
            messagebox.showinfo("SafeTube ID","Available" if free else "Already taken",parent=win)
        def verification(email, defaults):
            clear("Enter the eight-digit code sent to your email.")
            code = field("Verification code")
            def verify():
                value = code.get().strip()
                session = self.run(win,lambda: accounts.verify(email,value))
                complete(session,defaults)
            button("Verify email",lambda: action(verify))
            button("Resend code",lambda: action(lambda: self.run(win,lambda: accounts.resend_signup(email))))
            button("Back to sign in",login_screen)
        def signup_screen():
            clear("Create your account")
            display = field("Display name")
            username = field("Username")
            digits = field("Five-digit discriminator")
            email = field("Email")
            password = field("Password (at least 15 characters)",True)
            def signup():
                d,u,n,e,p = display.get().strip(),username.get().strip().lower(),digits.get().strip(),email.get().strip(),password.get()
                accounts.validate_identity(u,n,d)
                if not self.run(win,lambda: accounts.available(u,n)):
                    raise ValueError("This SafeTube ID is already taken.")
                session = self.run(win,lambda: accounts.signup(e,p))
                if session.get("access_token"):
                    complete(session,(d,u,n))
                else:
                    verification(e,(d,u,n))
            button("Create account",lambda: action(signup))
            button("Check ID availability",lambda: action(lambda: check(username,digits)))
            button("Back to sign in",login_screen)
        def recovery_screen():
            clear("Reset your password")
            email = field("Email")
            def send():
                e = email.get().strip()
                self.run(win,lambda: accounts.recover(e))
                clear("If the account exists, a recovery code has been sent.")
                code = field("Eight-digit code")
                password = field("New password (at least 15 characters)",True)
                def reset():
                    c,p = code.get().strip(),password.get()
                    if len(p)<15:
                        raise ValueError("Password must contain at least 15 characters.")
                    session = self.run(win,lambda: accounts.verify(e,c,"recovery"))
                    self.run(win,lambda: accounts.reset_password(session["access_token"],p))
                    messagebox.showinfo("SafeTube","Password reset. Please sign in.",parent=win)
                    login_screen()
                button("Reset password",lambda: action(reset))
                button("Back to sign in",login_screen)
            button("Send recovery code",lambda: action(send))
            button("Back to sign in",login_screen)
        def login_screen():
            if busy[0] and not win.winfo_exists():
                return
            clear("Sign in to your account")
            email = field("Email")
            password = field("Password",True)
            def login():
                e,p = email.get().strip(),password.get()
                complete(self.run(win,lambda: accounts.login(e,p)))
            button("Sign in",lambda: action(login))
            button("Create account",signup_screen)
            button("Forgot password?",recovery_screen)
            button("Verify existing registration",lambda: verification(email.get().strip(),("","","")))
        win.protocol("WM_DELETE_WINDOW",lambda: None if busy[0] else win.destroy())
        login_screen()
        self.root.wait_window(win)
        return result[0]

    def attach(self, parent):
        self.button = tk.Button(parent, command=self.menu, bg="#285a91",
                                fg="white", relief="flat", font=("Segoe UI", 11, "bold"),
                                padx=12, pady=5)
        self.button.pack(side="right", padx=(8, 3))
        self.update_button()

    def update_button(self):
        if self.button:
            name = self.profile.get("display_name", "Account") if self.profile else "Account"
            initials = "".join(part[0].upper() for part in name.split()[:2]) or "?"
            self.button.configure(text=initials + "  ●",
                                  fg="#50e49a" if self.online else "#c5c5c5")

    def toggle(self):
        try:
            if self.online:
                self.storage.save(self.session, self.profile, False)
                self.cached = self.storage.load()
                self.session = None
                self.online = False
            else:
                self.cached = self.storage.load()
                session = self.run(self.root, lambda: accounts.refresh(self.cached["refresh_token"]))
                self.accept(session, self.profile)
            self.update_button()
        except Exception as exc:
            messagebox.showerror("SafeTube account", str(exc), parent=self.root)

    def sign_out(self):
        if not messagebox.askyesno("Sign out", "Sign out and close SafeTube? Your local library will be kept.", parent=self.root):
            return
        try:
            if self.online and self.session:
                self.run(self.root, lambda: accounts.logout(self.session["access_token"]))
        except accounts.AccountError:
            pass
        try:
            self.storage.clear()
        except OSError as exc:
            messagebox.showerror("Sign out", str(exc), parent=self.root)
            return
        self.root.event_generate("<<SafeTubeSignOut>>")

    def menu(self):
        if not self.profile:
            return
        menu = tk.Menu(self.root, tearoff=False)
        menu.add_command(label=self.profile["display_name"], state="disabled")
        menu.add_command(label=self.profile["safetube_id"], state="disabled")
        menu.add_separator()
        menu.add_command(label="Online — go offline" if self.online else "Offline — go online", command=self.toggle)
        def copy_id():
            self.root.clipboard_clear()
            self.root.clipboard_append(self.profile["safetube_id"])
        menu.add_command(label="Copy SafeTube ID", command=copy_id)
        menu.add_separator()
        menu.add_command(label="Sign out", command=self.sign_out)
        try:
            menu.tk_popup(self.button.winfo_rootx(), self.button.winfo_rooty()+self.button.winfo_height())
        finally:
            menu.grab_release()
