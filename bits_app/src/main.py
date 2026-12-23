import customtkinter as ctk

from bits_app.src import convert

def bits_app():
    # create tkinter window
    root_tk = ctk.CTk(baseName="Baguette In The Sky")
    root_tk.title("Baguette In The Sky")

    tabview = ctk.CTkTabview(root_tk)
    tabview.pack(fill="both", expand=True, padx=10, pady=10)

    tabview.add("Convert")

    ConvertTab = convert.Tab()

    ConvertTab.pack(tabview.tab("Convert"))

    tabview.set("Convert")

    root_tk.mainloop()

if __name__ == "__main__":
    bits_app()