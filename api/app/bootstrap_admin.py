from getpass import getpass
from sqlalchemy import select
from app.core import security
from app.db.session import SessionLocal
from app.models.identity import Permission, Role, RolePermission, User, UserRole
from app.schemas.user import UserCreate

def main():
    with SessionLocal() as db:
        if db.scalar(select(Role).where(Role.name == "System Administrator")):
            raise SystemExit("Admin role पहिले नै छ")
        data = UserCreate(
            username=input("Username: ").strip(),
            full_name=input("पूरा नाम: ").strip(),
            temporary_password=getpass("Temporary password: "))
        user = User(
            username=data.username, full_name=data.full_name,
            password_hash=security.hash_password(data.temporary_password),
            account_status="ACTIVE")
        role = Role(name="System Administrator")
        db.add_all([user, role])
        db.flush()
        db.add(UserRole(user_id=user.id, role_id=role.id))
        for code in ("user.read", "user.manage"):
            perm = db.scalar(select(Permission).where(Permission.code == code))
            if perm is None:
                perm = Permission(code=code)
                db.add(perm)
                db.flush()
            db.add(RolePermission(role_id=role.id, permission_id=perm.id))
        db.commit()
        print("Admin बनाइयो")

if __name__ == "__main__":
    main()
