"""
A tkinter/ttk based GUI frontend for the JournalEntry class.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import pathlib
import sv_ttk
import darkdetect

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


# def load_entry(
#     entry_id: str,
#     password_field: ttk.Entry,
#     text_var: tk.StringVar,
#     message_var: tk.StringVar,
# ) -> None:
#     password = password_field.get()

#     if len(password) <= 0:
#         message_var.set("Please enter password.")
#         return

#     entry: JournalEntry =
#     decrypt_message = entry.decrypt(password)
#     if decrypt_message:
#         message_var.set(decrypt_message)
#     text_var.set(entry.plaintext)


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


# def load_possible_entries() -> list[str]:
#     raw_entries = JournalEntry.list_stored_journal_entries()
#     formatted_entries: list[str] = []
#     for index, entry_name in enumerate(raw_entries, start=1):
#         entry: datetime = datetime.strptime(entry_name, "%Y%m%d%H%M%S")
#         formatted_entries.append(entry.strftime("%b %d %Y - %H:%M:%S"))
#     return formatted_entries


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


# def start_tkinter_gui() -> None:
#     root = tk.Tk()
#     root.title("Mnemosyne Journal")
#     # root.attributes(topmost=True)

#     tab_manager = ttk.Notebook(root)
#     tab_write = ttk.Frame(tab_manager)
#     tab_read = ttk.Frame(tab_manager)
#     tab_manager.add(tab_write, text="Write New Entry")
#     tab_manager.add(tab_read, text="Read Existing Entry")
#     tab_manager.pack(expand=True, fill="both")

#     # Writing Entries Tab
#     input_text_helper = ttk.Entry(tab_write)
#     input_text = tk.Text(
#         input_text_helper,
#         borderwidth=0,
#         width=80,
#         height=15,
#         highlightthickness=3,
#         highlightcolor="#8fb0df",
#         font=(
#             "Helvetica",
#             14,
#         ),
#     )
#     input_text.pack()
#     input_text_helper.grid(column=0, row=0, columnspan=4)

#     password_label = ttk.Label(tab_write, text="Password:")
#     password_label.grid(column=0, row=2, columnspan=1, sticky="e")

#     password = ttk.Entry(tab_write, show="*")
#     password.grid(column=1, row=2, columnspan=1, sticky="w")

#     message = tk.StringVar(value="No new messages.")
#     message_label = ttk.Label(tab_write, textvariable=message)
#     message_label.grid(column=0, row=3, columnspan=4)

#     save_button = ttk.Button(
#         tab_write,
#         text="Save",
#         command=lambda: save_entry(input_text, password, message, journal_entries),
#     )
#     save_button.grid(column=3, row=2, columnspan=1, sticky="e")

#     # Reading Entries Tab
#     # tab_read.columnconfigure(2, weight=1)

#     journal_entries_label = ttk.Label(tab_read, text="Entries:")
#     journal_entries_label.grid(column=0, row=1, padx=5, pady=5, sticky="e")

#     journal_entries = ttk.Combobox(tab_read, values=list_available_journal_entries())
#     journal_entries.grid(column=1, row=1, padx=5, pady=5, sticky="nsew")

#     journal_entry_select_button = ttk.Button(
#         tab_read,
#         text="Open",
#         command=lambda: load_entry(
#             journal_entries.get(),
#             password_entry_open,
#             entry_text,
#             message_label_text_open,
#         ),
#     )
#     journal_entry_select_button.grid(column=2, row=1, padx=5, pady=5, sticky="nsew")

#     password_label_open = ttk.Label(tab_read, text="Password:")
#     password_label_open.grid(column=0, row=2, padx=5, pady=5, sticky="e")

#     password_entry_open = ttk.Entry(tab_read, show="*")
#     password_entry_open.grid(
#         column=1, row=2, padx=5, pady=5, ipadx=2, ipady=1, sticky="nsew"
#     )

#     message_label_text_open = tk.StringVar(value="No new messages.")
#     message_label_open = ttk.Label(tab_read, textvariable=message_label_text_open)
#     message_label_open.grid(
#         column=0, row=0, columnspan=3, padx=5, pady=5, sticky="nsew"
#     )

#     # entry_text = tk.StringVar(value="")
#     # journal_entry_box = ttk.Label(tab_read, textvariable=entry_text)
#     # journal_entry_box.grid(column=0, row=3, columnspan=3, padx=5, pady=5, sticky="nsew")

#     # Tab Layout
#     #      [0]         [1]        [2]       [3]
#     # [0] <message............................>
#     # [1] "Entries:"  <combobox> <sel_btn> <...>
#     # [2] "Password:" <pw_entry> <...>     <...>
#     # [3] <content.............................>
#     #
#     # Notes: -4th column is expandable to allow window resizing

#     _default_padding: int = 5
#     """The padding used on each grid widget to create a uniform grid gap in the layout."""

#     # style_guide = ttk.Style()
#     # background_color = style_guide.lookup("TNotebook", "background")

#     content = tk.Text(
#         tab_read,
#         # font="sans-serif",
#         state="disabled",
#         wrap="word",
#     )
#     content.grid(
#         column=0,
#         row=3,
#         columnspan=4,
#         rowspan=1,
#         ipadx=5,
#         ipady=5,
#         padx=_default_padding,
#         pady=_default_padding,
#         sticky="nsew",
#     )
#     content.insert("1.0", "Hello, world!")

#     # for i in range(100):
#     #     content.insert("1.0", f"Hello, world x {i}!")
#     #
#     import sv_ttk
#     import darkdetect

#     sv_ttk.set_theme(darkdetect.theme())

#     root.mainloop()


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
