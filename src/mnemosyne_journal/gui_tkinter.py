"""
A tkinter/ttk based GUI frontend for the JournalEntry class.
"""

from datetime import datetime
import pathlib

import darkdetect
import sv_ttk
import tkinter as tk
from tkinter import ttk, messagebox

from mnemosyne_journal.journal import JournalEntry


def save_entry(
    input_text: tk.Text,
    password_field: ttk.Entry,
    return_message: tk.StringVar,
    journal_entries: ttk.Combobox,
):
    plaintext = input_text.get("1.0", "end")
    password = password_field.get()

    if len(plaintext) <= 1:
        return_message.set("Please write a journal entry.")
        return

    if len(password) <= 0:
        return_message.set("Please specify a password.")
        return

    entry = JournalEntry(plaintext)
    entry.make_encryption_key(password)
    entry.encrypt_text()
    entry.store_journal_entry()
    return_message.set("Journal entry was saved.")
    input_text.delete("1.0", tk.END)
    password_field.delete(0, tk.END)

    # TODO fix this - this seems bad, but I can't think of a better way to reflect the new saved
    #      entry for reading purposes
    journal_entries.configure(values=list_available_journal_entries())


def open_selected_entry(entry_time: str, password: str, text_widget: tk.Text):
    """
    Given an entry time id and a password, decrypts, opens, and displays this journal entry for reading.
    """

    # Check if a password was provided
    if not len(password):
        messagebox.showwarning(
            title="Password Error", message="Please provide a password."
        )
        return

    # Convert the entry time back to filename pattern
    entry_time = datetime.strptime(entry_time, "%b %d %Y - %H:%M:%S")
    file_id = entry_time.strftime("%Y%m%d%H%M%S.txt")

    # Load the entry object from the file
    entry: JournalEntry = JournalEntry.load_saved_journal_entry(file_id)

    # Attempt decryption
    decryption_success = entry.decrypt(password)
    if not decryption_success:
        messagebox.showwarning(
            title="Password Error", message="Please provide the correct password."
        )
        return

    # Uppon successful decryption set the text widget to the plaintext entry
    text_widget.configure(state="normal")
    text_widget.delete("1.0", "end")
    text_widget.insert("1.0", entry.plaintext)
    text_widget.configure(state="disabled")


def list_available_journal_entries(
    directory_path: pathlib.Path = JournalEntry.default_storage_location,
) -> list[str]:
    """
    Returns a list of all journal entries that could be found in a given directory.
    """

    # Get the raw filename for the journal entries
    raw_entry_names: list[str] = JournalEntry.list_stored_journal_entries(
        directory_path
    )

    # Check to make sure there are any journal entries
    if not len(raw_entry_names):
        # There are no journal entries available
        return []

    # Convert the filename into more humanly readable names (e.g. Oct 01 2025 - 12:45:00)
    formatted_entry_names: list[str] = [
        datetime.strptime(stem, "%Y%m%d%H%M%S").strftime("%b %d %Y - %H:%M:%S")
        for stem in raw_entry_names
    ]

    return formatted_entry_names


def start_tk_themed_gui():
    """
    Starts up a tkinter GUI to use the mnemosyne journal application graphically.
    """

    # Default GUI layout:
    #   Tabs for different purposes: "writing", "reading"
    #
    # Writing Tab Layout:
    #   [ ] [0]            [1]            [2]            [3]
    #   [0] <content.........................................>
    #   [1] <wpassw_label> <wpassw_entry> <w_submit_btn> <...>
    #
    # Reading Tab Layout:
    #   [ ] [0]              [1]                 [2]           [3]
    #   [0] <rjournal_label> <rjournal_selector> <rsubmit_btn> <...>
    #   [1] <rpassw_label>   <rpassw_entry>      <...>         <...>
    #   [2] <rcontent .............................................>

    # Default grid spacing variable
    default_grid_gap = 5  # 5px grid gap

    # Create the root window
    root: tk.Tk = tk.Tk()
    root.title("Mnemosyne Journal")

    # Create the notebook to hold multiple tabs
    tab_anchor: ttk.Notebook = ttk.Notebook(root)

    # Create a reading and a writing tab
    wtab: ttk.Frame = ttk.Frame(tab_anchor)
    rtab: ttk.Frame = ttk.Frame(tab_anchor)

    # Add the tabs to the notebook and display it
    tab_anchor.add(wtab, text="Writing")
    tab_anchor.add(rtab, text="Reading")
    tab_anchor.pack(expand=True, fill="both")

    # Setup the widgets for the reading tab
    rjournal_label = ttk.Label(rtab, text="Entry:")
    rjournal_selector = ttk.Combobox(rtab, values=list_available_journal_entries())
    rsubmit_btn = ttk.Button(
        rtab,
        text="Open Entry",
        command=lambda: open_selected_entry(
            rjournal_selector.get(), rpassw_entry.get(), rcontent
        ),
    )
    rpassw_label = ttk.Label(rtab, text="Password:")
    rpassw_entry = ttk.Entry(rtab)
    rcontent = tk.Text(
        rtab,
        state="disabled",
        width=80,
        height=10,
        highlightthickness=0,
        font="sans-serif",
    )

    # Display the reading widgets in the reading tab
    rjournal_label.grid(
        column=0, row=0, padx=default_grid_gap, pady=default_grid_gap, sticky="nsew"
    )
    rjournal_selector.grid(
        column=1, row=0, padx=default_grid_gap, pady=default_grid_gap, sticky="nsew"
    )
    rsubmit_btn.grid(
        column=2, row=0, padx=default_grid_gap, pady=default_grid_gap, sticky="nsew"
    )
    rpassw_label.grid(
        column=0, row=1, padx=default_grid_gap, pady=default_grid_gap, sticky="nsew"
    )
    rpassw_entry.grid(
        column=1, row=1, padx=default_grid_gap, pady=default_grid_gap, sticky="nsew"
    )
    rcontent.grid(
        column=0,
        row=2,
        padx=default_grid_gap,
        pady=default_grid_gap,
        sticky="nsew",
        columnspan=4,
    )
    rtab.columnconfigure(3, weight=1)
    rtab.rowconfigure(2, weight=1)

    # Apply the special tkinter theme. See more at: https://github.com/rdbende/Sun-Valley-ttk-theme
    #   License: MIT
    # Potentially use darkmode. See more at: https://github.com/albertosottile/darkdetect
    #   License BSD-3-Clause
    sv_ttk.set_theme(darkdetect.theme())

    # Start the window loop
    root.mainloop()
