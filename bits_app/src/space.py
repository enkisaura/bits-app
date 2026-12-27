import customtkinter as ctk
import tkintermapview
from typing import NamedTuple, Literal
import numpy as np
from warnings import warn

import bits

DEFAULT_WIDTH = 150

class ECEFCoordinates(NamedTuple):
    """
    Earth Centered Earth Fixed (ECEF) position coordinates in meters
    """
    X: np.ndarray
    Y: np.ndarray
    Z: np.ndarray


class MockMapEntry:
    def __init__(self, mapview, value: Literal["Lat", "Lon"]):
        self.mapview = mapview
        self.value = value

    def get(self):
        position = self.mapview.get_position()

        if self.value == "Lat":
            return position[0]
        elif self.value == "Lon":
            return position[1]
        else:
            warn(f"MockMapEntry unkown value: {self.value}")
            return None


class Tab:
    def __init__(self, get_time, configure_time):
        self.position = ECEFCoordinates(np.array(4048608.599), np.array(217100.840), np.array(4907135.648))

        self.get_time = get_time
        self.configure_time = configure_time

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
        in_pad=5
        out_pad=10

        # LLA
        lla_frame = self.position_window(self.position_frame, "LLA (deg, m)", value_name_list=["Lat", "Lon", "Alt"],
                                         out_pad=out_pad, in_pad=in_pad, lbl_width=50, ent_width=150)
        lla_frame.grid(column=0, row=0, rowspan=2, padx=out_pad, pady=out_pad)

        # ECEF
        ecef_frame = self.position_window(self.position_frame, "ECEF (m)",
                                          out_pad=out_pad, in_pad=in_pad, lbl_width=20, ent_width=250)
        ecef_frame.grid(column=1, row=0, rowspan=2, padx=out_pad, pady=out_pad)

        # ECI
        eci_frame = self.position_window(self.position_frame, "ECI (m), depends on time",
                                          out_pad=out_pad, in_pad=in_pad, lbl_width=20, ent_width=250)
        eci_frame.grid(column=2, row=0, rowspan=2, padx=out_pad, pady=out_pad)

        # Button
        button_height = 70
        # Update button
        self.update_btn = ctk.CTkButton(self.position_frame, text="Update", command=self.find_culprit,
                                        height=button_height)
        self.update_btn.grid(column=3, row=0, padx=out_pad, pady=(in_pad, out_pad))

        # Set time button
        self.set_time_btn = ctk.CTkButton(self.position_frame, text="Set time", command=self.configure_time,
                                          height=button_height)
        self.set_time_btn.grid(column=3, row=1, padx=out_pad, pady=(out_pad, in_pad))


        ## Set map
        # Create frame
        self.map_frame = ctk.CTkFrame(master=self.MainFrame)
        self.map_frame.pack(side="bottom", fill="both", expand=True, padx=10, pady=10)

        # Populate frame
        self.map_window(self.map_frame)

        # Update
        self.update()

    # Map
    def map_window(self, frame):
        # Dict
        self.entry_dict["map"] = {}
        local_dict = self.entry_dict["map"]

        local_dict["mapview"] = tkintermapview.TkinterMapView(frame)
        local_dict["mapview"].pack(fill="both", expand=True)
        local_dict["mapview"].set_user_agent("BITS_GUI")
        local_dict["mapview"].set_zoom(15)

        # Add center mark
        for largeur, hauteur in ((40, 2), (2, 40)):
            trait = ctk.CTkFrame(frame, width=largeur, height=hauteur,
                                 fg_color="red", bg_color="red", corner_radius=0)
            trait.place(relx=0.5, rely=0.5, anchor="center")

        # Set mock entry
        local_dict["Lat"] = {}
        local_dict["Lat"]["ent"] = MockMapEntry(mapview=local_dict["mapview"], value="Lat")
        local_dict["Lon"] = {}
        local_dict["Lon"]["ent"] = MockMapEntry(mapview=local_dict["mapview"], value="Lon")


    # Position
    def position_window(self, Root, space_system, value_name_list=("X", "Y", "Z"),
                        lbl_width=DEFAULT_WIDTH, ent_width=DEFAULT_WIDTH, out_pad=10, in_pad=5):
        # Dict
        self.entry_dict[space_system] = {}
        local_dict = self.entry_dict[space_system]

        # Frame
        local_frame = ctk.CTkFrame(master=Root)
        local_dict["frame"] = local_frame

        # Title
        local_dict["lbl"] = ctk.CTkLabel(local_frame, text=space_system)
        local_dict["lbl"].grid(column=0, row=0, columnspan=2)

        # Entries
        for row, var_name in enumerate(value_name_list):
            self.position_format(local_frame, local_dict, var_name, row=row+1, lbl_width=lbl_width, ent_width=ent_width,
                                 out_pad=out_pad, in_pad=in_pad)

        return local_frame

    def position_format(self, Root, dict, value_name, row=0, col=0,
                        lbl_width=DEFAULT_WIDTH, ent_width=DEFAULT_WIDTH, out_pad=10, in_pad=5):
        # Dict
        dict[value_name] = {}
        local_dict = dict[value_name]

        # Label
        local_dict["lbl"] = ctk.CTkLabel(Root, text=value_name, width=lbl_width)
        local_dict["lbl"].grid(column=col, row=row, sticky="e", padx=(out_pad, in_pad), pady=in_pad)

        # Entry/Var
        local_dict["var"] = ctk.StringVar(value=value_name)
        local_dict["ent"] = ctk.CTkEntry(Root, textvariable=local_dict["var"], width=ent_width)
        local_dict["ent"].grid(column=col+1, row=row, padx=(in_pad, out_pad), pady=in_pad)


    ##################################################################################################################
    ## Update time
    def find_culprit(self):
        for space_system in self.entry_dict:
            for value_type in self.entry_dict[space_system]:
                local_dict = self.entry_dict[space_system][value_type]
                if type(local_dict) == dict:
                    if "ent" in local_dict.keys() and "value" in local_dict.keys():
                        if local_dict["value"] != local_dict["ent"].get():
                            self.user_update(space_system)
                            return None

        self.update() # If nothing changed, its probably just a time update


    def user_update(self, space_system):
        # Sec format
        if space_system == "map":
            # Read input
            lat = self.entry_dict["map"]["Lat"]["ent"].get()
            lon = self.entry_dict["map"]["Lon"]["ent"].get()
            _, _, alt = bits.convert.space.ecef_to_wgs(*self.position)
            # Convert
            new_position = bits.convert.space.wgs_to_ecef(lat, lon, alt)
            # Update
            self.position = ECEFCoordinates(*new_position)
        elif space_system == "LLA (deg, m)":
            try:
                # Read input
                lat = self.entry_dict["LLA (deg, m)"]["Lat"]["ent"].get()
                lon = self.entry_dict["LLA (deg, m)"]["Lon"]["ent"].get()
                alt = self.entry_dict["LLA (deg, m)"]["Alt"]["ent"].get()
                # Convert
                new_position = bits.convert.space.wgs_to_ecef(lat, lon, alt)
                # Update
                self.position = ECEFCoordinates(*new_position)
            except Exception as e:  # Input is not valid
                self.entry_dict["LLA (deg, m)"]["lbl"].configure(fg_color="red")
                warn(str(e))
                return e
        elif space_system == "ECEF (m)":
            try:
                # Read input
                x_ecef = float(self.entry_dict["ECEF (m)"]["X"]["ent"].get())
                y_ecef = float(self.entry_dict["ECEF (m)"]["Y"]["ent"].get())
                z_ecef = float(self.entry_dict["ECEF (m)"]["Z"]["ent"].get())
                # Update
                self.position = ECEFCoordinates(x_ecef, y_ecef, z_ecef)
            except Exception as e:  # Input is not valid
                self.entry_dict["ECEF (m)"]["lbl"].configure(fg_color="red")
                warn(str(e))
                return e
        elif space_system == "ECI (m), depends on time":
            try:
                # Read input
                x_eci = float(self.entry_dict["ECI (m), depends on time"]["X"]["ent"].get())
                y_eci = float(self.entry_dict["ECI (m), depends on time"]["Y"]["ent"].get())
                z_eci = float(self.entry_dict["ECI (m), depends on time"]["Z"]["ent"].get())
                # Convert
                new_position = bits.convert.space.eci_to_ecef(self.get_time(), x_eci, y_eci, z_eci)
                # Update
                self.position = ECEFCoordinates(new_position[0], new_position[1], new_position[2])
            except Exception as e:  # Input is not valid
                self.entry_dict["ECI (m), depends on time"]["lbl"].configure(fg_color="red")
                warn(str(e))
                return e
        else:
            warn(f"While reading user input, unknown time system found: {space_system}")

        self.update()


    ##################################################################################################################
    ## Update window
    def update(self):
        # LLA
        # Convert
        lat, lon, alt = bits.convert.space.ecef_to_wgs(*self.position)
        # Format
        lat = int(lat*1e6)/1e6
        lon = int(lon*1e6)/1e6
        alt = int(alt*1e3)/1e3
        # Update
        self.entry_dict["LLA (deg, m)"]["Lat"]["var"].set(lat)
        self.entry_dict["LLA (deg, m)"]["Lon"]["var"].set(lon)
        self.entry_dict["LLA (deg, m)"]["Alt"]["var"].set(alt)

        # ECEF
        # Format
        x_ecef = int(self.position.X * 1e3)/1e3
        y_ecef = int(self.position.Y * 1e3)/1e3
        z_ecef = int(self.position.Z * 1e3)/1e3
        self.entry_dict["ECEF (m)"]["X"]["var"].set(x_ecef)
        self.entry_dict["ECEF (m)"]["Y"]["var"].set(y_ecef)
        self.entry_dict["ECEF (m)"]["Z"]["var"].set(z_ecef)

        # ECI
        # Convert
        state = bits.convert.space.ecef_to_eci(self.get_time(), *self.position)
        # Format
        x_eci = int(state[0] * 1e3)/1e3
        y_eci = int(state[1] * 1e3)/1e3
        z_eci = int(state[2] * 1e3)/1e3
        # Update
        self.entry_dict["ECI (m), depends on time"]["X"]["var"].set(x_eci)
        self.entry_dict["ECI (m), depends on time"]["Y"]["var"].set(y_eci)
        self.entry_dict["ECI (m), depends on time"]["Z"]["var"].set(z_eci)

        # Map
        self.entry_dict["map"]["mapview"].set_position(float(lat), float(lon))

        self.clean_up_the_red() # If you're here, it means there is no input error anymore
        self.update_values()

    def update_values(self):
        for space_system in self.entry_dict:
            for value_type in self.entry_dict[space_system]:
                local_dict = self.entry_dict[space_system][value_type]
                if type(local_dict) == dict:
                    if "ent" in local_dict.keys():
                        local_dict["value"] = local_dict["ent"].get()

    def clean_up_the_red(self):
        default_color = ctk.ThemeManager.theme["CTkLabel"]["fg_color"]

        for space_system in self.entry_dict:
            local_dict = self.entry_dict[space_system]
            if type(local_dict) == dict and "lbl" in local_dict.keys():
                local_dict["lbl"].configure(fg_color=default_color)

