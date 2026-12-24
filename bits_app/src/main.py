import customtkinter as ctk

from bits_app.src.update import Tab as UpdateGui
from bits_app.src.time import Tab as TimeGui
from bits_app.src.space import Tab as SpaceGui

def bits_app():
    # create tkinter window
    root_tk = ctk.CTk(baseName="Baguette In The Sky")
    root_tk.title("Baguette In The Sky")
    root_tk.geometry("1100x1200")

    tabview = ctk.CTkTabview(root_tk)
    tabview.pack(fill="both", anchor="center", expand=True, padx=10, pady=10)

    tabview.add("Modules")
    tabview.add("Time")
    tabview.add("Space")

    # Update
    UpdateTab = UpdateGui()
    UpdateTab.pack(tabview.tab("Modules"))

    # Time
    TimeTab = TimeGui()
    TimeTab.pack(tabview.tab("Time"))

    # Space
    SpaceTab = SpaceGui()
    SpaceTab.pack(tabview.tab("Space"))

    tabview.set("Modules")

    root_tk.mainloop()

if __name__ == "__main__":
    bits_app()