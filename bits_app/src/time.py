import customtkinter as ctk
import numpy as np
from datetime import datetime, timezone
import re
from warnings import warn

import bits

TIME_SYSTEM_DICT = {"UNIX": None, "UTC": None, "GPS": "gps", "Galileo": "gal", "Glonass": "glo", "Beidou": "bei"}

class Tab:
    def __init__(self):
        now = np.datetime64(datetime.now(timezone.utc).replace(tzinfo=None))
        self.time = now

        self.entry_dict = {}

    ##################################################################################################################
    ## Window init
    def pack(self, Root):
        # Create frame
        self.back_frame = ctk.CTkFrame(master=Root)
        self.back_frame.pack(anchor="center") # Pack
        self.MainFrame = ctk.CTkFrame(master=self.back_frame)
        self.MainFrame.pack(anchor="center") # Pack
        current_row = 0

        # Populate frame
        current_row = self.mixed_window(self.MainFrame, current_row)
        current_row = separator(self.MainFrame, 7, current_row)
        current_row = self.date_window(self.MainFrame, row=current_row) # Date
        current_row = separator(self.MainFrame, 7, current_row)
        current_row = self.str_window(self.MainFrame, row=current_row) # Str
        current_row = separator(self.MainFrame, 7, current_row)
        current_row = self.sec_window(self.MainFrame, row=current_row) # Seconds
        current_row = separator(self.MainFrame, 7, current_row)
        current_row = self.tow_window(self.MainFrame, row=current_row) # TOW

        self.update_now()

    # Mixed data
    def mixed_window(self, Root, row):
        self.entry_dict["mixed"] = {}

        # Now button
        self.now_btn = ctk.CTkButton(Root, text="Now", command=self.update_now)
        self.now_btn.grid(column=6, row=row, padx=5, pady=5)

        # Update button
        self.update_btn = ctk.CTkButton(Root, text="Update", command=self.find_culprit)
        self.update_btn.grid(column=6, row=row+1, padx=5, pady=5)

        # GPS Leaps sec
        self.entry_dict["mixed"]["GPST leap"] = {}
        gps_dir = self.entry_dict["mixed"]["GPST leap"]
        gps_dir["lbl"] = ctk.CTkLabel(Root, text="GPST leap")
        gps_dir["lbl"].grid(column=0, row=row, sticky="e")
        gps_dir["lbl_var"] = ctk.CTkLabel(Root, text="seconds")
        gps_dir["lbl_var"].grid(column=1, row=row, sticky="w", padx=5)

        # Beidou Leap sec
        self.entry_dict["mixed"]["BDT leap"] = {}
        gps_dir = self.entry_dict["mixed"]["BDT leap"]
        gps_dir["lbl"] = ctk.CTkLabel(Root, text="BDT leap")
        gps_dir["lbl"].grid(column=0, row=row+1, sticky="e")
        gps_dir["lbl_var"] = ctk.CTkLabel(Root, text="seconds")
        gps_dir["lbl_var"].grid(column=1, row=row+1, sticky="w", padx=5)

        # Day of year
        self.mixed_format(Root, bind_dict="mixed", time_system="DOY", row=row, col=2)

        # Sidereal
        self.entry_dict["mixed"]["GMST"] = {}
        gps_dir = self.entry_dict["mixed"]["GMST"]
        gps_dir["lbl"] = ctk.CTkLabel(Root, text="GMST")
        gps_dir["lbl"].grid(column=4, row=row, sticky="e", padx=5)
        gps_dir["lbl_var"] = ctk.CTkLabel(Root, text="seconds")
        gps_dir["lbl_var"].grid(column=5, row=row, sticky="w")

        # Rinex
        self.mixed_format(Root, bind_dict="mixed", time_system="RINEX", row=row+1, col=2, columnspan=3, width=300)

        # Local
        self.localzone = datetime.now().astimezone().tzname()
        self.date_format(Root, self.localzone, row=row+3, bind_dict="mixed")

        return row + 4

    def mixed_format(self, Root, row, bind_dict, time_system, col=0, columnspan=1, width=100):
        # Dict
        self.entry_dict[bind_dict][time_system] = {}
        local_dict = self.entry_dict[bind_dict][time_system]

        # Label
        local_dict["lbl"] = ctk.CTkLabel(Root, text=time_system)
        local_dict["lbl"].grid(column=col, row=row, sticky="e")

        # Entry/Var
        local_dict["var"] = ctk.StringVar(value=bind_dict)
        local_dict["ent"] = ctk.CTkEntry(Root, textvariable=local_dict["var"], width=width)

        # Pack
        local_dict["ent"].grid(column=col+1, row=row, columnspan=columnspan)

    # Str
    def str_window(self, Root, row) -> int:
        self.entry_dict["str"] = {}

        time_system_list = ["UTC", "GPS", "Galileo", "Glonass", "Beidou"]

        index = 0
        for index, time_system in enumerate(time_system_list):
            self.str_format(Root, time_system, row+index)

        return index + row + 1

    def str_format(self, Root, time_system, row):
        # Dict
        self.entry_dict["str"][time_system] = {}
        local_dict = self.entry_dict["str"][time_system]

        # Label
        local_dict["lbl"] = ctk.CTkLabel(Root, text=time_system)
        local_dict["lbl"].grid(column=0, row=row, sticky="e")

        # Entry/Var
        local_dict["var"] = ctk.StringVar(value="str")
        local_dict["ent"] = ctk.CTkEntry(Root, textvariable=local_dict["var"], width=700)

        # Pack
        local_dict["ent"].grid(column=1, row=row, columnspan=6)

    # Date
    def date_window(self, Root, row) -> int:
        self.entry_dict["date"] = {}

        time_system_list = ["UTC", "GPS", "Galileo", "Glonass", "Beidou"]

        index = 0
        for index, time_system in enumerate(time_system_list):
            self.date_format(Root, time_system, index+row)

        return row + index + 1

    def date_format(self, Root, time_system, row, bind_dict="date"):
        format_list = ["year", "month", "day", "hour", "minute", "sec"]

        # Dict
        self.entry_dict[bind_dict][time_system] = {}
        local_dict = self.entry_dict[bind_dict][time_system]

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
            local_dict[gneh]["ent"] = ctk.CTkEntry(Root, textvariable=local_dict[gneh]["var"], width=width)

            # Pack
            local_dict[gneh]["ent"].grid(column=index+1, row=row)

    # Sec
    def sec_window(self, Root, row) -> int:
        self.entry_dict["sec"] = {}

        time_system_list = ["UNIX", "GPS", "Galileo", "Glonass", "Beidou"]

        index = 0
        for index, time_system in enumerate(time_system_list):
            self.sec_format(Root, time_system, row+index)

        return index + row + 1

    def sec_format(self, Root, time_system, row):
        # Dict
        self.entry_dict["sec"][time_system] = {}
        local_dict = self.entry_dict["sec"][time_system]

        # Label
        local_dict["lbl"] = ctk.CTkLabel(Root, text=time_system)
        local_dict["lbl"].grid(column=0, row=row, sticky="e")

        # Entry/Var
        local_dict["var"] = ctk.StringVar(value="sec")
        local_dict["ent"] = ctk.CTkEntry(Root, textvariable=local_dict["var"], width=700)

        # Pack
        local_dict["ent"].grid(column=1, row=row, columnspan=6)

    # TOW
    def tow_window(self, Root, row) -> int:
        self.entry_dict["tow"] = {}

        time_system_list = ["GPS", "Galileo", "Beidou"]

        index = 0
        for index, time_system in enumerate(time_system_list):
            self.tow_format(Root, time_system, row+index)

        return index + row + 1

    def tow_format(self, Root, time_system, row):
        # Dict
        self.entry_dict["tow"][time_system] = {}
        local_dict = self.entry_dict["tow"][time_system]

        # Label
        local_dict["lbl"] = ctk.CTkLabel(Root, text=time_system)
        local_dict["lbl"].grid(column=0, row=row, sticky="e")

        local_dict["week_lbl"] = ctk.CTkLabel(Root, text="Week: ")
        local_dict["week_lbl"].grid(column=1, row=row, sticky="e")

        local_dict["tow_lbl"] = ctk.CTkLabel(Root, text="TOW: ")
        local_dict["tow_lbl"].grid(column=3, row=row, sticky="e")

        # Week number
        # Var
        local_dict["week"] = {"var": ctk.StringVar(value="week")}
        local_dict["week"]["ent"] = ctk.CTkEntry(Root, textvariable=local_dict["week"]["var"], width=100)

        # Pack
        local_dict["week"]["ent"].grid(column=2, row=row)

        # Time of week
        # Var
        local_dict["tow"] = {"var": ctk.StringVar(value="tow")}
        local_dict["tow"]["ent"] = ctk.CTkEntry(Root, textvariable=local_dict["tow"]["var"], width=400)

        # Pack
        local_dict["tow"]["ent"].grid(column=4, row=row,  columnspan=3)

    ##################################################################################################################
    ## Update time
    def find_culprit(self):
        for bind_dict in self.entry_dict:
            for time_system in self.entry_dict[bind_dict]:
                local_dict = self.entry_dict[bind_dict][time_system]
                if "ent" in local_dict.keys() and "value" in local_dict.keys():
                    if local_dict["value"] != local_dict["ent"].get():
                        self.user_update(bind_dict, time_system)
                else:
                    for gneh in self.entry_dict[bind_dict][time_system]:
                        local_dict = self.entry_dict[bind_dict][time_system][gneh]
                        if type(local_dict) == dict:
                            if "ent" in local_dict.keys() and "value" in local_dict.keys():
                                if local_dict["value"] != local_dict["ent"].get():
                                    self.user_update(bind_dict, time_system)


    def user_update(self, call_format, time_system):
        # Sec format
        if call_format == "mixed":
            try:
                # Read input
                if time_system == self.localzone:
                    new_time = self.read_date_format(time_system, bind_dir="mixed")
                    new_time = np.datetime64(new_time)
                    new_time = local_to_utc(new_time)
                elif time_system == "DOY":
                    new_time = self.read_doy_format(time_system)
                elif time_system == "RINEX":
                    new_time = self.read_rinex_format(time_system)
                # Update
                self.time = new_time
            except Exception as e: # Input is not valid
                self.entry_dict["mixed"][time_system]["lbl"].configure(fg_color="red")
                warn(str(e))
                return e
        elif call_format == "str":
            try:
                # Read input
                new_time = self.read_str_format(time_system)
                # Convert
                if TIME_SYSTEM_DICT[time_system] is not None: # not UTC input
                    new_time = (
                        bits.convert.time.constellation_time_to_utc(new_time, gnss_id=TIME_SYSTEM_DICT[time_system]))
                # Update
                self.time = new_time
            except Exception as e: # Input is not valid
                self.entry_dict["str"][time_system]["lbl"].configure(fg_color="red")
                warn(str(e))
                return e
        # Date format
        elif call_format == "date":
            try:
                # Read input
                new_time = self.read_date_format(time_system)
                # Convert
                if TIME_SYSTEM_DICT[time_system] is not None: # not UTC input
                    new_time = (
                        bits.convert.time.constellation_time_to_utc(new_time, gnss_id=TIME_SYSTEM_DICT[time_system]))
                # Update
                self.time = new_time
            except Exception as e: # Input is not valid
                self.entry_dict["date"][time_system]["lbl"].configure(fg_color="red")
                warn(str(e))
                return e

        # Sec format
        elif call_format == "sec":
            try:
                # Read input
                sec = self.read_sec_format(time_system)
                # Convert
                new_time = bits.convert.time.seconds_to_utc(sec, gnss_id=TIME_SYSTEM_DICT[time_system])
                # Update
                self.time = new_time
                # Clean up
                self.time = np.datetime64(str(self.time)) # TODO bug BITS
            except Exception as e: # Input is not valid
                self.entry_dict["sec"][time_system]["lbl"].configure(fg_color="red")
                warn(str(e))
                return e

        # TOW format
        elif call_format == "tow":
            try:
                # Read input
                week_number, tow = self.read_tow_format(time_system)
                # Convert
                new_time = bits.convert.time.tow_to_utc(week_number, tow, gnss_id=TIME_SYSTEM_DICT[time_system])[0] # TODO bug BITS
                # Update
                self.time = new_time
            except Exception as e: # Input is not valid
                self.entry_dict["tow"][time_system]["lbl"].configure(fg_color="red")
                warn(str(e))
                return e

        else:
            warn(f"While reading user input, unknown time system found: {time_system}")

        self.update()

    def read_doy_format(self, time_system) -> np.datetime64:
        doy = self.entry_dict["mixed"][time_system]["ent"].get()
        doy = np.timedelta64(int(doy) - 1, "D")

        current_time = self.time.copy()
        current_time_of_day = current_time - current_time.astype("datetime64[D]")
        current_year = current_time.astype("datetime64[Y]").astype("datetime64[D]")

        return current_year + doy + current_time_of_day

    def read_rinex_format(self, time_system): #(YYYYDDDHHMM)
        rinex = self.entry_dict["mixed"][time_system]["ent"].get()
        assert len(rinex) == 11, "Rinex format error"

        year = rinex[0:4]
        doy = rinex[4:7]
        hour = rinex[7:9]
        min = rinex[9:11]

        doy = np.timedelta64(int(doy) - 1, "D")
        hour = np.timedelta64(int(hour), "h")
        min = np.timedelta64(int(min), "m")

        timestamp = np.datetime64(f"{int(year):04d}-01-01T00:00", "m") + doy + hour + min

        return timestamp

    def read_str_format(self, time_system) -> np.datetime64:
        str_input = self.entry_dict["str"][time_system]["ent"].get()
        return np.datetime64(str_input)

    def read_date_format(self, time_system, bind_dir="date") -> np.datetime64:
        year = self.entry_dict[bind_dir][time_system]["year"]["ent"].get()
        month = self.entry_dict[bind_dir][time_system]["month"]["ent"].get()
        day = self.entry_dict[bind_dir][time_system]["day"]["ent"].get()
        hour = self.entry_dict[bind_dir][time_system]["hour"]["ent"].get()
        hour = strip_digit(hour)
        minute = self.entry_dict[bind_dir][time_system]["minute"]["ent"].get()
        minute = strip_digit(minute)
        sec = self.entry_dict[bind_dir][time_system]["sec"]["ent"].get()
        sec = strip_digit(sec)
        datetime_str = f"{int(year):04d}-{int(month):02d}-{int(day):02d}T{int(hour):02d}:{int(minute):02d}:{float(sec):06.3f}"

        return np.datetime64(datetime_str)


    def read_sec_format(self, time_system) -> float:
        sec = self.entry_dict["sec"][time_system]["ent"].get()
        sec = strip_digit(sec)
        return float(sec)


    def read_tow_format(self, time_system) -> tuple[float, float]:
        week_number = self.entry_dict["tow"][time_system]["week"]["ent"].get()
        tow = self.entry_dict["tow"][time_system]["tow"]["ent"].get()
        tow = strip_digit(tow)

        return float(week_number), float(tow)


    def update_now(self):
        now = np.datetime64(datetime.now(timezone.utc).replace(tzinfo=None))
        self.time = now

        self.update()

    ##################################################################################################################
    ## Update window
    def update(self):
        # Convert datetime
        converted_time_dict = {"UNIX": self.time.copy(), "UTC": self.time.copy(), "Glonass": self.time.copy()}
        converted_time_dict["GPS"] = bits.convert.time.utc_to_constellation_time(self.time.copy(), gnss_id="gps")
        converted_time_dict["Galileo"] = bits.convert.time.utc_to_constellation_time(self.time.copy(), gnss_id="gal")
        converted_time_dict["Beidou"] = bits.convert.time.utc_to_constellation_time(self.time.copy(), gnss_id="bei")

        # Mixed
        # GPS Leaps sec
        gps_leap = bits.convert.time.count_leap_seconds(self.time, gnss_id="gps") # Convert
        gps_leap = f"{int(gps_leap / np.timedelta64(1, "s"))} s" # Format
        self.entry_dict["mixed"]["GPST leap"]["lbl_var"].configure(text=gps_leap) # Update

        # Beidou Leap sec
        bei_leap = bits.convert.time.count_leap_seconds(self.time, gnss_id="bei") # Convert
        bei_leap = f"{int(bei_leap / np.timedelta64(1, "s"))} s" # Format
        self.entry_dict["mixed"]["BDT leap"]["lbl_var"].configure(text=bei_leap) # Update

        # Day of year
        doy = bits.convert.time.day_of_year(self.time) # Convert
        self.entry_dict["mixed"]["DOY"]["var"].set(doy)  # Update

        # Sidereal
        gmst = bits.convert.time.utc_to_sidereal(self.time) # Convert
        gmst = f"{gmst:04.2f} rad" # Format
        self.entry_dict["mixed"]["GMST"]["lbl_var"].configure(text=gmst) # Update

        # Rinex (YYYYDDDHHMM)
        year, _, _, hour, minute, _ = strip_datetime(self.time) # Convert
        rinex = f"{int(year):04d}{int(doy):03d}{int(hour):02d}{int(minute):02d}" # Format
        self.entry_dict["mixed"]["RINEX"]["var"].set(rinex)  # Update

        # Local
        local_time = utc_to_local(self.time) # Convert
        year, month, day, hour, minute, sec = strip_datetime(local_time) # Format
        self.entry_dict["mixed"][self.localzone]["year"]["var"].set(year)
        self.entry_dict["mixed"][self.localzone]["month"]["var"].set(month)
        self.entry_dict["mixed"][self.localzone]["day"]["var"].set(day)
        self.entry_dict["mixed"][self.localzone]["hour"]["var"].set(f"{hour} h")
        self.entry_dict["mixed"][self.localzone]["minute"]["var"].set(f"{minute} min")
        self.entry_dict["mixed"][self.localzone]["sec"]["var"].set(f"{sec} s")

        # Str
        for time_system in self.entry_dict["str"]:
            # Format
            str_txt = str(converted_time_dict[time_system].astype("datetime64[ms]"))

            # Update
            self.entry_dict["str"][time_system]["var"].set(str_txt)

        # Date
        for time_system in self.entry_dict["date"]:
            year, month, day, hour, minute, sec = strip_datetime(converted_time_dict[time_system])
            self.entry_dict["date"][time_system]["year"]["var"].set(year)
            self.entry_dict["date"][time_system]["month"]["var"].set(month)
            self.entry_dict["date"][time_system]["day"]["var"].set(day)
            self.entry_dict["date"][time_system]["hour"]["var"].set(f"{hour} h")
            self.entry_dict["date"][time_system]["minute"]["var"].set(f"{minute} min")
            self.entry_dict["date"][time_system]["sec"]["var"].set(f"{sec} s")

        # Sec
        for time_system in self.entry_dict["sec"]:
            # Convert
            sec_txt = bits.convert.time.utc_to_seconds(self.time, gnss_id=TIME_SYSTEM_DICT[time_system])

            # Format
            sec_txt = sec_txt.astype("timedelta64[ms]") / np.timedelta64(1, "s")
            sec_txt = f"{sec_txt} s"

            # Update
            self.entry_dict["sec"][time_system]["var"].set(sec_txt)

        # TOW
        for time_system in self.entry_dict["tow"]:
            # Convert
            week_number = bits.convert.time.utc_to_week(self.time, gnss_id=TIME_SYSTEM_DICT[time_system])
            tow = bits.convert.time.utc_to_tow(self.time, gnss_id=TIME_SYSTEM_DICT[time_system])

            # Format
            week_number = int(week_number/np.timedelta64(1, "W"))
            tow = int(tow / np.timedelta64(1, "ms")) * 1e-3
            tow = f"{tow} s"

            # Update
            self.entry_dict["tow"][time_system]["week"]["var"].set(week_number)
            self.entry_dict["tow"][time_system]["tow"]["var"].set(tow)

        self.clean_up_the_red() # If you're here, it means there is no input error anymore
        self.update_values()


    def update_values(self):
        for bind_dict in self.entry_dict:
            for time_system in self.entry_dict[bind_dict]:
                local_dict = self.entry_dict[bind_dict][time_system]
                if "ent" in local_dict.keys():
                    local_dict["value"] = local_dict["ent"].get()
                else:
                    for gneh in self.entry_dict[bind_dict][time_system]:
                        local_dict = self.entry_dict[bind_dict][time_system][gneh]
                        if type(local_dict) == dict:
                            if "ent" in local_dict.keys():
                                local_dict["value"] = local_dict["ent"].get()


    def clean_up_the_red(self):
        default_color = ctk.ThemeManager.theme["CTkLabel"]["fg_color"]

        for time_format in self.entry_dict:
            for time_system in self.entry_dict[time_format]:
                self.entry_dict[time_format][time_system]["lbl"].configure(fg_color=default_color)


def separator(Root, grid_widht, row):
    separateur = ctk.CTkFrame(Root, height=2, fg_color="gray50")
    separateur.grid(row=row, column=0, columnspan=grid_widht, sticky="ew", pady=8)
    return row + 1


def strip_datetime(timestamp: np.datetime64):
    txt = np.datetime_as_string(timestamp, unit="ms")
    year, month, day, hour, minute, sec = re.split("[-T:]", txt)

    return year, month, day, int(hour), int(minute), float(sec)


def strip_digit(txt):
    return "".join(c for c in txt if not c.isalpha())


def utc_to_local(t_utc: np.datetime64) -> np.datetime64:
    """Convert a UTC np.datetime64 to the computer's local time."""
    dt_utc = t_utc.astype("datetime64[us]").item().replace(tzinfo=timezone.utc)
    dt_local = dt_utc.astimezone()   # no argument = local time zone
    return np.datetime64(dt_local.replace(tzinfo=None))


def local_to_utc(t_local: np.datetime64) -> np.datetime64:
    """Convert a local-time np.datetime64 to UTC."""
    dt_local = t_local.astype("datetime64[us]").item()
    dt_utc = dt_local.astimezone(timezone.utc)
    return np.datetime64(dt_utc.replace(tzinfo=None))


