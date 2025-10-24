from mnemosyne_journal import gui_tkinter


class TestGUITkinterListAvailableJournalEntries:
    def test_no_available_journal_entries(self, tmp_path):
        entries: list[str] = gui_tkinter.list_available_journal_entries(tmp_path)
        assert len(entries) == 0

    def test_normal_journal_entries(self, tmp_path):
        my_file1 = tmp_path / "20251020164500.txt"
        my_file2 = tmp_path / "20240813125326.text"
        my_file1.write_text("a")
        my_file2.write_text("a")
        entries = sorted(gui_tkinter.list_available_journal_entries(tmp_path))
        expectation = sorted(["Oct 20 2025 - 16:45:00", "Aug 13 2024 - 12:53:26"])
        assert entries == expectation

    def test_incorrect_filenames(self, tmp_path):
        my_file = tmp_path / "incorrect_file.txt"
        my_file.write_text("a")
        entries = sorted(gui_tkinter.list_available_journal_entries(tmp_path))
        expectation = []
        assert entries == expectation
