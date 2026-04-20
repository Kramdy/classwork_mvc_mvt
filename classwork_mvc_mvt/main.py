from descriptors import demo_descriptors
from metaclasses import demo_metaclasses
from protocols_examples import demo_protocols


def main() -> None:
    title = "CLASSWORK MVC_MVT"
    separator = "=" * len(title)

    print(title)
    print(separator)
    demo_descriptors()

    print("\n" + separator)
    demo_metaclasses()

    print("\n" + separator)
    demo_protocols()


if __name__ == "__main__":
    main()
