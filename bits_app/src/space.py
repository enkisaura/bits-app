import customtkinter as ctk
import tkintermapview

import bits

class Tab:
    def __init__(self):
        self.position = (50.6242, 3.0694)

    ##################################################################################################################
    ## Window init
    def pack(self, Root):
        # Create frame
        self.MainFrame = ctk.CTkFrame(master=Root)
        self.MainFrame.pack(fill="both", expand=True, anchor="center") # Pack

        # Set position frame
        self.position_frame = ctk.CTkFrame(master=self.MainFrame)
        self.position_frame.pack(side="left", anchor="n")
        self.set_position_frame(self.position_frame)

        # Set map
        self.map_frame = ctk.CTkFrame(master=self.MainFrame)
        self.map_frame.pack(side="right", fill="both", expand=True)
        self.set_map(self.map_frame)

    def set_map(self, frame):
        self.map = tkintermapview.TkinterMapView(frame)
        self.map.pack(fill="both", expand=True)
        self.map.set_user_agent("BITS_GUI")
        self.map.set_zoom(12)
        self.map.set_position(*self.position)

        # Add center mark
        for largeur, hauteur in ((20, 2), (2, 20)):
            trait = ctk.CTkFrame(frame, width=largeur, height=hauteur,
                                 fg_color="red", corner_radius=0)
            trait.place(relx=0.5, rely=0.5, anchor="center")

    def set_position_frame(self, frame):
        self.lat_var = ctk.StringVar(value="lat")
        self.lat_ent = ctk.CTkEntry(frame, textvariable=self.lat_var, width=100)
        self.lat_ent .grid(column=0, row=0)

        self.lon_var = ctk.StringVar(value="lon")
        self.lon_ent = ctk.CTkEntry(frame, textvariable=self.lon_var, width=100)
        self.lon_ent.grid(column=1, row=0)

        self.update_btn = ctk.CTkButton(frame, text="Update", command=self.update)
        self.update_btn.grid(column=0, row=2, columnspan=2, padx=5, pady=5)

    def update(self):
        self.position = self.map.get_position()

        self.lat_var.set(self.position[0])
        self.lon_var.set(self.position[1])


    def afficher_position(self):
        lat, lon = self.map.get_position()
        print(f"{lat:.6f}, {lon:.6f}")


