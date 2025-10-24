from mnemosyne_journal.journal import JournalEntry
import pytest
from unittest.mock import patch
from argon2.exceptions import HashingError


class TestJournalEntryDecrypt:
    @pytest.fixture
    def sample_entry(self):
        obj = JournalEntry("Hello World!")
        obj.make_encryption_key("password")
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


class TestJournalMakeEncryptionKey:
    @pytest.fixture
    def sample_entry(self):
        obj = JournalEntry("Hello World!")
        yield obj

    def test_normal_password(self, sample_entry):
        assert sample_entry.make_encryption_key("password")

    def test_empty_password(self, sample_entry):
        assert not sample_entry.make_encryption_key("")

    def test_extremely_long_password(self, sample_entry):
        password = "Lorem ipsum dolor sit amet, consetetur sadipscing elitr, sed diam nonumy eirmod tempor invidunt ut labore et dolore magna aliquyam erat, sed diam voluptua. At vero eos et accusam et justo duo dolores et ea rebum. Stet clita kasd gubergren, no sea takimata sanctus est Lorem ipsum dolor sit amet. Lorem ipsum dolor sit amet, consetetur sadipscing elitr, sed diam nonumy eirmod tempor invidunt ut labore et dolore magna aliquyam erat, sed diam voluptua. At vero eos et accusam et justo duo dolores et ea rebum. Stet clita kasd gubergren, no sea takimata sanctus est Lorem ipsum dolor sit amet."
        assert sample_entry.make_encryption_key(password)

    def test_hashing_error(self, sample_entry):
        with patch("argon2.PasswordHasher.hash", side_effect=HashingError):
            assert not sample_entry.make_encryption_key("password")
