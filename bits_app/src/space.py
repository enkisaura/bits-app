import customtkinter as ctk
import tkintermapview

import bits

DEFAULT_WIDTH = 150

class Tab:
    def __init__(self, get_time, set_time):
        self.position = (50.6242, 3.0694)
        self.get_time = get_time
        self.set_time = set_time

        self.entry_dict = {}

    ##################################################################################################################
    ## Window init
    def pack(self, Root):
        # Create frame
        self.MainFrame = ctk.CTkFrame(master=Root)
        self.MainFrame.pack(fill="both", expand=True, anchor="center") # Pack


        ## Set position frame
        # Create frame
        self.position_frame = ctk.CTkFrame(master=self.MainFrame)
        self.position_frame.pack(side="top", anchor="center", padx=10, pady=10)

        # Populate frame
        self.lla_window(self.position_frame).grid(column=0, row=0, padx=(10, 5), pady=(10, 5))
        self.ecef_window(self.position_frame).grid(column=1, row=0, columnspan=2, padx=(5, 10), pady=(10, 5))
        self.eci_window(self.position_frame).grid(column=0, row=1, columnspan=2, padx=(10, 5), pady=(5, 10), sticky="w")

        self.update_btn = ctk.CTkButton(self.position_frame, text="Update", command=self.update, height=70, width=200)
        self.update_btn.grid(column=2, row=1, padx=(5, 10), pady=(5, 10))


        ## Set map
        # Create frame
        self.map_frame = ctk.CTkFrame(master=self.MainFrame)
        self.map_frame.pack(side="bottom", fill="both", expand=True, padx=10, pady=10)

        # Populate frame
        self.map_window(self.map_frame)

    # Map
    def map_window(self, frame):
        self.map = tkintermapview.TkinterMapView(frame)
        self.map.pack(fill="both", expand=True)
        self.map.set_user_agent("BITS_GUI")
        self.map.set_zoom(15)
        self.map.set_position(*self.position)

        # Add center mark
        for largeur, hauteur in ((40, 2), (2, 40)):
            trait = ctk.CTkFrame(frame, width=largeur, height=hauteur,
                                 fg_color="red", bg_color="red", corner_radius=0)
            trait.place(relx=0.5, rely=0.5, anchor="center")

    # Position
    # LLA
    def lla_window(self, Root):
        self.lla_frame = ctk.CTkFrame(master=Root)

        self.entry_dict["lla"] = {}

        # Lat
        self.lla_format(self.lla_frame, bind_dict="lla", value_name="Lat (deg)", row=0, col=0)

        # Lon
        self.lla_format(self.lla_frame, bind_dict="lla", value_name="Lon (deg)", row=0, col=2)

        # Alt
        self.lla_format(self.lla_frame, bind_dict="lla", value_name="Alt (m)", row=0, col=4)

        return self.lla_frame

    def lla_format(self, Root, bind_dict, value_name, row=0, col=0, columnspan=1, width=DEFAULT_WIDTH, pad=10):
        # Dict
        self.entry_dict[bind_dict][value_name] = {}
        local_dict = self.entry_dict[bind_dict][value_name]

        # Label
        local_dict["lbl"] = ctk.CTkLabel(Root, text=value_name, width=width)
        local_dict["lbl"].grid(column=col, row=row, padx=pad, pady=(pad, 0))

        # Entry/Var
        local_dict["var"] = ctk.StringVar(value=bind_dict)
        local_dict["ent"] = ctk.CTkEntry(Root, textvariable=local_dict["var"], width=width)
        local_dict["ent"].grid(column=col, row=row+1, columnspan=columnspan, padx=pad, pady=(0, pad))


    # ECEF
    def ecef_window(self, Root):
        pad = 10
        self.ecef_frame = ctk.CTkFrame(master=Root)

        self.entry_dict["ecef"] = {}
        local_dict = self.entry_dict["ecef"]

        # Title
        local_dict["lbl"] = ctk.CTkLabel(self.ecef_frame, text="ECEF")
        local_dict["lbl"].grid(column=0, row=0, columnspan=3,  padx=pad, pady=pad)

        # X
        local_dict["X"] = {}
        local_dict["X"]["var"] = ctk.StringVar(value="X")
        local_dict["X"]["ent"] = ctk.CTkEntry(self.ecef_frame, textvariable=local_dict["X"]["var"], width=DEFAULT_WIDTH)
        local_dict["X"]["ent"].grid(column=0, row=1, padx=pad, pady=(0, pad))

        # Y
        local_dict["Y"] = {}
        local_dict["Y"]["var"] = ctk.StringVar(value="Y")
        local_dict["Y"]["ent"] = ctk.CTkEntry(self.ecef_frame, textvariable=local_dict["Y"]["var"], width=DEFAULT_WIDTH)
        local_dict["Y"]["ent"].grid(column=1, row=1, padx=pad, pady=(0, pad))

        # Z
        local_dict["Z"] = {}
        local_dict["Z"]["var"] = ctk.StringVar(value="Z")
        local_dict["Z"]["ent"] = ctk.CTkEntry(self.ecef_frame, textvariable=local_dict["Z"]["var"], width=DEFAULT_WIDTH)
        local_dict["Z"]["ent"].grid(column=2, row=1, padx=pad, pady=(0, pad))

        return self.ecef_frame

    # ECI
    def eci_window(self, Root):
        pad = 10
        self.eci_frame = ctk.CTkFrame(master=Root)

        self.entry_dict["eci"] = {}
        local_dict = self.entry_dict["eci"]

        # Title
        local_dict["lbl"] = ctk.CTkLabel(self.eci_frame, text="ECI")
        local_dict["lbl"].grid(column=0, row=0, columnspan=3,  padx=pad, pady=pad)

        # X
        local_dict["X"] = {}
        local_dict["X"]["var"] = ctk.StringVar(value="X")
        local_dict["X"]["ent"] = ctk.CTkEntry(self.eci_frame, textvariable=local_dict["X"]["var"], width=DEFAULT_WIDTH)
        local_dict["X"]["ent"].grid(column=0, row=1, padx=pad, pady=(0, pad))

        # Y
        local_dict["Y"] = {}
        local_dict["Y"]["var"] = ctk.StringVar(value="Y")
        local_dict["Y"]["ent"] = ctk.CTkEntry(self.eci_frame, textvariable=local_dict["Y"]["var"], width=DEFAULT_WIDTH)
        local_dict["Y"]["ent"].grid(column=1, row=1, padx=pad, pady=(0, pad))

        # Z
        local_dict["Z"] = {}
        local_dict["Z"]["var"] = ctk.StringVar(value="Z")
        local_dict["Z"]["ent"] = ctk.CTkEntry(self.eci_frame, textvariable=local_dict["Z"]["var"], width=DEFAULT_WIDTH)
        local_dict["Z"]["ent"].grid(column=2, row=1, padx=pad, pady=(0, pad))

        # Time button
        self.set_time_btn = ctk.CTkButton(self.eci_frame, height=70, text="Set time", command=self.set_time)
        self.set_time_btn.grid(column=3, row=0, rowspan=2, padx=(0, pad), pady=pad)

        return self.eci_frame

    def update(self):
        #self.position = self.map.get_position()

        #self.lat_var.set(self.position[0])
        #self.lon_var.set(self.position[1])
        lat = float(self.lat_var.get())
        lon = float(self.lon_var.get())

        self.map.set_position(lat, lon)


    def afficher_position(self):
        lat, lon = self.map.get_position()
        print(f"{lat:.6f}, {lon:.6f}")


