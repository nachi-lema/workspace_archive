from .models import AuditLog


def log_action(user, action, target="", ip=None):
    try:
        AuditLog.objects.create(user=user, action=action, target=str(target)[:255], ip=ip)
    except Exception:
        pass  # Ne jamais bloquer une opération métier à cause du log