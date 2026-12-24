import customtkinter as ctk

from bits_app.src.time import Tab as TimeGui
from bits_app.src.update import Tab as UpdateGui

def bits_app():
    # create tkinter window
    root_tk = ctk.CTk(baseName="Baguette In The Sky")
    root_tk.title("Baguette In The Sky")

    tabview = ctk.CTkTabview(root_tk)
    tabview.pack(fill="both", expand=True, padx=10, pady=10)

    tabview.add("Update")
    tabview.add("Time")
    tabview.add("Space")

    # Update
    UpdateTab = UpdateGui()
    UpdateTab.pack(tabview.tab("Update"))

    # Time
    TimeTab = TimeGui()
    TimeTab.pack(tabview.tab("Time"))

    tabview.set("Update")

    root_tk.mainloop()

if __name__ == "__main__":
    bits_app()