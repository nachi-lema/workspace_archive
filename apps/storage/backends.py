import hashlib
from storages.backends.s3 import S3Storage
from django.core.files.storage import FileSystemStorage


class HybridStorageService:
    """Détermine le backend à utiliser et gère la réplication."""

    LOCAL = FileSystemStorage()

    @classmethod
    def s3(cls):
        try:
            return S3Storage()
        except Exception:
            return None

    @classmethod
    def compute_sha256(cls, storage, name):
        h = hashlib.sha256()
        with storage.open(name, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()

    @classmethod
    def replicate_to_s3(cls, stored_file):
        s3 = cls.s3()
        if not s3:
            return None
        with stored_file.file.open("rb") as src:
            if s3.exists(stored_file.file.name):
                s3.delete(stored_file.file.name)
            name = s3.save(stored_file.file.name, src)
        sha = cls.compute_sha256(s3, name)
        return name, sha

    @classmethod
    def verify_integrity(cls, stored_file, storage, name):
        return cls.compute_sha256(storage, name) == stored_file.sha256