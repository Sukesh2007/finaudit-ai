import argparse
from getpass import getpass

from sqlalchemy import select

from app.auth.service import replace_user_roles
from app.core.security import hash_password
from app.db.session import get_engine
from app.models.auth import Organization, User
from sqlalchemy.orm import sessionmaker


def provision_user(name: str, email: str, role_name: str, password: str) -> None:
    normalized_email = email.strip().lower()
    session_factory = sessionmaker(bind=get_engine(), expire_on_commit=False)
    with session_factory() as db:
        organization = db.scalar(select(Organization).where(Organization.slug == "default"))
        if organization is None:
            raise RuntimeError("Run the database migration before provisioning accounts.")

        user = db.scalar(
            select(User).where(
                User.organization_id == organization.id,
                User.email == normalized_email,
            )
        )
        if user is None:
            user = User(
                organization_id=organization.id,
                full_name=name.strip(),
                email=normalized_email,
                password_hash=hash_password(password),
                status="active",
            )
            db.add(user)
            db.flush()
        else:
            user.full_name = name.strip()
            user.password_hash = hash_password(password)
            user.status = "active"
        replace_user_roles(db, user, {role_name})
        db.commit()


def main() -> None:
    parser = argparse.ArgumentParser(description="Provision a controlled FinAudit AI account.")
    parser.add_argument("--name", required=True)
    parser.add_argument("--email", required=True)
    parser.add_argument(
        "--role",
        required=True,
        choices=["employee", "finance_auditor", "administrator"],
    )
    args = parser.parse_args()
    password = getpass("Password (input hidden): ")
    confirmation = getpass("Confirm password: ")
    if password != confirmation:
        parser.error("Passwords do not match.")
    if len(password) < 12:
        parser.error("Password must contain at least 12 characters.")
    provision_user(args.name, args.email, args.role, password)
    print(f"Provisioned active {args.role} account for {args.email.strip().lower()}.")


if __name__ == "__main__":
    main()
