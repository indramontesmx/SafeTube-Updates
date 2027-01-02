"""Account gate and profile menu for the Windows desktop application."""
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import threading
import queue
import accounts
from account_storage import AccountStorage

BG = "#181818"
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
        self.is_founder = False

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
        self.is_founder = bool(self.run(self.root, lambda: accounts.alpha_status(session['access_token'])).get('is_founder'))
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
        try:
            session = self.run(self.root, lambda: accounts.refresh(self.cached["refresh_token"]))
            status = self.run(self.root, lambda: accounts.alpha_status(session["access_token"]))
            if not status.get("access_granted"):
                self.profile = None
                return False
            self.accept(session, self.run(self.root, lambda: accounts.profile(session["access_token"], self.profile["id"])) or self.profile)
        except accounts.AccountError as exc:
            if exc.status in (400, 401, 403):
                self.profile = None
                return False
            self.online = False
            self.profile = None
            return False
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
        win.geometry("540x850")
        win.update_idletasks()
        win.grab_set()
        result = [False]
        body = tk.Frame(win, bg=BG, padx=28, pady=20)
        body.pack(fill="both", expand=True)
        def label(text):
            tk.Label(body, text=text, bg=BG, fg=FG, font=("Segoe UI", 11), wraplength=390, justify="left").pack(anchor="w", pady=(5,2))
        def field(text, secret=False, value=""):
            label(text)
            e = tk.Entry(body, font=("Segoe UI", 12), show="*" if secret else "", bg="#242424", fg=FG, insertbackground=FG, relief="flat", highlightthickness=1, highlightbackground="#444444", highlightcolor=BLUE)
            e.insert(0, value)
            e.pack(fill="x", ipady=4)
            return e
        def button(text, command):
            tk.Button(body, text=text, command=lambda: None if busy[0] else command(), bg=BLUE, fg="white", relief="flat", font=("Segoe UI", 11), padx=8, pady=5).pack(fill="x", pady=4)
        def clear(title):
            for child in body.winfo_children():
                child.destroy()
            from pathlib import Path
            from PIL import Image, ImageTk
            try:
                with Image.open(Path(__file__).resolve().parent / "logo.webp") as im:
                    im = im.convert("RGBA")
                    im.thumbnail((240, 85), Image.Resampling.LANCZOS)
                    win.brand = ImageTk.PhotoImage(im)
                tk.Label(body, image=win.brand, bg=BG).pack(anchor="w")
            except Exception:
                tk.Label(body, text="SafeTube", bg=BG, fg=BLUE, font=("Segoe UI", 28, "bold")).pack(anchor="w")
            tk.Label(body, text="Closed ALPHA", bg=BG, fg=BLUE, font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0,12))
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
        def complete(session, defaults=("", "", ""), invitation=""):
            token = session["access_token"]
            status = self.run(win, lambda: accounts.alpha_status(token))
            if not status.get("access_granted"):
                if status.get("status") == "revoked":
                    raise ValueError("Your Closed Alpha access has been revoked.")
                if invitation:
                    self.run(win, lambda: accounts.alpha_redeem(token, invitation))
                    status = self.run(win, lambda: accounts.alpha_status(token))
                if not status.get("access_granted"):
                    clear("Activate your Closed Alpha access")
                    key = field("Invitation key")
                    button("Activate", lambda: action(lambda: complete(session, defaults, key.get())))
                    button("Back to sign in", login_screen)
                    return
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
        def verification(email, defaults, invitation=""):
            clear("Enter the eight-digit code sent to your email.")
            code = field("Verification code")
            def verify():
                value = code.get().strip()
                session = self.run(win,lambda: accounts.verify(email,value))
                complete(session,defaults,invitation)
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
            confirm = field("Confirm password",True)
            invitation = field("Closed Alpha invitation key")
            def signup():
                d,u,n,e,p = display.get().strip(),username.get().strip().lower(),digits.get().strip(),email.get().strip(),password.get()
                if p != confirm.get():
                    raise ValueError("Passwords do not match.")
                key = accounts.normalize_invitation(invitation.get())
                accounts.validate_identity(u,n,d)
                if not self.run(win,lambda: accounts.available(u,n)):
                    raise ValueError("This SafeTube ID is already taken.")
                session = self.run(win,lambda: accounts.signup(e,p,key))
                if session.get("access_token"):
                    complete(session,(d,u,n),key)
                else:
                    verification(e,(d,u,n),key)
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

    def attach(self, parent, app):
        self.app = app
        self.button = tk.Button(parent, command=self.menu, bg="#285a91",
                                fg="white", relief="flat", font=("Segoe UI", 11, "bold"),
                                padx=12, pady=5)
        self.button.pack(side="right", padx=(8, 3))
        self.update_button()
        self.root.after(1000, self.heartbeat)

    def update_button(self):
        if self.button:
            name = self.profile.get("display_name", "Account") if self.profile else "Account"
            initials = "".join(part[0].upper() for part in name.split()[:2]) or "?"
            self.button.configure(text=initials + "  ●",
                                  fg="#50e49a" if self.online else "#c5c5c5")
            if self.profile and hasattr(self, "app"):
                avatar = self.avatar()
                if avatar:
                    photo = self.app.creator_photo({"id":"account-"+self.profile["id"],"avatar":avatar},36)
                    self.button.configure(image=photo, compound="left", text=" ●")
                    self.button.image = photo
                else:
                    self.button.configure(image="")
                    self.button.image = None

    def toggle(self):
        try:
            if self.online:
                self.offline_presence()
                self.storage.save(self.session, self.profile, False)
                self.cached = self.storage.load()
                self.session = None
                self.online = False
            else:
                self.cached = self.storage.load()
                session = self.run(self.root, lambda: accounts.refresh(self.cached["refresh_token"]))
                if not self.run(self.root, lambda: accounts.alpha_status(session["access_token"])).get("access_granted"):
                    raise ValueError("Closed Alpha activation required.")
                self.accept(session, self.profile)
            self.update_button()
            if self.app.view in ("My Profile", "Friends"):
                self.app.show(self.app.view)
            if self.online:
                self.send_presence()
        except Exception as exc:
            messagebox.showerror("SafeTube account", str(exc), parent=self.root)

    def sign_out(self):
        if not messagebox.askyesno("Sign out", "Sign out and close SafeTube? Your local library will be kept.", parent=self.root):
            return
        try:
            if self.online and self.session:
                self.offline_presence()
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
        menu = tk.Menu(self.root, tearoff=False, bg="#24272e", fg="white", activebackground="#285a91", activeforeground="white")
        menu.add_command(label=self.profile["display_name"] + " — My profile", command=lambda: self.app.show("My Profile"))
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

    def access(self):
        if not self.online:
            raise ValueError("Go online to edit your profile.")
        session = self.run(self.root, lambda: accounts.refresh(self.cached["refresh_token"]))
        if not self.run(self.root, lambda: accounts.alpha_status(session["access_token"])).get("access_granted"):
            self.online = False
            raise ValueError("Closed Alpha activation required.")
        self.accept(session, self.profile)
        return session["access_token"]

    def avatar(self):
        import base64
        path = self.storage.path.parent / ("avatar-" + self.profile["id"] + ".jpg")
        if self.online and self.profile.get("avatar_url") and not path.exists():
            try:
                token = self.access()
                raw = self.run(self.root, lambda: accounts.avatar_download(token, self.profile["id"]))
                if len(raw) <= 2097152:
                    path.write_bytes(raw)
            except Exception:
                pass
        return base64.b64encode(path.read_bytes()).decode("ascii") if path.exists() else ""

    def banner(self):
        path = self.storage.path.parent / ("banner-" + self.profile["id"] + ".jpg")
        if self.online:
            try:
                token = self.access()
                raw = self.run(self.root, lambda: accounts.banner_download(token, self.profile["id"]))
                if raw and len(raw) <= 2097152:
                    path.write_bytes(raw)
                elif not raw:
                    path.unlink(missing_ok=True)
            except Exception:
                pass
        return path.read_bytes() if path.exists() else b""

    def edit(self):
        from tkinter import filedialog
        from PIL import Image, ImageOps
        import io
        if not self.online:
            messagebox.showinfo("Profile", "Go online to edit your profile.", parent=self.root)
            return
        win = tk.Toplevel(self.root)
        win.title("Edit profile")
        win.configure(bg=BG)
        win.grab_set()
        tk.Label(win,text="Display name",bg=BG,fg=FG).pack(padx=20,pady=5)
        name = tk.Entry(win,width=45)
        name.insert(0,self.profile["display_name"])
        name.pack(padx=20)
        tk.Label(win,text="Biography (500 characters)",bg=BG,fg=FG).pack(pady=5)
        bio = tk.Text(win,width=45,height=6)
        bio.insert("1.0",self.profile.get("bio") or "")
        bio.pack(padx=20)
        selected = [None]
        def choose():
            path = filedialog.askopenfilename(parent=win,filetypes=[("Images","*.jpg *.jpeg *.png *.webp")])
            if path:
                try:
                    with Image.open(path) as im:
                        im = ImageOps.fit(ImageOps.exif_transpose(im).convert("RGB"),(512,512))
                        out = io.BytesIO()
                        im.save(out,format="JPEG",quality=90)
                        selected[0] = out.getvalue()
                    pick.configure(text="Picture selected")
                except Exception as exc:
                    messagebox.showerror("Picture",str(exc),parent=win)
        pick = tk.Button(win,text="Choose profile picture",command=choose)
        pick.pack(pady=8)
        banner_selected = [None]
        def choose_banner():
            path = filedialog.askopenfilename(parent=win,filetypes=[("Images","*.jpg *.jpeg *.png *.webp")])
            if not path:
                return
            try:
                with Image.open(path) as im:
                    im = ImageOps.exif_transpose(im).convert("RGB")
                    im.thumbnail((1920,1080))
                    out = io.BytesIO()
                    im.save(out,format="JPEG",quality=85)
                    banner_selected[0] = out.getvalue()
                banner_pick.configure(text="Banner selected")
            except Exception as exc:
                messagebox.showerror("Banner",str(exc),parent=win)
        def remove_banner():
            banner_selected[0] = b""
            banner_pick.configure(text="Banner will be removed")
        banner_pick = tk.Button(win,text="Choose banner image",command=choose_banner)
        banner_pick.pack(pady=4)
        tk.Button(win,text="Remove banner",command=remove_banner).pack(pady=4)
        busy = [False]
        def save():
            if busy[0]:
                return
            busy[0] = True
            try:
                d,b = name.get().strip(),bio.get("1.0","end-1c")
                if not 1 <= len(d) <= 60 or len(b)>500:
                    raise ValueError("Display name: 1–60 characters; biography: up to 500.")
                token = self.access()
                uid = self.profile["id"]
                avatar_url = None
                if selected[0]:
                    avatar_url = self.run(win,lambda: accounts.avatar_upload(token,uid,selected[0]))
                if banner_selected[0] is not None:
                    banner_path = self.storage.path.parent / ("banner-" + uid + ".jpg")
                    if banner_selected[0]:
                        self.run(win,lambda: accounts.banner_upload(token,uid,banner_selected[0]))
                        banner_path.write_bytes(banner_selected[0])
                    else:
                        self.run(win,lambda: accounts.banner_remove(token,uid))
                        banner_path.unlink(missing_ok=True)
                profile = self.run(win,lambda: accounts.update_profile(token,uid,d,b,avatar_url))
                self.accept(self.session,profile)
                if selected[0]:
                    (self.storage.path.parent / ("avatar-" + uid + ".jpg")).write_bytes(selected[0])
                self.update_button()
                win.destroy()
                self.app.show("My Profile")
            except Exception as exc:
                messagebox.showerror("Profile",str(exc),parent=win)
            finally:
                busy[0] = False
        win.protocol("WM_DELETE_WINDOW",lambda: None if busy[0] else win.destroy())
        tk.Button(win,text="Save profile",command=save,bg=BLUE,fg="white").pack(pady=12)

    def send_presence(self):
        if self.online and self.session:
            token = self.session["access_token"]
            def worker():
                try:
                    accounts.presence(token, True)
                except Exception:
                    pass
            threading.Thread(target=worker, daemon=True).start()

    def heartbeat(self):
        self.send_presence()
        self.root.after(60000, self.heartbeat)

    def offline_presence(self):
        if self.online and self.session:
            try:
                self.run(self.root, lambda: accounts.presence(self.session["access_token"], False))
            except Exception:
                pass

    def founder_dashboard(self, parent):
        def rpc(name, data=None):
            token = self.access()
            return self.run(self.root, lambda: accounts.social_rpc(token, name, data))
        try:
            if not rpc("alpha_get_status").get("is_founder"):
                raise ValueError("Founder access required.")
        except Exception as exc:
            tk.Label(parent, text=str(exc), bg=BG, fg=FG).pack(anchor="w")
            return
        toolbar = tk.Frame(parent, bg=BG)
        toolbar.pack(fill="x", pady=8)
        summary = tk.Label(toolbar, bg=BG, fg=FG, font=("Segoe UI", 13, "bold"))
        summary.pack(side="left")
        style = ttk.Style(parent)
        style.theme_use("clam")
        style.configure("Founder.TNotebook", background="#181818", borderwidth=0)
        style.configure("Founder.TNotebook.Tab", background="#25272b", foreground="#d0d4da", padding=(18,9), font=("Segoe UI",11))
        style.map("Founder.TNotebook.Tab", background=[("selected","#164a76"),("active","#303640")], foreground=[("selected","white")])
        style.configure("Founder.Treeview", background="#181a1e", fieldbackground="#181a1e", foreground="#e5e7eb", rowheight=34, borderwidth=0, font=("Segoe UI",11))
        style.map("Founder.Treeview", background=[("selected","#164a76")], foreground=[("selected","white")])
        style.configure("Founder.Treeview.Heading", background="#292c32", foreground="#e5e7eb", relief="flat", font=("Segoe UI",10,"bold"), padding=8)
        style.map("Founder.Treeview.Heading", background=[("active","#343943")])
        style.configure("Founder.Vertical.TScrollbar", background="#343840", troughcolor="#181a1e", arrowcolor="#b9c1cc", bordercolor="#181a1e", lightcolor="#343840", darkcolor="#343840")
        tabs = ttk.Notebook(parent, style="Founder.TNotebook")
        tabs.pack(fill="both", expand=True)
        def panel(title, columns):
            frame = tk.Frame(tabs, bg=BG)
            tabs.add(frame, text=title)
            tk.Label(frame, text="Search "+title.lower(), bg=BG, fg="#aeb6c2", font=("Segoe UI",10)).pack(anchor="w", padx=8, pady=(8,0))
            query = tk.StringVar(master=frame)
            tk.Entry(frame, textvariable=query, bg="#242424", fg=FG, insertbackground=FG).pack(fill="x", padx=8, pady=8, ipady=5)
            bar = tk.Frame(frame, bg=BG)
            bar.pack(fill="x", padx=8)
            area = tk.Frame(frame, bg="#181a1e")
            area.pack(fill="both", expand=True, padx=8, pady=8)
            tree = ttk.Treeview(area, columns=columns, show="headings", selectmode="browse", style="Founder.Treeview")
            for col in columns:
                tree.heading(col, text=col.replace("_", " ").title())
                tree.column(col, width=135, stretch=True)
            scroll = ttk.Scrollbar(area, orient="vertical", command=tree.yview, style="Founder.Vertical.TScrollbar")
            tree.configure(yscrollcommand=scroll.set)
            scroll.pack(side="right", fill="y")
            tree.pack(side="left", fill="both", expand=True)
            rows = {}
            def render(*args):
                tree.delete(*tree.get_children())
                q = query.get().strip().lower()
                for uid, row in rows.items():
                    if q and q not in " ".join(str(v or "") for v in row.values()).lower():
                        continue
                    tree.insert("", "end", iid=uid, values=[str(row.get(c) or "") for c in columns])
            query.trace_add("write", render)
            def selected():
                sel = tree.selection()
                if not sel:
                    raise ValueError("Select a row first.")
                return rows[sel[0]]
            def load(data):
                rows.clear()
                rows.update({str(r["id"]): r for r in data})
                render()
            def detail(event=None):
                try:
                    row = selected()
                    win = tk.Toplevel(self.root)
                    win.title(title + " details")
                    win.geometry("620x420")
                    t = tk.Text(win, wrap="word", bg=BG, fg=FG, padx=16, pady=16)
                    t.pack(fill="both", expand=True)
                    t.insert("1.0", "\n".join(k.replace("_"," ").title()+": "+str(v or "") for k,v in row.items()))
                    t.configure(state="disabled")
                except Exception as exc:
                    messagebox.showerror("Founder Dashboard", str(exc), parent=self.root)
            tree.bind("<Double-1>", detail)
            return bar, selected, load, detail
        users, user, load_users, user_detail = panel("Accounts", ("username","email","role","status","created_at","last_sign_in_at"))
        invites, invite, load_invites, invite_detail = panel("Invitations", ("invited_name","invited_email","status","expires_at"))
        feedback, report, load_feedback, report_detail = panel("Feedback", ("username","message","status","app_version","created_at"))
        def refresh():
            data = rpc("alpha_list_users") or []
            summary.configure(text="Registered: %s    Active: %s    Pending: %s    Revoked: %s" % (len(data), sum(r.get("status")=="active" for r in data), sum(r.get("status")=="pending" for r in data), sum(r.get("status")=="revoked" for r in data)))
            load_users(data)
            load_invites(rpc("alpha_list_invites") or [])
            load_feedback(rpc("alpha_list_feedback") or [])
        def action(fn):
            try:
                fn()
            except Exception as exc:
                messagebox.showerror("Founder Dashboard", str(exc), parent=self.root)
        def button(bar, label, fn):
            tk.Button(bar, text=label, command=lambda: action(fn), bg=BLUE, fg="white", relief="flat", padx=10, pady=6).pack(side="left", padx=3)
        def set_access(allow):
            row = user()
            if messagebox.askyesno("Confirm access change", ("Restore" if allow else "Revoke")+" access for "+str(row.get("email"))+"?", parent=self.root):
                rpc("alpha_set_user_access", {"p_user_id":row["id"],"p_allow":allow})
                refresh()
        def show_key(key, email):
            win = tk.Toplevel(self.root)
            win.title("Closed Alpha invitation")
            win.geometry("620x240")
            text = "You are invited to SafeTube Closed Alpha. Register using "+email+" and this invitation key: "+key
            t = tk.Text(win, height=5, wrap="word", bg=BG, fg=FG)
            t.pack(fill="both", expand=True, padx=12, pady=12)
            t.insert("1.0", text)
            t.configure(state="disabled")
            def copy():
                self.root.clipboard_clear()
                self.root.clipboard_append(text)
            button(win, "Copy invitation", copy)
        def generate():
            email = simpledialog.askstring("Generate invitation", "Verified email address:", parent=self.root)
            if not email:
                return
            name = simpledialog.askstring("Generate invitation", "Name (optional):", parent=self.root)
            key = rpc("alpha_generate_key", {"p_email":email,"p_name":name})
            show_key(key,email)
            refresh()
        def revoke(replace=False):
            row = invite()
            if not messagebox.askyesno("Confirm invitation change", "Replace this key?" if replace else "Revoke this key?", parent=self.root):
                return
            result = rpc("alpha_replace_invite" if replace else "alpha_revoke_invite", {"p_invite_id":row["id"]})
            if replace:
                show_key(result,row["invited_email"])
            refresh()
        def feedback_status(status):
            rpc("alpha_set_feedback_status", {"p_feedback_id":report()["id"],"p_status":status})
            refresh()
        button(toolbar,"Refresh",refresh)
        button(users,"View details",user_detail)
        button(users,"Revoke access",lambda:set_access(False))
        button(users,"Restore access",lambda:set_access(True))
        button(invites,"Generate key",generate)
        button(invites,"Revoke key",revoke)
        button(invites,"Replace key",lambda:revoke(True))
        button(feedback,"Read",report_detail)
        for status in ("unread","under_review","resolved"):
            button(feedback,status.replace("_"," ").title(),lambda s=status:feedback_status(s))
        action(refresh)
