import turtle


def koch_segment(t: turtle.Turtle, length: float, level: int) -> None:
    # рекурсивний відрізок Коха
    if level == 0:
        t.forward(length)
        return

    part = length / 3.0
    koch_segment(t, part, level - 1)
    t.left(60)
    koch_segment(t, part, level - 1)
    t.right(120)
    koch_segment(t, part, level - 1)
    t.left(60)
    koch_segment(t, part, level - 1)


def draw_snowflake(level: int, length: float = 320) -> None:
    screen = turtle.Screen()
    screen.title(f"Сніжинка Коха — рівень {level}")

    t = turtle.Turtle()
    t.speed(0)
    t.hideturtle()

    t.penup()
    t.goto(-length / 2, length / 3)
    t.pendown()

    # сніжинка Коха складається з 3 однакових сторін (крива Коха)
    for _ in range(3):
        koch_segment(t, length, level)
        t.right(120)

    turtle.done()


def read_level() -> int | None:
    # повторюємо введення, доки користувач не введе коректне значення
    while True:
        raw = input("Введіть рівень рекурсії (0..7) або 'q' для виходу: ").strip()
        if raw.lower() == "q":
            return None

        try:
            level = int(raw)
        except ValueError:
            print("[!] Потрібно ввести ціле число.")
            continue

        if 0 <= level <= 7:
            return level

        print("[!] Рівень має бути в межах 0..7.")


def main() -> None:
    level = read_level()
    if level is None:
        print("Завершено.")
        return

    draw_snowflake(level)


if __name__ == "__main__":
    main()