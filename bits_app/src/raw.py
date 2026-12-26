import customtkinter as ctk
from tkinter import filedialog
from matplotlib.figure import Figure

import bits

from bits_app.src.utils import ConsoleTextbox, plt_to_ctk, apply_ctk_theme
from bits_app.src.viz_raw import sv_availability

DEFAULT_WIDTH = 150

class Tab:
    def __init__(self):
        try:
            self.measurement_filepath = bits.utils.get_example_data_filepath(data_type= "raw",
                                                                             rover_type = "circular")[0]
        except:
            self.measurement_filepath = None
        self.raw_df = None

    ##################################################################################################################
    ## Window init
    def pack(self, Root):
        # Create frame
        self.back_frame = ctk.CTkFrame(master=Root)
        self.back_frame.pack(anchor="center") # Pack
        self.MainFrame = ctk.CTkFrame(master=self.back_frame)
        self.MainFrame.pack(fill="both", expand=True, anchor="center") # Pack

        # Configuration window
        configure_window = self.configure_window(self.MainFrame)
        configure_window.grid(column=0, row=0)

        # Parse example data
        if self.measurement_filepath is not None:
            self.parse()

        # Visualization window
        viz_window = self.viz_window(self.back_frame, inpad=5, outpad=10)
        viz_window.pack(fill="both", expand=True, anchor="center")



    # Configure measurement file
    def configure_window(self, Root, inpad=5, outpad=10):
        # Frame
        self.conf_frame =  ctk.CTkFrame(master=Root)

        # Filepath entry
        if self.measurement_filepath is not None:
            filepath_txt = self.measurement_filepath
        else:
            filepath_txt = "RINEX measurement filepath"
        self.measurement_filepath_var = ctk.StringVar(value=filepath_txt)
        self.measurement_filepath_ent = ctk.CTkEntry(self.conf_frame, textvariable=self.measurement_filepath_var, width=700)
        self.measurement_filepath_ent.grid(column=0, row=0, padx=inpad, pady=outpad)

        # Browse button
        self.browse_btn = ctk.CTkButton(self.conf_frame, text="Browse", command=self.browse_filepath)
        self.browse_btn.grid(column=1, row=0, padx=inpad, pady=outpad)

        # Parse button
        self.parse_btn = ctk.CTkButton(self.conf_frame, text="Parse", command=self.parse_btn_callback)
        self.parse_btn.grid(column=2, row=0, padx=(inpad, outpad), pady=outpad)

        # Output txtbox
        self.output_txtbox = ConsoleTextbox(self.conf_frame, width=1000, height=200, state="disabled")
        self.output_txtbox.grid(column=0, row=1, columnspan=3, padx=outpad, pady=(inpad, outpad))

        return self.conf_frame


    # Viz window
    def viz_window(self, Root, inpad=5, outpad=10):
        # Frame
        self.viz_frame =  ctk.CTkFrame(master=Root)

        # SV availability fig
        self.sv_av_fig = Figure(layout="constrained")
        self.sv_av_ax = self.sv_av_fig.add_subplot()

        if self.raw_df is not None:
            self.sv_av_fig, self.sv_av_ax = sv_availability(raw_df=self.raw_df, fig=self.sv_av_fig, ax=self.sv_av_ax)
        self.sv_av_frame = plt_to_ctk(self.viz_frame, self.sv_av_fig, toolbar=False)

        self.sv_av_frame.pack(expand=True, fill="both", padx=inpad, pady=outpad)

        return self.viz_frame


    ##################################################################################################################
    ## Utils
    def browse_filepath(self):
        filepath = filedialog.askopenfilename(
            title="Browse RINEX measurement file",
            filetypes=[("RINEX", "*.rnx *.??O"), ("any", "*.*")],
        )

        self.measurement_filepath_var.set(filepath)


    def parse_btn_callback(self):
        self.parse()
        self.update_viz()

    def parse(self):
        # Get filepath
        self.measurement_filepath = self.measurement_filepath_ent.get()

        # Configure txtbox to get new input
        self.output_txtbox.configure(state="normal")
        self.output_txtbox.delete("1.0", "end")
        self.output_txtbox.insert("end", f'bits.parse.raw.rinex(r"{self.measurement_filepath}")\n')

        # Parse (bits.parse.raw.rinex(filepath))
        self.raw_df = self.output_txtbox.run(bits.utils.fast_parse, filepath=self.measurement_filepath,
                                             parser=bits.parse.raw.rinex)

        # Check parsing output
        if self.raw_df is None:
            self.output_txtbox.insert("end", f"\nSomething went wrong...")
        else:
            self.output_txtbox.insert("end", f"\nDone !")

        # Disable txtbox
        self.output_txtbox.configure(state="disabled")


    def update_viz(self):
        if self.raw_df is not None:
            self.sv_av_ax.clear()
            self.sv_av_fig, self.sv_av_ax = sv_availability(raw_df=self.raw_df, fig=self.sv_av_fig, ax=self.sv_av_ax)
            self.sv_av_frame = apply_ctk_theme(self.sv_av_fig, self.viz_frame)