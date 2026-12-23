# TODO conversions not working (sec changes with gps)
# TODO en format date, il faut rajouter des 0 quand le chiffre est < 10
import customtkinter as ctk
import numpy as np
from datetime import datetime, timezone
import re

import bits

TIME_SYSTEM_DICT = {"UNIX": None, "UTC": None, "GPS": "gps", "Galileo": "gal", "Glonass": "glo", "Beidou": "bei"}

class Tab:
    def __init__(self):
        now = np.datetime64(datetime.now(timezone.utc).replace(tzinfo=None))
        self.time = now

        self.entry_dict = {
            "date": {},
            "sec": {},
        }

        self.frame_list = []


    def pack(self, Root):
        self.now_btn = ctk.CTkButton(Root, text="Now", command=self.update_now)
        self.now_btn.pack()

        ## Date
        # Create frame
        date_frame = ctk.CTkFrame(master=Root)
        self.frame_list.append(date_frame)
        # Populate frame
        self.date_window(date_frame)
        # Pack
        date_frame.pack(anchor="w")

        ## Seconds
        # Create frame
        sec_frame = ctk.CTkFrame(master=Root)
        self.frame_list.append(sec_frame)
        # Populate frame
        self.sec_window(sec_frame)
        # Pack
        sec_frame.pack(anchor="w")

        self.update_now()

    def infos_window(self, Root):
        pass

    def date_window(self, Root):
        time_system_list = ["UTC", "GPS", "Galileo", "Glonass", "Beidou"]

        for index, time_system in enumerate(time_system_list):
            self.date_format(Root, time_system, index)

    def date_format(self, Root, time_system, row):
        format_list = ["year", "month", "day", "hour", "minute", "sec"]

        # Dict
        self.entry_dict["date"][time_system] = {}
        local_dict = self.entry_dict["date"][time_system]

        # Label
        local_dict["lbl"] = ctk.CTkLabel(Root, text=time_system)
        local_dict["lbl"].grid(column=0, row=row, sticky="e")

        # Var/Entry
        for index, gneh in enumerate(format_list):
            # Var
            local_dict[gneh] = {"var": ctk.StringVar(value=gneh)}

            # Entry
            if gneh == "sec":
                width = 200
            else:
                width = 100
            local_dict[gneh]["ent"] = create_entry(Root, self.user_update, textvariable=local_dict[gneh]["var"],
                                                  width=width, callback_name=["date", time_system])

            # Pack
            local_dict[gneh]["ent"].grid(column=index+1, row=row)


    def sec_window(self, Root):
        time_system_list = ["GPS"]

        for time_system in time_system_list:
            local_frame = ctk.CTkFrame(master=Root)
            self.frame_list.append(local_frame)

            self.sec_format(local_frame, time_system)

            local_frame.pack(anchor="w")

    def sec_format(self, Root, time_system):
        # Dict
        self.entry_dict["sec"][time_system] = {}
        local_dict = self.entry_dict["sec"][time_system]

        # Label
        local_dict["lbl"] = ctk.CTkLabel(Root, text=time_system)
        local_dict["lbl"].grid(column=0, row=0)

        # Entry/Var
        local_dict["var"] = ctk.StringVar(value="sec")
        local_dict["ent"] = create_entry(Root, self.user_update, textvariable=local_dict["var"],
                                         width=300, callback_name=["sec", time_system])

        # Pack
        local_dict["ent"].grid(column=1, row=0, columnspan=3)


    def tow_format(self, Root):
        pass


    def user_update(self, _, caller):
        call_format, time_system = caller

        if call_format == "date":
            year = self.entry_dict["date"][time_system]["year"]["ent"].get()
            month = self.entry_dict["date"][time_system]["month"]["ent"].get()
            day = self.entry_dict["date"][time_system]["day"]["ent"].get()
            hour = self.entry_dict["date"][time_system]["hour"]["ent"].get()[:-1]
            hour = strip_digit(hour)
            minute = self.entry_dict["date"][time_system]["minute"]["ent"].get()
            minute = strip_digit(minute)
            sec = self.entry_dict["date"][time_system]["sec"]["ent"].get()
            sec = strip_digit(sec)

            datetime_str = f"{year}-{month}-{day}T{hour}:{minute}:{sec}"
            try:
                new_time = np.datetime64(datetime_str)
                if TIME_SYSTEM_DICT[time_system] is None:
                    self.time = new_time
                else:
                    self.time = bits.convert.time.constellation_time_to_utc(new_time, gnss_id=TIME_SYSTEM_DICT[time_system])
            except Exception as e:
                self.entry_dict["date"][time_system]["lbl"].configure(fg_color="red")
                print(e)
                return e
            self.entry_dict["date"][time_system]["lbl"].configure(fg_color=ctk.ThemeManager.theme["CTkLabel"]["fg_color"])

        elif call_format == "sec":
            sec = self.entry_dict["sec"][time_system]["ent"].get()
            sec = strip_digit(sec)

            try:
                self.time = bits.convert.time.seconds_to_utc(float(sec), gnss_id=TIME_SYSTEM_DICT[time_system])
                # Clean up
                self.time = np.datetime64(str(self.time)) # TODO bug BITS
            except Exception as e:
                self.entry_dict["sec"][time_system]["lbl"].configure(fg_color="red")
                print(e)
                return e
            self.entry_dict["sec"][time_system]["lbl"].configure(fg_color=ctk.ThemeManager.theme["CTkLabel"]["fg_color"])

        self.update()


    def update_now(self):
        now = np.datetime64(datetime.now(timezone.utc).replace(tzinfo=None))
        self.time = now

        self.update()

    def update(self):
        # Convert
        converted_time_dict = {"UNIX": self.time.copy(), "UTC": self.time.copy(), "Glonass": self.time.copy()}
        converted_time_dict["GPS"] = bits.convert.time.utc_to_constellation_time(self.time.copy(), gnss_id="gps")
        converted_time_dict["Galileo"] = bits.convert.time.utc_to_constellation_time(self.time.copy(), gnss_id="gal")
        converted_time_dict["Beidou"] = bits.convert.time.utc_to_constellation_time(self.time.copy(), gnss_id="bei")

        # Date
        for time_system in self.entry_dict["date"]:
            year, month, day, hour, minute, sec = strip_datetime(converted_time_dict[time_system])
            self.entry_dict["date"][time_system]["year"]["var"].set(year)
            self.entry_dict["date"][time_system]["month"]["var"].set(month)
            self.entry_dict["date"][time_system]["day"]["var"].set(day)
            self.entry_dict["date"][time_system]["hour"]["var"].set(f"{hour}h")
            self.entry_dict["date"][time_system]["minute"]["var"].set(f"{minute}min")
            self.entry_dict["date"][time_system]["sec"]["var"].set(f"{sec}s")

        # Unix
        unix_txt = bits.convert.time.utc_to_seconds(self.time).astype("timedelta64[ms]")/np.timedelta64(1, "s")

        # GPS
        gps_sec_txt = bits.convert.time.utc_to_seconds(self.time, gnss_id="gps").astype("timedelta64[ms]")/np.timedelta64(1, "s")
        self.entry_dict["sec"]["GPS"]["var"].set(gps_sec_txt)
        #self.gps_sec_var.set(f"{gps_sec_txt}s")


