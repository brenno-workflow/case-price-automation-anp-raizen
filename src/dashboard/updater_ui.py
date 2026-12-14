import threading
import tkinter as tk
from tkinter import messagebox

from services.update import run_update
from dashboard.config import COLORS

def configure_update_button(parent, root, on_complete):

    def start_update():

        button.config(
            state="disabled",
            text="Atualizando..."
        )

        status_label.config(
            text="Coletando e processando dados da ANP...",
            fg=COLORS["secondary"]
        )

        def execute_update():

            try:

                result = run_update()

                root.after(
                    0,
                    lambda: finish_update(
                        result=result
                    )
                )

            except Exception as error:

                root.after(
                    0,
                    lambda: finish_update(
                        error=error
                    )
                )

        threading.Thread(
            target=execute_update,
            daemon=True
        ).start()

    def finish_update(result=None, error=None):

        button.config(
            state="normal",
            text="Atualizar dados"
        )

        if error:

            status_label.config(
                text="Falha na atualização.",
                fg=COLORS["danger"]
            )

            messagebox.showerror(
                "Erro na atualização",
                str(error)
            )

            return

        status_label.config(
            text="Atualização concluída.",
            fg=COLORS["primary"]
        )

        on_complete()

        messagebox.showinfo(
            "Atualização",
            str(result) if result else "Processo de atualização concluído."
        )

    button = tk.Button(
        parent,
        text="Atualizar dados",
        command=start_update,
        bg=COLORS["primary"],
        fg=COLORS["text"],
        activebackground=COLORS["primary_hover"],
        activeforeground=COLORS["text"],
        relief="flat",
        padx=20,
        pady=10,
        cursor="hand2",
        font=("Arial", 10, "bold")
    )

    button.pack(side="right")

    status_label = tk.Label(
        parent,
        text="",
        bg=COLORS["background"],
        fg=COLORS["secondary"],
        font=("Arial", 9)
    )

    status_label.pack(side="right", padx=15)

    return button