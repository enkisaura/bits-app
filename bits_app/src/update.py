# TODO add uninstall somehow
# TODO add test ?
import customtkinter as ctk
from importlib.metadata import distributions

class Tab:
    def __init__(self):
        self.bits_modules = {
            "baguette_in_the_sky": {
                "name": "Baguette In The Sky (BITS)",
                "desc": "A simple python GNSS library",
                "version": None,
            },
            "bits_app": {
                "name": "BITS-App",
                "desc": "Baguette-In-The-Sky GUI",
                "version": None,
            },
            "bits_viz": {
                "name": "BITS-Viz",
                "desc": "Visualisation tools",
                "version": None,
            },
            "bits_fde": {
                "name": "BITS-FDE",
                "desc": "Fault Detection and Exclusion",
                "version": None,
            },
            "bits_prd": {
                "name": "BITS-PRD",
                "desc": "Pseudorange differencing",
                "version": None,
            },
            "bits_sim": {
                "name": "BITS-Sim",
                "desc": "GNSS receiver simulator",
                "version": None,
            },
        }

        self.get_available_modules()

    ##################################################################################################################
    ## Window init
    def pack(self, Root):
        # Create frame
        self.back_frame = ctk.CTkFrame(master=Root)
        self.back_frame.pack(anchor="center") # Pack
        self.MainFrame = ctk.CTkFrame(master=self.back_frame)
        self.MainFrame.pack(fill="both", expand=True, anchor="center") # Pack

        current_row = 0
        for _, module_name in enumerate(self.bits_modules):
            current_row = self.add_module(module_name, current_row)

    def add_module(self, module_name, row, lbl_width=600, version_width=200) -> int:
        current_dict = self.bits_modules[module_name]

        # Create new frame
        current_dict["frame"] = ctk.CTkFrame(master=self.MainFrame)
        current_dict["frame"].grid(row=row, column=0, padx=10, pady=5) # Pack

        # Title and description
        title = ctk.CTkLabel(current_dict["frame"], text=current_dict["name"],
                                                font=ctk.CTkFont(size=20, weight="bold"), anchor="w", width=lbl_width)
        title.grid(row=0, column=0, sticky="w", padx=10, pady=(10, 0))
        current_dict["name_lbl"] = title

        desc = ctk.CTkLabel(current_dict["frame"], text=current_dict["desc"],
                                                font=ctk.CTkFont(size=12), text_color=("gray40", "gray70"), anchor="w",
                                                justify="left", wraplength=350, width=lbl_width)
        desc.grid(row=1, column=0, sticky="w", padx=10, pady=(0, 10))
        current_dict["desc_lbl"] = desc

        # Version
        if current_dict["version"] is not None:
            version = ctk.CTkLabel(current_dict["frame"], text=current_dict["version"], font=ctk.CTkFont(size=12),
                                   text_color=("gray40", "gray70"), anchor="e", wraplength=350, width=version_width)
            version.grid(row=0, column=1, sticky="w", padx=10, pady=(10, 0))
            current_dict["version_lbl"] = version

            dwnld_txt = "Update"
            dwnld_command = self.update_module
        else:
            version = ctk.CTkLabel(current_dict["frame"], text="Not installed", font=ctk.CTkFont(size=12),
                                   text_color="red", anchor="e", wraplength=350, width=version_width)
            version.grid(row=0, column=1, sticky="w", padx=10, pady=(10, 0))
            current_dict["version_lbl"] = version

            dwnld_txt = "Install"
            dwnld_command = self.download_module

        dwnld = ctk.CTkButton(current_dict["frame"], text=dwnld_txt, command=dwnld_command, height=70)
        dwnld.grid(row=0, column=2, padx=10, pady=10, rowspan=2)
        current_dict["dwnld_button"] = dwnld

        dwnld.configure(state="disabled") # TODO

        return row + 1

    ##################################################################################################################
    ## Something else
    def get_available_modules(self):
        packets = {d.metadata["Name"]: d.version for d in distributions()}

        for name, version in sorted(packets.items(), key=lambda p: p[0].lower()):
            if name in self.bits_modules.keys():
                self.bits_modules[name]["version"] = version


    def download_module(self):
        pass


    def update_module(self):
        pass
