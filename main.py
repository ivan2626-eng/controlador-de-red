import ipaddress
import os
import subprocess
import tkinter as tk
import webbrowser
from tkinter import messagebox, simpledialog, ttk

from scanner import get_local_network, scan_network
from wol import send_wol


class NetworkControllerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Controlador de Dispositivos de Red")
        self.geometry("920x560")
        self.minsize(760, 460)

        top = ttk.Frame(self, padding=10)
        top.pack(fill="x")

        ttk.Label(top, text="Red:").pack(side="left")
        self.network_var = tk.StringVar(value=get_local_network())
        ttk.Entry(top, textvariable=self.network_var, width=24).pack(
            side="left", padx=(6, 10)
        )
        ttk.Button(top, text="Escanear", command=self.start_scan).pack(side="left")
        ttk.Button(top, text="Reescanear", command=self.start_scan).pack(
            side="left", padx=6
        )

        columns = ("ip", "mac", "host", "services")
        self.tree = ttk.Treeview(
            self, columns=columns, show="headings", height=18
        )
        headings = {
            "ip": "Dirección IP",
            "mac": "MAC",
            "host": "Nombre",
            "services": "Servicios",
        }
        widths = {"ip": 150, "mac": 180, "host": 220, "services": 300}
        for column in columns:
            self.tree.heading(column, text=headings[column])
            self.tree.column(column, width=widths[column], anchor="w")
        self.tree.pack(fill="both", expand=True, padx=10)

        actions = ttk.Frame(self, padding=10)
        actions.pack(fill="x")
        ttk.Button(actions, text="Ping", command=self.ping_selected).pack(
            side="left"
        )
        ttk.Button(actions, text="Encender (WoL)", command=self.wake_selected).pack(
            side="left", padx=6
        )
        ttk.Button(actions, text="Abrir panel web", command=self.open_web_panel).pack(
            side="left"
        )
        ttk.Button(actions, text="SSH", command=self.open_ssh).pack(
            side="left", padx=6
        )

        self.status_var = tk.StringVar(value="Listo")
        ttk.Label(self, textvariable=self.status_var, anchor="w").pack(
            fill="x", padx=10, pady=(0, 8)
        )

    def start_scan(self):
        network = self.network_var.get().strip()
        try:
            ipaddress.ip_network(network, strict=False)
        except ValueError as exc:
            messagebox.showerror("Red no válida", str(exc))
            return

        for item in self.tree.get_children():
            self.tree.delete(item)
        self.status_var.set("Escaneando...")
        self.update_idletasks()

        try:
            devices = scan_network(network)
        except Exception as exc:
            messagebox.showerror("Error de escaneo", str(exc))
            self.status_var.set("Error")
            return

        for device in devices:
            self.tree.insert(
                "",
                "end",
                values=(
                    device["ip"],
                    device["mac"],
                    device["host"],
                    ", ".join(device["services"]),
                ),
            )
        self.status_var.set(f"{len(devices)} dispositivo(s) encontrado(s)")

    def selected_ip(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Selecciona un dispositivo", "Elige una fila primero.")
            return None
        return str(self.tree.item(selection[0], "values")[0])

    def ping_selected(self):
        ip = self.selected_ip()
        if not ip:
            return
        param = "-n" if os.name == "nt" else "-c"
        try:
            result = subprocess.run(
                ["ping", param, "1", ip],
                capture_output=True,
                text=True,
                timeout=5,
                check=False,
            )
            if result.returncode == 0:
                messagebox.showinfo("Ping", f"{ip} responde.")
            else:
                messagebox.showwarning("Ping", f"{ip} no responde.")
        except (OSError, subprocess.TimeoutExpired) as exc:
            messagebox.showerror("Ping", str(exc))

    def wake_selected(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Selecciona un dispositivo", "Elige una fila primero.")
            return
        mac = str(self.tree.item(selection[0], "values")[1])
        try:
            send_wol(mac)
            messagebox.showinfo("Wake-on-LAN", f"Paquete enviado a {mac}.")
        except (ValueError, OSError) as exc:
            messagebox.showerror("Wake-on-LAN", str(exc))

    def open_web_panel(self):
        ip = self.selected_ip()
        if not ip:
            return
        selection = self.tree.selection()
        services = str(self.tree.item(selection[0], "values")[3]).lower()
        if "https" in services:
            webbrowser.open(f"https://{ip}")
        elif "http" in services:
            webbrowser.open(f"http://{ip}")
        else:
            webbrowser.open(f"http://{ip}")

    def open_ssh(self):
        ip = self.selected_ip()
        if not ip:
            return
        user = simpledialog.askstring(
            "Conexión SSH", "Usuario (puedes dejarlo vacío):"
        )
        if user is None:
            return
        target = f"{user}@{ip}" if user.strip() else ip

        if os.name == "nt":
            command = ["cmd", "/c", "start", "ssh", target]
        elif os.name == "posix":
            terminals = [
                ["gnome-terminal", "--", "ssh", target],
                ["konsole", "-e", "ssh", target],
                ["xterm", "-e", "ssh", target],
            ]
            command = next(
                (term for term in terminals if subprocess.call(
                    ["which", term[0]],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                ) == 0),
                ["ssh", target],
            )
        else:
            command = ["ssh", target]

        try:
            subprocess.Popen(command)
        except OSError as exc:
            messagebox.showerror("SSH", f"No se pudo iniciar SSH: {exc}")


if __name__ == "__main__":
    app = NetworkControllerApp()
    app.mainloop()
