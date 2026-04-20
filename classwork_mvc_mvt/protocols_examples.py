from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from math import pi, sqrt
from typing import Protocol, runtime_checkable


def _ensure_positive(name: str, value: float) -> None:
    if value <= 0:
        raise ValueError(f"{name} must be greater than zero.")


# 7) Створіть протокол Shape, який вимагає реалізації методу area()
#    для обчислення площі фігури.
#    Реалізуйте кілька класів, таких як Circle, Rectangle і Triangle,
#    які будуть реалізовувати цей протокол.
#    Напишіть функцію, яка приймає об'єкти, що реалізують протокол Shape,
#    і виводить їх площу.
#    Протокол Shape має містити метод area().
#    Класи Circle, Rectangle і Triangle повинні реалізовувати метод area(),
#    відповідний їхній геометричній формі.
#    Функція print_area() має приймати об'єкт, що реалізує протокол Shape,
#    і виводити площу.
@runtime_checkable
class Shape(Protocol):
    def area(self) -> float:
        ...


@dataclass
class Circle:
    radius: float

    def __post_init__(self) -> None:
        _ensure_positive("radius", self.radius)

    def area(self) -> float:
        return pi * self.radius ** 2


@dataclass
class Rectangle:
    width: float
    height: float

    def __post_init__(self) -> None:
        _ensure_positive("width", self.width)
        _ensure_positive("height", self.height)

    def area(self) -> float:
        return self.width * self.height


@dataclass
class Triangle:
    side_a: float
    side_b: float
    side_c: float

    def __post_init__(self) -> None:
        _ensure_positive("side_a", self.side_a)
        _ensure_positive("side_b", self.side_b)
        _ensure_positive("side_c", self.side_c)

        if (
            self.side_a + self.side_b <= self.side_c
            or self.side_a + self.side_c <= self.side_b
            or self.side_b + self.side_c <= self.side_a
        ):
            raise ValueError("Triangle sides do not satisfy the triangle inequality.")

    def area(self) -> float:
        semi_perimeter = (self.side_a + self.side_b + self.side_c) / 2
        return sqrt(
            semi_perimeter
            * (semi_perimeter - self.side_a)
            * (semi_perimeter - self.side_b)
            * (semi_perimeter - self.side_c)
        )


def print_area(shape: Shape) -> None:
    print(f"{type(shape).__name__} area: {shape.area():.2f}")


# 8) Створіть протокол Serializable, який вимагає реалізації методу serialize().
#    Реалізуйте два класи: Person і Book, які будуть реалізовувати цей метод
#    для перетворення об'єктів у рядковий формат JSON.
#    Протокол Serializable має містити метод serialize().
#    Класи Person і Book повинні реалізовувати метод serialize(),
#    що повертає рядок у форматі JSON.
#    Напишіть функцію serialize_object(), яка прийматиме об'єкт
#    і викликатиме його метод serialize().
@runtime_checkable
class Serializable(Protocol):
    def serialize(self) -> str:
        ...


@dataclass
class Person:
    name: str
    age: int

    def serialize(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False)


@dataclass
class Book:
    title: str
    author: str
    year: int

    def serialize(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False)


def serialize_object(obj: Serializable) -> str:
    serialized = obj.serialize()
    print(f"{type(obj).__name__}: {serialized}")
    return serialized


def demo_protocols() -> None:
    print("7) Shape protocol")
    shapes: list[Shape] = [
        Circle(3),
        Rectangle(4, 6),
        Triangle(3, 4, 5),
    ]

    for shape in shapes:
        print_area(shape)

    print("\n8) Serializable protocol")
    objects: list[Serializable] = [
        Person("Tatyana", 37),
        Book("Python Basics", "John Doe", 2024),
    ]

    for item in objects:
        serialize_object(item)
