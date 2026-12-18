import database

current_user = None


def set_user(user):
    global current_user
    current_user = user


def clear_user():
    global current_user
    current_user = None


def get_username():
    if current_user:
        return current_user["username"]
    return None


def is_teacher():
    if current_user and current_user["level"] == database.LEVEL_TEACHER:
        return True
    return False
