from mnemosyne_journal.journal import JournalEntry
import pytest


class TestJournalEntryDecrypt:
    @pytest.fixture
    def sample_entry(self):
        obj = JournalEntry("Hello World!")
        obj.get_encryption_key("password")
        obj.encrypt_text()
        obj.plaintext = ""
        yield obj

    def test_correct(self, sample_entry):
        assert sample_entry.decrypt("password")

    def test_plaintext_occupied(self, sample_entry):
        sample_entry.plaintext = "Value already present."
        assert not sample_entry.decrypt("password")

    def test_no_password(self, sample_entry):
        assert not sample_entry.decrypt("")

    def test_no_ciphertext(self, sample_entry):
        sample_entry.ciphertext = None
        assert not sample_entry.decrypt("password")

    def test_no_nonce(self, sample_entry):
        sample_entry.nonce = None
        assert not sample_entry.decrypt("password")

    def test_no_salt(self, sample_entry):
        sample_entry.salt = None
        assert not sample_entry.decrypt("password")

    def test_wrong_password(self, sample_entry):
        assert not sample_entry.decrypt("wrong password")