def strip_datetime(timestamp: np.datetime64):
    txt = np.datetime_as_string(timestamp, unit="ms")
    year, month, day, hour, minute, sec = re.split("[-T:]", txt)

    return year, month, day, int(hour), int(minute), float(sec)


def strip_digit(txt):
    return "".join(c for c in txt if not c.isalpha())

def create_entry(parent, on_change, textvariable, callback_name=None, width=100):
    """
    Create a CTkEntry that calls on_change(text, gneh) when the user leaves it
    or presses Enter, only if the text has changed.

    :param parent: parent widget
    :param on_change: callback called as on_change(text, gneh)
    :param callback_name: value passed through to the callback
    :param textvariable: placeholder text shown while the entry is empty
    :return: the created CTkEntry (not yet packed)
    """
    entry = ctk.CTkEntry(parent, textvariable=textvariable, width=width)
    last_text = ""

    def validate(event=None):
        nonlocal last_text
        text = entry.get()
        if text != last_text:
            last_text = text
            on_change(text, callback_name)

    def remove_focus(event):
        widget = event.widget
        # event.widget can be a plain string for some internal widgets
        if hasattr(widget, "focus_set") and widget.winfo_class() not in ("Entry", "Text"):
            widget.focus_set()

    entry.bind("<FocusOut>", validate)
    entry.bind("<Return>", validate)
    # clicking elsewhere in the window removes focus from the entry
    entry.winfo_toplevel().bind("<Button-1>", remove_focus, add="+")

    return entry

