import customtkinter as ctk
from typing import NamedTuple
import numpy as np

from bits_app.src.update import Tab as UpdateGui
from bits_app.src.time import Tab as TimeGui
from bits_app.src.space import Tab as SpaceGui

class bits_app():
    def __init__(self):
        # create tkinter window
        self.root_tk = ctk.CTk(baseName="Baguette In The Sky")
        self.root_tk.title("Baguette In The Sky")
        self.root_tk.geometry("1100x1200")

        self.tabview = ctk.CTkTabview(self.root_tk)
        self.tabview.pack(fill="both", anchor="center", expand=True, padx=10, pady=10)

        self.tabview.add("Modules")
        self.tabview.add("Time")
        self.tabview.add("Space")

        # Update
        self.UpdateTab = UpdateGui()
        self.UpdateTab.pack(self.tabview.tab("Modules"))

        # Time
        self.TimeTab = TimeGui()
        self.TimeTab.pack(self.tabview.tab("Time"))

        # Space
        self.SpaceTab = SpaceGui(get_time=self.get_time, set_time=self.configure_time)
        self.SpaceTab.pack(self.tabview.tab("Space"))

        self.tabview.set("Modules")

    def get_time(self) -> np.datetime64:
        return self.TimeTab.time

    def get_position(self) -> NamedTuple:
        return self.SpaceTab.position

    def mainloop(self):
        self.root_tk.mainloop()

    def configure_time(self):
        self.tabview.set("Time")

if __name__ == "__main__":
    bits_app().mainloop()