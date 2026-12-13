
from django.contrib.auth.base_user import BaseUserManager


class UserManager(BaseUserManager):

    def create_user(self, email, password=None, **extra_fields):

        if not email:
            raise ValueError("Email address is required.")

        if not password:
            raise ValueError("A password is required.")

        email = self.normalize_email(email)

        # Public registration can only create customer accounts.
        extra_fields.pop("role", None)
        extra_fields["is_staff"] = False
        extra_fields["is_superuser"] = False

        user = self.model(
            email=email,
            role="CUSTOMER",
            **extra_fields
        )

        user.set_password(password)
        user.save(using=self._db)

        return user

    def create_superuser(self, email, password=None, **extra_fields):

        if not email:
            raise ValueError("Email address is required.")

        if not password:
            raise ValueError("A password is required for superusers.")

        extra_fields.pop("role", None)

        extra_fields["is_staff"] = True
        extra_fields["is_superuser"] = True

        user = self.model(
            email=self.normalize_email(email),
            role="ADMIN",
            **extra_fields
        )

        user.set_password(password)
        user.save(using=self._db)

        return user
