"""Users and roles: User, Admin, Staff (permissions)"""

import hashlib


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# Inheritance: Admin and Staff are kinds of User
class User:
    role = "User"
    permissions = []

    def __init__(self, username, password_hash):
        self.username = username
        self.password_hash = password_hash

    def can(self, action):
        return action in self.permissions

    def to_dict(self):
        return {"username": self.username,
                "password_hash": self.password_hash, "role": self.role}


class Admin(User):
    role = "Admin"
    permissions = ["view_products", "manage_products", "set_min_stock",
                   "manage_categories", "manage_suppliers", "manage_users",
                   "stock_in", "stock_out", "low_stock",
                   "view_all_history", "reports", "dashboard"]
    
    def change_password(self, user, old_password, new_password):
            self.check(user, "change_password")
            if user.password_hash != hash_password(old_password):
                raise ValueError("Old password is wrong.")
            if len(new_password) < 4:
                raise ValueError("New password needs at least 4 characters.")
            user.password_hash = hash_password(new_password)
            self.save()


class Staff(User):
    role = "Staff"
    permissions = ["view_products", "view_suppliers", "stock_in",
                   "stock_out", "low_stock", "view_own_history"]
    
    def change_password(self, user, old_password, new_password):
            self.check(user, "change_password")
            if user.password_hash != hash_password(old_password):
                raise ValueError("Old password is wrong.")
            if len(new_password) < 4:
                raise ValueError("New password needs at least 4 characters.")
            user.password_hash = hash_password(new_password)
            self.save()


def make_user(username, password_hash, role):
    if role == "Admin":
        return Admin(username, password_hash)
    return Staff(username, password_hash)

