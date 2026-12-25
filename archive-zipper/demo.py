"""Round-trip two binary files through the archive writer and reader."""
from pathlib import Path
from tempfile import TemporaryDirectory

from archive.archive_writer import ArchiveWriter
from archive.archive_reader import ArchiveReader
from general.files import BinaryFile, BinaryFileManager
from general.byte_ops import process_chunk


def main():
    sizes = [len(process_chunk(b"AB" * 12 + bytes(n), n)) for n in (1, 2, 4)]
    assert sizes == [50, 6, 10], sizes
    print("Encoded bytes at widths 1, 2 and 4 (including padding):", sizes)
    with TemporaryDirectory() as tmp:
        base = Path(tmp)
        archive = base / "demo.rzip"
        output = base / "restored"
        inputs = {"runs.bin": bytes(2) + b"AB" * 1700 + bytes(3),
                  "bytes.bin": bytes(range(256)) * 2}
        for name, data in inputs.items():
            (base / name).write_bytes(data)
        files = BinaryFileManager([str(base / name) for name in inputs])
        ArchiveWriter(str(archive), files, run_length=2).create_archive()
        reader = ArchiveReader(BinaryFile(str(archive)), str(output))
        reader.parse_archive_files()
        reader.decompress_to_dir()
        for name, data in inputs.items():
            assert (output / name).read_bytes() == data, name
            print(f"{name}: {len(data)} bytes restored exactly")
        try:
            reader.decompress_to_dir()
        except FileExistsError:
            pass
        else:
            raise AssertionError("Expected extraction to refuse an overwrite")


if __name__ == "__main__":
    main()
