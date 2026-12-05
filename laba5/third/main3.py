def validate_password(password):
    if not isinstance(password, str):
        raise TypeError("The password must be a string.")
    return (
        len(password) >= 8
        and any(c.isdigit() for c in password)
        and any(c.isupper() for c in password)
    )
