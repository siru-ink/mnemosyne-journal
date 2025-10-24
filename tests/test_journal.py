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


class TestJournalEntryStr:
    @pytest.fixture
    def sample_entry(self):
        obj = JournalEntry("Hello, world!")
        obj.make_encryption_key("password")
        obj.encrypt_text()
        yield obj

    def test_plaintext_str(self, sample_entry):
        str_representation: str = str(sample_entry)
        expectation: str = "Hello, world!"
        assert str_representation == expectation

    def test_no_content_str(self, sample_entry):
        sample_entry.plaintext = ""
        sample_entry.ciphertext = None
        str_representation: str = str(sample_entry)
        expectation: str = "This journal entry has no content."
        assert str_representation == expectation

    def test_ciphertext_str(self, sample_entry):
        sample_entry.plaintext = ""
        sample_entry.argon_type = "a"
        sample_entry.argon_version = "b"
        sample_entry.argon_params = "c"
        sample_entry.salt = "d"
        sample_entry.nonce = b"hello"
        str_representation = str(sample_entry)
        expectation = "Is encrypted: √\nIs MAC tagged: √\nArgon2: a;b;c\nArgon Salt: d\nAES Nonce: aGVsbG8=\n"
        assert str_representation == expectation

    def test_cipher_with_error_log_str(self, sample_entry):
        sample_entry.plaintext = ""
        sample_entry.argon_type = "a"
        sample_entry.argon_version = "b"
        sample_entry.argon_params = "c"
        sample_entry.salt = "d"
        sample_entry.nonce = b"hello"
        sample_entry.log_messages.append("Error Message 1")
        str_representation = str(sample_entry)
        expectation = (
            "Is encrypted: √\n"
            + "Is MAC tagged: √\n"
            + "Argon2: a;b;c\n"
            + "Argon Salt: d\n"
            + "AES Nonce: aGVsbG8=\n"
            + "Error Messages for this object:\n"
            + "  - Error Message 1\n"
        )
        assert str_representation == expectation


class TestJournalEntryCreateStorageRepresentation:
    @pytest.fixture
    def sample_entry(self):
        obj = JournalEntry("Hello, world!")
        obj.make_encryption_key("password")
        obj.encrypt_text()
        yield obj

    def test_default_storage_repr(self, sample_entry):
        sample_entry.salt = "b"
        sample_entry.nonce = b"hello"
        sample_entry.tag = b"hello"
        sample_entry.ciphertext = b"hello"
        representation = sample_entry.create_storage_representation()
        expectation = (
            "Nonce$aGVsbG8=\n"
            + "Tag$aGVsbG8=\n"
            + "Argon Type$argon2id\n"
            + "Argon Version$v=19\n"
            + "Argon Params$m=65536,t=3,p=4\n"
            + "Argon Salt$b\n"
            + "Ciphertext$aGVsbG8=\n"
        )
        assert representation == expectation

    def test_missing_ciphertext_repr(self, sample_entry):
        sample_entry.ciphertext = None
        representation = sample_entry.create_storage_representation()
        expectation = ""
        assert representation == expectation


class TestJournalEntryStoreJournalEntry:
    @pytest.fixture
    def sample_entry(self):
        obj = JournalEntry("Hello, world!")
        obj.make_encryption_key("password")
        obj.encrypt_text()
        yield obj

    def test_failed_representation_save(self, sample_entry):
        sample_entry.ciphertext = None
        assert not sample_entry.store_journal_entry()

    def test_correct_save(self, sample_entry, tmp_path):
        sample_entry.ciphertext = b"hello"
        sample_entry.nonce = b"hello"
        sample_entry.tag = b"hello"
        sample_entry.salt = "hello"
        expectation = sample_entry.create_storage_representation()
        sample_entry.store_journal_entry(tmp_path, "test.txt")
        my_file = tmp_path / "test.txt"
        assert my_file.read_text(encoding="utf-8") == expectation
        assert expectation


class TestJournalEntryLoadSavedJournalEntry:
    def test_invalid_file_name(self, tmp_path):
        assert not JournalEntry.load_saved_journal_entry("test.txt", tmp_path)

    def test_valid_save_file(self, tmp_path):
        my_file = tmp_path / "test.txt"
        my_file.write_text(
            "Nonce$aGVsbG8=\nTag$aGVsbG8=\nArgon Type$argon2id\nArgon Version$v=19\nArgon Params$m=65536,t=3,p=4\nArgon Salt$hello\nCiphertext$aGVsbG8="
        )
        sample_entry = JournalEntry.load_saved_journal_entry("test.txt", tmp_path)
        assert sample_entry
        assert sample_entry.salt == "hello"

    def test_invalid_save_file(self, tmp_path):
        my_file = tmp_path / "test.txt"
        my_file.write_text("This is an ivalid save file.")
        assert not JournalEntry.load_saved_journal_entry("test.txt", tmp_path)


class TestJournalEntryListStoredJournalEntries:
    def test_empty_directory(self, tmp_path):
        assert len(JournalEntry.list_stored_journal_entries(tmp_path)) == 0

    def test_file_list(self, tmp_path):
        my_file1 = tmp_path / "20251020120000.txt"
        my_file2 = tmp_path / "20240301000035.text"
        my_file1.write_text("a")
        my_file2.write_text("a")
        expectation = sorted(["20251020120000", "20240301000035"])
        result = sorted(JournalEntry.list_stored_journal_entries(tmp_path))
        assert result == expectation

    def test_incorrect_file_type_exclusion(self, tmp_path):
        my_file1 = tmp_path / "file1"
        my_file2 = tmp_path / "file2.bin"
        my_file1.write_text("a")
        my_file2.write_text("a")
        assert len(JournalEntry.list_stored_journal_entries(tmp_path)) == 0
