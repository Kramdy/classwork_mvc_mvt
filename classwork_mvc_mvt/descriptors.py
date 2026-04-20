from __future__ import annotations

import logging
import sys
from typing import Any


logging.basicConfig(
    level=logging.INFO,
    format="[LOG] %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


# 1) Створіть дескриптор PositiveValue, який:
#    Дозволяє встановлювати лише додатні числа.
#    Використайте цей дескриптор у класі BankAccount для перевірки балансу рахунку.
#    Додайте можливість створити об'єкт BankAccount із заданим ім'ям власника
#    та початковими коштами.
#    Якщо спробувати встановити від'ємне значення або нуль — викидається ValueError.
#
#    Додайте ще один дескриптор Name для перевірки імені власника:
#    - Ім'я має бути рядком.
#    - Ім'я має містити лише літери та починатися з великої.
class PositiveValue:
    """Allows only positive numeric values."""

    def __set_name__(self, owner: type, name: str) -> None:
        self.public_name = name
        self.private_name = f"_{owner.__name__}__{name}"

    def __get__(self, instance: Any, owner: type | None = None) -> Any:
        if instance is None:
            return self
        return getattr(instance, self.private_name)

    def __set__(self, instance: Any, value: Any) -> None:
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise TypeError(f"{self.public_name} must be an int or float.")
        if value <= 0:
            raise ValueError(f"{self.public_name} must be greater than zero.")
        setattr(instance, self.private_name, value)


class Name:
    """Validates that the name is a capitalized string with letters only."""

    def __set_name__(self, owner: type, name: str) -> None:
        self.public_name = name
        self.private_name = f"_{owner.__name__}__{name}"

    def __get__(self, instance: Any, owner: type | None = None) -> Any:
        if instance is None:
            return self
        return getattr(instance, self.private_name)

    def __set__(self, instance: Any, value: Any) -> None:
        if not isinstance(value, str):
            raise TypeError(f"{self.public_name} must be a string.")

        clean_value = value.strip()
        if not clean_value:
            raise ValueError(f"{self.public_name} cannot be empty.")
        if not clean_value.isalpha():
            raise ValueError(f"{self.public_name} must contain only letters.")
        if not clean_value[0].isupper():
            raise ValueError(
                f"{self.public_name} must start with an uppercase letter."
            )

        setattr(instance, self.private_name, clean_value)


class LogDescriptor:
    """Logs every read and write access to the managed attribute."""

    def __init__(self, default: Any = None) -> None:
        self.default = default

    def __set_name__(self, owner: type, name: str) -> None:
        self.public_name = name
        self.private_name = f"_{owner.__name__}__{name}"

    def __get__(self, instance: Any, owner: type | None = None) -> Any:
        if instance is None:
            return self

        value = getattr(instance, self.private_name, self.default)
        logger.info(
            "Read %s.%s -> %r",
            type(instance).__name__,
            self.public_name,
            value,
        )
        return value

    def __set__(self, instance: Any, value: Any) -> None:
        old_value = getattr(instance, self.private_name, self.default)
        logger.info(
            "Write %s.%s: %r -> %r",
            type(instance).__name__,
            self.public_name,
            old_value,
            value,
        )
        setattr(instance, self.private_name, value)


class BankAccount:
    owner = Name()
    balance = PositiveValue()

    def __init__(self, owner: str, balance: float) -> None:
        self.owner = owner
        self.balance = balance

    def deposit(self, amount: float) -> None:
        if not isinstance(amount, (int, float)) or isinstance(amount, bool):
            raise TypeError("Deposit amount must be numeric.")
        if amount <= 0:
            raise ValueError("Deposit amount must be greater than zero.")
        self.balance = self.balance + amount

    def __repr__(self) -> str:
        return f"BankAccount(owner={self.owner!r}, balance={self.balance!r})"


class UserProfile:
    status = LogDescriptor("new")
    email = LogDescriptor("")

    def __init__(self, status: str, email: str) -> None:
        self.status = status
        self.email = email


# 2) Створіть дескриптор LogDescriptor, який:
#    Логує кожен доступ до атрибута, включаючи читання та запис.
def demo_descriptors() -> None:
    print("1) Descriptors")
    account = BankAccount("Tatyana", 1500.0)
    print(account)

    account.deposit(250.0)
    print(f"Balance after deposit: {account.balance}")

    checks = [
        ("Invalid balance", lambda: setattr(account, "balance", 0)),
        ("Invalid owner", lambda: BankAccount("tatyana1", 500)),
    ]

    for title, action in checks:
        try:
            action()
        except (TypeError, ValueError) as error:
            print(f"{title}: {error}")

    print("\n2) LogDescriptor")
    profile = UserProfile("active", "tatyana@example.com")
    print(f"Profile status: {profile.status}")
    profile.status = "blocked"
    print(f"Updated status: {profile.status}")
