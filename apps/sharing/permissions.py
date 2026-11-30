from .models import FolderPermission, FilePermission, PermissionLevel


LEVEL_ORDER = {
    PermissionLevel.READ: 1,
    PermissionLevel.DOWNLOAD: 2,
    PermissionLevel.EDIT: 3,
    PermissionLevel.FULL: 4,
}


def _has_level(actual, required):
    return LEVEL_ORDER.get(actual, 0) >= LEVEL_ORDER.get(required, 0)


def can_access_folder(user, folder, required=PermissionLevel.READ):
    """Propriétaire, admin, ou bénéficiaire d'un partage hérité."""
    if user.est_administrateur() or folder.owner_id == user.id:
        return True

    # Remonter la hiérarchie pour trouver un partage hérité
    node = folder
    while node:
        perm = FolderPermission.objects.filter(folder=node, user=user).first()
        if perm and _has_level(perm.level, required):
            return True
        node = node.parent
    return False


def can_access_file(user, stored_file, required=PermissionLevel.READ):
    if user.est_administrateur() or stored_file.owner_id == user.id:
        return True

    perm = FilePermission.objects.filter(file=stored_file, user=user).first()
    if perm and _has_level(perm.level, required):
        return True

    if stored_file.folder and can_access_folder(user, stored_file.folder, required):
        return True
    return False


def shared_with_user_folders(user):
    return Folder.objects.filter(permissions__user=user, is_deleted=False).distinct()


def shared_with_user_files(user):
    return StoredFile.objects.filter(permissions__user=user, is_deleted=False).distinct()