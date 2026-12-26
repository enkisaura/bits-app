import customtkinter as ctk
import re
import traceback
from contextlib import redirect_stdout
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure


class ConsoleTextbox(ctk.CTkTextbox):
    """CTkTextbox that can run a function and display its output."""

    _carriage_return = False

    def write(self, text):
        for part in re.split(r"([\r\n])", text):
            if part == "\r":
                self._carriage_return = True
            elif part:
                # after "\r", new text replaces the current line
                if self._carriage_return and part != "\n":
                    self.delete("end-1c linestart", "end-1c")
                self._carriage_return = False
                self.insert("end", part)
        self.see("end")
        self.update_idletasks()    # refresh while the function runs

    def write_error(self, text):
        """Write text in red."""
        self.tag_config("error", foreground="red")
        start = self.index("end-1c")
        self.write(text)
        self.tag_add("error", start, "end-1c")

    def flush(self):
        pass

    def run(self, func, *args, **kwargs):
        """
        Run func, display its prints and return its value.
        If func fails, display the error message and return None.
        """
        try:
            with redirect_stdout(self):
                return func(*args, **kwargs)
        except Exception as error:
            self.write_error(f"\n{type(error).__name__}: {error}\n")
            traceback.print_exc()    # full details in the terminal
            return None



def plt_to_ctk(root, fig: Figure, toolbar=True):
    # Create frame
    frame = ctk.CTkFrame(root)

    # Convert plt Figure to CTK Canvas
    canvas = FigureCanvasTkAgg(fig, master=frame)

    # Add toolbar
    if toolbar:
        # packed first, horizontal only: it keeps its own height
        bar = NavigationToolbar2Tk(canvas, frame, pack_toolbar=False)
        bar.pack(side="bottom", fill="x")

    # Pack
    canvas.get_tk_widget().pack(side="top", fill="both", expand=True)
    apply_ctk_theme(fig, root)

    return frame

def apply_ctk_theme(fig, widget):
    """Color a matplotlib figure according to the current CustomTkinter theme."""
    mode = 1 if ctk.get_appearance_mode() == "Dark" else 0

    def color(name, key):
        value = ctk.ThemeManager.theme[name][key]
        if isinstance(value, (list, tuple)):
            value = value[mode]
        # Tk color names such as "gray86" are unknown to matplotlib
        return tuple(c / 65535 for c in widget.winfo_rgb(value))

    background = color("CTkFrame", "fg_color")
    text = color("CTkLabel", "text_color")

    fig.set_facecolor(background)
    for ax in fig.axes:
        ax.set_facecolor(background)
        ax.tick_params(which="both", colors=text)
        for spine in ax.spines.values():
            spine.set_edgecolor(text)
        for label in (ax.title, ax.xaxis.label, ax.yaxis.label,
                      ax.xaxis.get_offset_text(), ax.yaxis.get_offset_text()):
            label.set_color(text)
        legend = ax.get_legend()
        if legend is not None:
            legend.get_frame().set_facecolor(background)
            for label in [legend.get_title(), *legend.get_texts()]:
                label.set_color(text)
    fig.canvas.draw_idle()
