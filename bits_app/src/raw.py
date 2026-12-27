import customtkinter as ctk
from tkinter import filedialog
from matplotlib.figure import Figure
from matplotlib.widgets import RangeSlider

import bits
from ufoLib2.objects import anchor

from bits_app.src.utils import ConsoleTextbox, plt_to_ctk, apply_ctk_theme
from bits_app.src.viz_raw import sv_availability

DEFAULT_WIDTH = 150

class Tab:
    def __init__(self, bits_time_setter):
        try:
            self.measurement_filepath = bits.utils.get_example_data_filepath(data_type= "raw",
                                                                             rover_type = "circular")[0]
        except:
            self.measurement_filepath = None
        self.bits_time_setter = bits_time_setter
        self.raw_df = None
        self.local_time = (None, None)

    ##################################################################################################################
    ## Window init
    def pack(self, Root):
        # Create frame
        self.MainFrame = ctk.CTkFrame(master=Root)
        self.MainFrame.pack(fill="both", expand=True, anchor="center") # Pack

        # Configuration window
        configure_window = self.configure_window(self.MainFrame)
        configure_window.pack(fill="both", expand=True, anchor="center")

        # Parse example data
        if self.measurement_filepath is not None:
            self.parse()

        # Visualization window
        viz_window = self.viz_window(self.MainFrame, inpad=5, outpad=10)
        viz_window.pack(fill="both", expand=True, side="bottom", anchor="center")

        if self.raw_df is not None:
            self.slider_update((0, 1))



    # Configure measurement file
    def configure_window(self, Root, inpad=5, outpad=10):
        # Frame
        self.conf_frame =  ctk.CTkFrame(master=Root)
        self.filepath_frame = ctk.CTkFrame(master=self.conf_frame, fg_color="transparent")

        # Filepath entry
        if self.measurement_filepath is not None:
            filepath_txt = self.measurement_filepath
        else:
            filepath_txt = "RINEX measurement filepath"
        self.measurement_filepath_var = ctk.StringVar(value=filepath_txt)
        self.measurement_filepath_ent = ctk.CTkEntry(self.filepath_frame, textvariable=self.measurement_filepath_var)
        self.measurement_filepath_ent.pack(side="left", expand=True, fill="x", padx=(outpad, inpad))

        # Browse button
        self.browse_btn = ctk.CTkButton(self.filepath_frame, text="Browse", command=self.browse_filepath)
        self.browse_btn.pack(side="right", padx=inpad)

        # Parse button
        self.parse_btn = ctk.CTkButton(self.filepath_frame, text="Parse", command=self.parse_btn_callback)
        self.parse_btn.pack(side="right", padx=(inpad, outpad))

        self.filepath_frame.pack(side="top", fill="x", padx=0, pady=(outpad, inpad))

        # Output txtbox
        self.output_txtbox = ConsoleTextbox(self.conf_frame, state="disabled")
        self.output_txtbox.pack(side="bottom", expand=True, fill="both", padx=outpad, pady=(0, outpad))

        return self.conf_frame


    # Viz window
    def viz_window(self, Root, inpad=5, outpad=10):
        # Frame
        self.viz_frame =  ctk.CTkFrame(master=Root)

        # SV availability fig
        self.sv_av_fig = Figure(layout="constrained")
        self.sv_av_ax, slider_ax = self.sv_av_fig.subplots(
            2, 1, height_ratios=[20, 1]  # plot on top, thin slider below
        )

        if self.raw_df is not None:
            self.sv_av_fig, self.sv_av_ax = sv_availability(raw_df=self.raw_df, fig=self.sv_av_fig, ax=self.sv_av_ax)

            self.slider = RangeSlider(slider_ax, "", 0, 1, valinit=(0, 1))
            self.slider.valtext.set_visible(False)
            self.slider.on_changed(self.slider_update)
        self.sv_av_frame = plt_to_ctk(self.viz_frame, self.sv_av_fig, toolbar=False)


        self.time_window(self.sv_av_frame).pack(fill="x", padx=inpad, pady=(0, outpad))
        self.sv_av_frame.pack(side="top", expand=True, fill="both", padx=inpad, pady=outpad)

        return self.viz_frame

    def time_window(self, Root):
        self.time_frame = ctk.CTkFrame(master=Root, fg_color="transparent")

        self.min_time_lbl = ctk.CTkLabel(self.time_frame, text="<- min")
        self.max_time_lbl = ctk.CTkLabel(self.time_frame, text="max ->")
        self.set_time_btn = ctk.CTkButton(self.time_frame, text="Set as time", command=self.set_time)

        self.min_time_lbl.pack(side="left")
        self.max_time_lbl.pack(side="right")
        self.set_time_btn.pack(side="left", expand=True)

        return self.time_frame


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
        self.slider_update((0, 1))
        self.slider.set_val((0, 1))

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
            if self.local_time[0] is not None and self.local_time[1] is not None:
                local_raw_df = self.raw_df[self.raw_df["time"].between(*self.local_time)].copy()
            else:
                local_raw_df = self.raw_df.copy()
            self.sv_av_ax.clear()
            self.sv_av_fig, self.sv_av_ax = sv_availability(raw_df=local_raw_df, fig=self.sv_av_fig, ax=self.sv_av_ax)
            self.sv_av_frame = apply_ctk_theme(self.sv_av_fig, self.viz_frame)


    def slider_update(self, new_time_window):
        if self.raw_df is not None:
            min_time = self.raw_df["time"].min().to_datetime64()
            max_time = self.raw_df["time"].max().to_datetime64()
            interval = max_time - min_time

            new_min_time = min_time + interval * new_time_window[0]
            new_max_time = min_time + interval * new_time_window[1]

            self.local_time = (new_min_time.astype("datetime64[s]"), new_max_time.astype("datetime64[s]"))

            self.min_time_lbl.configure(text=f"<- {self.local_time[0]}")
            self.max_time_lbl.configure(text=f"{self.local_time[1]} ->")

            self.update_viz()

    def set_time(self):
        if self.local_time[0] is not None and self.local_time[1] is not None:
            self.bits_time_setter(self.local_time[0])