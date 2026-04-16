from __future__ import annotations

import itertools
import tkinter as tk
from dataclasses import dataclass, field
from datetime import datetime
from tkinter import messagebox, ttk


class BankingError(Exception):
    pass


@dataclass
class Account:
    owner: str
    opening_balance: float
    account_id: str = field(default_factory=str)
    balance: float = field(init=False)
    history: list[str] = field(default_factory=list, init=False)

    def __post_init__(self) -> None:
        self.balance = round(float(self.opening_balance), 2)
        self.record(f"Account created with opening balance ${self.balance:.2f}")

    def record(self, action: str) -> None:
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.history.append(f"[{stamp}] {action}")

    def deposit(self, amount: float) -> float:
        amount = round(float(amount), 2)
        if amount <= 0:
            raise BankingError("Deposit amount must be greater than zero.")
        self.balance = round(self.balance + amount, 2)
        self.record(f"Deposited ${amount:.2f}. Balance is now ${self.balance:.2f}")
        return self.balance

    def withdraw(self, amount: float) -> float:
        raise NotImplementedError

    def get_balance(self) -> float:
        return self.balance


@dataclass
class SavingsAccount(Account):
    minimum_balance: float = 0.0

    def __post_init__(self) -> None:
        super().__post_init__()
        self.minimum_balance = round(float(self.minimum_balance), 2)
        self.record(f"Savings minimum balance set to ${self.minimum_balance:.2f}")

    def withdraw(self, amount: float) -> float:
        amount = round(float(amount), 2)
        if amount <= 0:
            raise BankingError("Withdrawal amount must be greater than zero.")
        if self.balance - amount < self.minimum_balance:
            raise BankingError(
                f"Savings account cannot go below the minimum balance of ${self.minimum_balance:.2f}."
            )
        self.balance = round(self.balance - amount, 2)
        self.record(f"Withdrew ${amount:.2f}. Balance is now ${self.balance:.2f}")
        return self.balance


@dataclass
class CheckingAccount(Account):
    overdraft_limit: float = 0.0

    def __post_init__(self) -> None:
        super().__post_init__()
        self.overdraft_limit = round(float(self.overdraft_limit), 2)
        self.record(f"Checking overdraft limit set to ${self.overdraft_limit:.2f}")

    def withdraw(self, amount: float) -> float:
        amount = round(float(amount), 2)
        if amount <= 0:
            raise BankingError("Withdrawal amount must be greater than zero.")
        if self.balance - amount < -self.overdraft_limit:
            raise BankingError(
                f"Checking account overdraft limit is ${self.overdraft_limit:.2f}."
            )
        self.balance = round(self.balance - amount, 2)
        self.record(f"Withdrew ${amount:.2f}. Balance is now ${self.balance:.2f}")
        return self.balance


class BankSystem:
    def __init__(self) -> None:
        self._next_id = itertools.count(1001)
        self.accounts: dict[str, Account] = {}

    def create_account(
        self,
        account_type: str,
        owner: str,
        opening_balance: float,
        rule_value: float,
    ) -> Account:
        account_id = str(next(self._next_id))
        if account_type == "Savings":
            account: Account = SavingsAccount(owner, opening_balance, account_id=account_id, minimum_balance=rule_value)
        else:
            account = CheckingAccount(owner, opening_balance, account_id=account_id, overdraft_limit=rule_value)

        self.accounts[account_id] = account
        account.record(f"Registered in banking system as {account_type} account")
        return account

    def get_account(self, account_id: str) -> Account:
        try:
            return self.accounts[account_id]
        except KeyError as exc:
            raise BankingError("Select a valid account first.") from exc


class BankingApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Smart Banking System")
        self.geometry("1160x720")
        self.minsize(1040, 680)

        self.bank = BankSystem()
        self.users = {
            "admin": "1234",
            "banker": "bank123",
        }
        self.current_user: str | None = None

        self.configure(bg="#0f172a")
        self._setup_style()

        self.login_username_var = tk.StringVar()
        self.login_password_var = tk.StringVar()
        self.login_hint_var = tk.StringVar(value="Demo credentials: admin / 1234")

        self.account_type_var = tk.StringVar(value="Savings")
        self.owner_var = tk.StringVar()
        self.opening_balance_var = tk.StringVar(value="1000")
        self.rule_value_var = tk.StringVar(value="500")
        self.transaction_amount_var = tk.StringVar(value="100")
        self.balance_result_var = tk.StringVar(value="Select an account to view the balance.")
        self.status_var = tk.StringVar(value="Ready")

        self._show_login_screen()

    def _setup_style(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Root.TFrame", background="#0f172a")
        style.configure("Card.TFrame", background="#111827", relief="flat")
        style.configure("Header.TFrame", background="#111827")
        style.configure("Title.TLabel", background="#111827", foreground="#f8fafc", font=("Segoe UI", 24, "bold"))
        style.configure("Subtitle.TLabel", background="#111827", foreground="#94a3b8", font=("Segoe UI", 10))
        style.configure("CardTitle.TLabel", background="#111827", foreground="#cbd5e1", font=("Segoe UI", 10, "bold"))
        style.configure("CardValue.TLabel", background="#111827", foreground="#f8fafc", font=("Segoe UI", 16, "bold"))
        style.configure("Muted.TLabel", background="#111827", foreground="#94a3b8", font=("Segoe UI", 9))
        style.configure("TLabel", background="#111827", foreground="#e2e8f0")
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=(12, 8))
        style.configure("Accent.TButton", background="#2563eb", foreground="#ffffff")
        style.map("Accent.TButton", background=[("active", "#1d4ed8")])
        style.configure("Treeview", background="#0f172a", fieldbackground="#0f172a", foreground="#e2e8f0", rowheight=28)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

    def _clear_window(self) -> None:
        for child in self.winfo_children():
            child.destroy()

    def _show_login_screen(self) -> None:
        self._clear_window()
        login_shell = ttk.Frame(self, style="Root.TFrame", padding=24)
        login_shell.pack(fill="both", expand=True)

        card = ttk.Frame(login_shell, style="Card.TFrame", padding=28)
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.columnconfigure(1, weight=1)

        ttk.Label(card, text="Smart Banking System", style="Title.TLabel").grid(row=0, column=0, columnspan=2, sticky="w")
        ttk.Label(card, text="Login to access the banking dashboard.", style="Subtitle.TLabel").grid(row=1, column=0, columnspan=2, sticky="w", pady=(4, 18))

        ttk.Label(card, text="Username").grid(row=2, column=0, sticky="w", pady=6)
        ttk.Entry(card, textvariable=self.login_username_var, width=34).grid(row=2, column=1, sticky="ew", pady=6)

        ttk.Label(card, text="Password").grid(row=3, column=0, sticky="w", pady=6)
        ttk.Entry(card, textvariable=self.login_password_var, show="*", width=34).grid(row=3, column=1, sticky="ew", pady=6)

        button_row = ttk.Frame(card, style="Card.TFrame")
        button_row.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(16, 8))
        button_row.columnconfigure(0, weight=1)
        button_row.columnconfigure(1, weight=1)

        ttk.Button(button_row, text="Use Demo Login", command=self._fill_demo_login).grid(row=0, column=0, sticky="ew", padx=(0, 6))
        ttk.Button(button_row, text="Login", style="Accent.TButton", command=self._authenticate).grid(row=0, column=1, sticky="ew", padx=(6, 0))
        ttk.Label(
            card,
            textvariable=self.login_hint_var,
            style="Muted.TLabel",
        ).grid(row=5, column=0, columnspan=2, sticky="w", pady=(8, 0))

        self.bind("<Return>", lambda _event: self._authenticate())
        self.after(100, lambda: self.login_username_var.set("admin"))

    def _fill_demo_login(self) -> None:
        self.login_username_var.set("admin")
        self.login_password_var.set("1234")
        self.login_hint_var.set("Demo login filled. Click Login.")

    def _authenticate(self) -> None:
        username = self.login_username_var.get().strip().lower()
        password = self.login_password_var.get().strip()

        if username in self.users and self.users[username] == password:
            self.current_user = username
            self.login_password_var.set("")
            self._show_main_screen()
            return

        self.login_hint_var.set("Login failed. Try admin / 1234 or click Use Demo Login.")
        messagebox.showerror("Login Failed", "Invalid username or password. Use admin / 1234.")

    def _logout(self) -> None:
        self.current_user = None
        self.login_username_var.set("")
        self.login_password_var.set("")
        self._show_login_screen()

    def _show_main_screen(self) -> None:
        self._clear_window()
        self._build_ui()
        self.status_var.set(f"Logged in as {self.current_user}.")
        self._refresh_account_list()

    def _build_ui(self) -> None:
        container = ttk.Frame(self, style="Root.TFrame", padding=18)
        container.pack(fill="both", expand=True)

        header = ttk.Frame(container, style="Header.TFrame", padding=18)
        header.pack(fill="x")
        ttk.Label(header, text="Smart Banking System", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="Create accounts, deposit money, withdraw funds, check balances, and enforce savings/checking rules.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(6, 0))

        top_row = ttk.Frame(header, style="Header.TFrame")
        top_row.pack(fill="x", pady=(12, 0))
        ttk.Label(top_row, text=f"Signed in as: {self.current_user}", style="Muted.TLabel").pack(side="left")
        ttk.Button(top_row, text="Logout", command=self._logout).pack(side="right")

        cards = ttk.Frame(container, style="Root.TFrame")
        cards.pack(fill="x", pady=(16, 14))

        self.total_accounts_value = tk.StringVar(value="0")
        self.total_balance_value = tk.StringVar(value="$0.00")
        self.selected_account_value = tk.StringVar(value="None")

        self._create_card(cards, "Accounts", self.total_accounts_value, 0)
        self._create_card(cards, "Portfolio Balance", self.total_balance_value, 1)
        self._create_card(cards, "Selected Account", self.selected_account_value, 2)

        main = ttk.Frame(container, style="Root.TFrame")
        main.pack(fill="both", expand=True)
        main.columnconfigure(0, weight=1)
        main.columnconfigure(1, weight=1)
        main.rowconfigure(0, weight=1)

        left = ttk.Frame(main, style="Card.TFrame", padding=16)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        right = ttk.Frame(main, style="Card.TFrame", padding=16)
        right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        self._build_account_list(left)
        self._build_create_account_form(right)
        self._build_transaction_panel(right)

        footer = ttk.Frame(container, style="Header.TFrame", padding=(18, 12))
        footer.pack(fill="x", pady=(14, 0))
        ttk.Label(footer, textvariable=self.status_var, style="Muted.TLabel").pack(anchor="w")

    def _create_card(self, parent: ttk.Frame, title: str, value_var: tk.StringVar, column: int) -> None:
        card = ttk.Frame(parent, style="Card.TFrame", padding=16)
        card.grid(row=0, column=column, sticky="nsew", padx=8)
        parent.columnconfigure(column, weight=1)
        ttk.Label(card, text=title, style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(card, textvariable=value_var, style="CardValue.TLabel").pack(anchor="w", pady=(6, 0))

    def _build_account_list(self, parent: ttk.Frame) -> None:
        ttk.Label(parent, text="Accounts", style="CardTitle.TLabel").pack(anchor="w")
        columns = ("id", "owner", "type", "balance")
        self.account_tree = ttk.Treeview(parent, columns=columns, show="headings", height=11)
        for column, heading, width in [
            ("id", "ID", 80),
            ("owner", "Owner", 170),
            ("type", "Type", 110),
            ("balance", "Balance", 110),
        ]:
            self.account_tree.heading(column, text=heading)
            self.account_tree.column(column, width=width, anchor="w")
        self.account_tree.pack(fill="both", expand=True, pady=(10, 10))
        self.account_tree.bind("<<TreeviewSelect>>", self._on_account_selected)

        button_row = ttk.Frame(parent, style="Card.TFrame")
        button_row.pack(fill="x")
        ttk.Button(button_row, text="Refresh", command=self._refresh_account_list).pack(side="left")
        ttk.Button(button_row, text="Show Balance", style="Accent.TButton", command=self._show_balance).pack(side="left", padx=(10, 0))

        self.history_box = tk.Text(parent, height=10, bg="#0b1220", fg="#e2e8f0", insertbackground="#e2e8f0", relief="flat", wrap="word")
        self.history_box.pack(fill="both", expand=True, pady=(12, 0))

    def _build_create_account_form(self, parent: ttk.Frame) -> None:
        form = ttk.Frame(parent, style="Card.TFrame")
        form.pack(fill="x")
        ttk.Label(form, text="Create Account", style="CardTitle.TLabel").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))

        ttk.Label(form, text="Account Type").grid(row=1, column=0, sticky="w", pady=4)
        type_box = ttk.Combobox(form, textvariable=self.account_type_var, values=("Savings", "Checking"), state="readonly")
        type_box.grid(row=1, column=1, sticky="ew", pady=4)
        type_box.bind("<<ComboboxSelected>>", self._sync_rule_label)

        ttk.Label(form, text="Owner Name").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Entry(form, textvariable=self.owner_var).grid(row=2, column=1, sticky="ew", pady=4)

        ttk.Label(form, text="Opening Balance").grid(row=3, column=0, sticky="w", pady=4)
        ttk.Entry(form, textvariable=self.opening_balance_var).grid(row=3, column=1, sticky="ew", pady=4)

        self.rule_label = ttk.Label(form, text="Minimum Balance")
        self.rule_label.grid(row=4, column=0, sticky="w", pady=4)
        ttk.Entry(form, textvariable=self.rule_value_var).grid(row=4, column=1, sticky="ew", pady=4)

        ttk.Button(form, text="Create Account", style="Accent.TButton", command=self._create_account).grid(row=5, column=0, columnspan=2, sticky="ew", pady=(12, 2))
        form.columnconfigure(1, weight=1)
        self._sync_rule_label()

    def _build_transaction_panel(self, parent: ttk.Frame) -> None:
        panel = ttk.Frame(parent, style="Card.TFrame")
        panel.pack(fill="x", pady=(18, 0))
        ttk.Label(panel, text="Transactions", style="CardTitle.TLabel").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))

        ttk.Label(panel, text="Amount").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Entry(panel, textvariable=self.transaction_amount_var).grid(row=1, column=1, sticky="ew", pady=4)

        ttk.Button(panel, text="Deposit", command=self._deposit).grid(row=2, column=0, sticky="ew", pady=(10, 4))
        ttk.Button(panel, text="Withdraw", command=self._withdraw).grid(row=2, column=1, sticky="ew", pady=(10, 4))
        ttk.Button(panel, text="Check Balance", style="Accent.TButton", command=self._show_balance).grid(row=3, column=0, columnspan=2, sticky="ew", pady=(10, 0))

        ttk.Label(panel, textvariable=self.balance_result_var, style="Muted.TLabel", wraplength=430, justify="left").grid(row=4, column=0, columnspan=2, sticky="w", pady=(14, 0))
        panel.columnconfigure(1, weight=1)

    def _sync_rule_label(self, _event: tk.Event | None = None) -> None:
        account_type = self.account_type_var.get()
        self.rule_label.configure(text="Minimum Balance" if account_type == "Savings" else "Overdraft Limit")
        self.rule_value_var.set("500" if account_type == "Savings" else "1000")

    def _parse_amount(self, value: str, field_name: str) -> float:
        try:
            amount = float(value)
        except ValueError as exc:
            raise BankingError(f"{field_name} must be a number.") from exc
        return round(amount, 2)

    def _selected_account_id(self) -> str:
        selection = self.account_tree.selection()
        if not selection:
            raise BankingError("Please select an account from the list.")
        return self.account_tree.item(selection[0], "values")[0]

    def _create_account(self) -> None:
        try:
            owner = self.owner_var.get().strip()
            if not owner:
                raise BankingError("Owner name is required.")

            opening_balance = self._parse_amount(self.opening_balance_var.get(), "Opening balance")
            rule_value = self._parse_amount(self.rule_value_var.get(), self.rule_label.cget("text"))
            if opening_balance < 0:
                raise BankingError("Opening balance cannot be negative.")
            if rule_value < 0:
                raise BankingError("Rule value cannot be negative.")

            account = self.bank.create_account(self.account_type_var.get(), owner, opening_balance, rule_value)
            self.status_var.set(f"Created {self.account_type_var.get()} account {account.account_id} for {owner}.")
            self.balance_result_var.set(f"Account {account.account_id} created successfully.")
            self.owner_var.set("")
            self._refresh_account_list(select_id=account.account_id)
        except BankingError as exc:
            messagebox.showerror("Create Account", str(exc))

    def _deposit(self) -> None:
        self._run_transaction("deposit")

    def _withdraw(self) -> None:
        self._run_transaction("withdraw")

    def _run_transaction(self, action: str) -> None:
        try:
            account = self.bank.get_account(self._selected_account_id())
            amount = self._parse_amount(self.transaction_amount_var.get(), "Transaction amount")
            if action == "deposit":
                new_balance = account.deposit(amount)
                verb = "Deposited"
            else:
                new_balance = account.withdraw(amount)
                verb = "Withdrew"

            self.status_var.set(f"{verb} ${amount:.2f} on account {account.account_id}.")
            self.balance_result_var.set(f"Account {account.account_id} balance: ${new_balance:.2f}")
            self._refresh_account_list(select_id=account.account_id)
            self._show_history(account)
        except BankingError as exc:
            messagebox.showerror("Transaction", str(exc))

    def _show_balance(self) -> None:
        try:
            account = self.bank.get_account(self._selected_account_id())
            self.balance_result_var.set(
                f"{account.owner}'s account ({account.account_id}) balance is ${account.get_balance():.2f}."
            )
            self.status_var.set(f"Checked balance for account {account.account_id}.")
            self._show_history(account)
        except BankingError as exc:
            messagebox.showerror("Check Balance", str(exc))

    def _show_history(self, account: Account) -> None:
        self.history_box.delete("1.0", tk.END)
        self.history_box.insert(tk.END, f"Account {account.account_id} - {account.owner}\n\n")
        self.history_box.insert(tk.END, "\n".join(reversed(account.history[-12:])))

    def _refresh_account_list(self, select_id: str | None = None) -> None:
        for item in self.account_tree.get_children():
            self.account_tree.delete(item)

        total_balance = 0.0
        for account in self.bank.accounts.values():
            total_balance += account.balance
            account_type = account.__class__.__name__.replace("Account", "")
            self.account_tree.insert(
                "",
                tk.END,
                values=(account.account_id, account.owner, account_type, f"${account.balance:.2f}"),
            )

        self.total_accounts_value.set(str(len(self.bank.accounts)))
        self.total_balance_value.set(f"${total_balance:.2f}")

        if select_id is not None:
            for item in self.account_tree.get_children():
                values = self.account_tree.item(item, "values")
                if values and values[0] == select_id:
                    self.account_tree.selection_set(item)
                    self.account_tree.focus(item)
                    account = self.bank.get_account(select_id)
                    self._show_history(account)
                    self._update_selected_account_card(account)
                    break

        if not self.bank.accounts:
            self.selected_account_value.set("None")
            self.history_box.delete("1.0", tk.END)
            self.history_box.insert(tk.END, "No accounts yet. Create one to begin.")

    def _update_selected_account_card(self, account: Account) -> None:
        self.selected_account_value.set(f"{account.account_id} | {account.owner} | ${account.balance:.2f}")

    def _on_account_selected(self, _event: tk.Event) -> None:
        try:
            account = self.bank.get_account(self._selected_account_id())
        except BankingError:
            return
        self._update_selected_account_card(account)
        self._show_history(account)


def main() -> None:
    app = BankingApp()
    app.mainloop()


if __name__ == "__main__":
    main()