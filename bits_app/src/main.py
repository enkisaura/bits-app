import customtkinter as ctk
import numpy as np

from bits_app.src.update import Tab as UpdateGui
from bits_app.src.time import Tab as TimeGui
from bits_app.src.space import Tab as SpaceGui
from bits_app.src.space import ECEFCoordinates
from bits_app.src.raw import Tab as RawGui

class bits_app():
    def __init__(self):
        # create tkinter window
        self.root_tk = ctk.CTk(baseName="Baguette In The Sky")
        self.root_tk.title("Baguette In The Sky")
        self.root_tk.geometry("1100x1200")

        self.tabview = ctk.CTkTabview(self.root_tk)
        self.tabview.pack(fill="both", anchor="center", expand=True, padx=10, pady=10)

        # Update
        self.UpdateTab = UpdateGui()
        self.tabview.add("Modules")
        self.UpdateTab.pack(self.tabview.tab("Modules"))

        # Time
        self.TimeTab = TimeGui()
        self.tabview.add("Time")
        self.TimeTab.pack(self.tabview.tab("Time"))

        # Space
        self.SpaceTab = SpaceGui(get_time=self.get_time, configure_time=self.configure_time)
        self.tabview.add("Position")
        self.SpaceTab.pack(self.tabview.tab("Position"))

        # Raw
        self.RawTab = RawGui(bits_time_setter = self.set_time)
        self.tabview.add("Measurements")
        self.RawTab.pack(self.tabview.tab("Measurements"))

        self.tabview.set("Modules")

    ## Time
    def get_time(self) -> np.datetime64:
        return self.TimeTab.time

    def set_time(self, time: np.datetime64):
        self.TimeTab.time = time
        self.TimeTab.update()
        self.SpaceTab.update()

    def configure_time(self):
        self.tabview.set("Time")

    ## Position
    def get_position(self) -> ECEFCoordinates:
        return self.SpaceTab.position

    def set_position(self, position: ECEFCoordinates):
        self.SpaceTab.position = position
        self.SpaceTab.update()

    def configure_position(self):
        self.tabview.set("Position")


    def mainloop(self):
        self.root_tk.mainloop()


def main():
    bits_app().mainloop()

if __name__ == "__main__":
    bits_app().mainloop()