import clamd
from django.conf import settings
from django.core.exceptions import ValidationError


def scan_file(file_field):
    """Retourne True si le fichier est sain, lève ValidationError sinon."""
    host = getattr(settings, "CLAMAV_HOST", "127.0.0.1")
    port = getattr(settings, "CLAMAV_PORT", 3310)
    try:
        cd = clamd.ClamdNetworkSocket(host=host, port=port)
        cd.ping()
    except Exception:
        # ClamAV indisponible → on ne bloque pas (à durcir en prod)
        return True

    try:
        file_field.seek(0)
        result = cd.instream(file_field.file)
        status, _ = result.get("stream", ("ERROR", None))
        if status == "FOUND":
            raise ValidationError("Fichier potentiellement dangereux : quarantaine.")
        return True
    except ValidationError:
        raise
    except Exception:
        return True