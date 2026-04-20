from __future__ import annotations


def _is_magic_name(name: str) -> bool:
    return name.startswith("__") and name.endswith("__")


# 3) Напишіть метаклас, який не дозволяє створювати класи з атрибутами,
#    що починаються з підкреслення.
#    Якщо клас містить такі атрибути, метаклас має викидати виняток.
#    Реалізуйте метаклас, який перевіряє атрибути класу на відповідність
#    цьому обмеженню.
#    Напишіть кілька класів з атрибутами, що починаються з підкреслення,
#    і переконайтеся, що буде викинуто виняток.
class NoUnderscoreAttributesMeta(type):
    """Forbids custom class attributes that start with a single underscore."""

    def __new__(
        mcls,
        name: str,
        bases: tuple[type, ...],
        namespace: dict[str, object],
    ) -> type:
        invalid_attrs = [
            attr_name
            for attr_name in namespace
            if attr_name.startswith("_") and not _is_magic_name(attr_name)
        ]

        if invalid_attrs:
            joined = ", ".join(invalid_attrs)
            raise TypeError(
                f"Class {name} contains forbidden underscore attributes: {joined}."
            )

        return super().__new__(mcls, name, bases, namespace)


class HelloMeta(type):
    """Adds hello() to each created class."""

    def __new__(
        mcls,
        name: str,
        bases: tuple[type, ...],
        namespace: dict[str, object],
    ) -> type:
        if "hello" not in namespace:

            def hello(self) -> None:
                print(f"Hello from {self.__class__.__name__}")

            namespace["hello"] = hello

        return super().__new__(mcls, name, bases, namespace)


# 4) Створіть метаклас, який автоматично додає в кожен клас метод hello(),
#    який виводить рядок "Hello from <ім'я класу>".
#    Реалізуйте метаклас, який додає метод hello() в кожен клас.
#    Напишіть кілька класів, що використовують цей метаклас,
#    і викличте метод hello() для кожного класу.
class NoForbiddenInheritanceMeta(type):
    """Blocks inheritance from base classes that contain 'Forbidden' in their name."""

    def __new__(
        mcls,
        name: str,
        bases: tuple[type, ...],
        namespace: dict[str, object],
    ) -> type:
        blocked_bases = [base.__name__ for base in bases if "Forbidden" in base.__name__]

        if blocked_bases:
            joined = ", ".join(blocked_bases)
            raise TypeError(
                f"Class {name} cannot inherit from forbidden bases: {joined}."
            )

        return super().__new__(mcls, name, bases, namespace)


# 5) Напишіть метаклас, який не дозволяє класам наслідувати інші класи,
#    якщо в імені батьківського класу є підрядок "Forbidden".
#    Реалізуйте метаклас, який перевіряє ім'я батьківського класу
#    та забороняє наслідування від класів із підрядком "Forbidden" в імені.
#    Напишіть кілька класів із цим метакласом і спробуйте створити клас,
#    що наслідується від забороненого класу.
class StringAttributesOnlyMeta(type):
    """Allows only string values for custom data attributes."""

    def __new__(
        mcls,
        name: str,
        bases: tuple[type, ...],
        namespace: dict[str, object],
    ) -> type:
        invalid_attrs: list[str] = []

        for attr_name, value in namespace.items():
            if _is_magic_name(attr_name):
                continue
            if callable(value) or isinstance(value, (staticmethod, classmethod, property)):
                continue
            if not isinstance(value, str):
                invalid_attrs.append(attr_name)

        if invalid_attrs:
            joined = ", ".join(invalid_attrs)
            raise TypeError(
                f"Class {name} has non-string attributes: {joined}."
            )

        return super().__new__(mcls, name, bases, namespace)


# 6) Створіть метаклас, який перевіряє, що кожен атрибут класу є рядком.
#    Якщо атрибут не є рядком — викидайте виняток.
#    Реалізуйте метаклас, який перевіряє тип атрибутів класу.
#    Напишіть клас із атрибутами різних типів (наприклад, рядками та числами)
#    і переконайтеся, що метаклас викидає виняток, якщо тип атрибута некоректний.
class UserInfo(metaclass=NoUnderscoreAttributesMeta):
    title = "Public title"
    description = "Visible description"


class User(metaclass=HelloMeta):
    role = "User"


class Admin(metaclass=HelloMeta):
    role = "Admin"


class BaseUser:
    pass


class ForbiddenUserBase:
    pass


class ClientUser(BaseUser, metaclass=NoForbiddenInheritanceMeta):
    note = "Allowed user inheritance"


class UserTextConfig(metaclass=StringAttributesOnlyMeta):
    app_name = "classwork_mvc_mvt"
    mode = "education"


def demo_metaclasses() -> None:
    print("3) NoUnderscoreAttributesMeta")
    print(f"Valid class: {UserInfo.title}, {UserInfo.description}")

    invalid_private_classes = [
        ("BrokenUser", {"_secret": "123"}),
        ("BrokenSettings", {"_token": "abc"}),
    ]

    for class_name, extra_namespace in invalid_private_classes:
        try:
            NoUnderscoreAttributesMeta(
                class_name,
                (),
                {"__module__": __name__, **extra_namespace},
            )
        except TypeError as error:
            print(f"{class_name}: {error}")

    print("\n4) HelloMeta")
    for instance in (User(), Admin()):
        instance.hello()

    print("\n5) NoForbiddenInheritanceMeta")
    print(f"Client user note: {ClientUser.note}")
    try:
        NoForbiddenInheritanceMeta(
            "BrokenChild",
            (ForbiddenUserBase,),
            {"__module__": __name__},
        )
    except TypeError as error:
        print(f"BrokenChild: {error}")

    print("\n6) StringAttributesOnlyMeta")
    print(f"Valid config: {UserTextConfig.app_name}, {UserTextConfig.mode}")
    try:
        StringAttributesOnlyMeta(
            "BrokenTextConfig",
            (),
            {"__module__": __name__, "name": "demo", "version": 1},
        )
    except TypeError as error:
        print(f"BrokenTextConfig: {error}")
