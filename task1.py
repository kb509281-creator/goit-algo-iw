"""Навчальний приклад: жадібне покриття множини предметів."""
from dataclasses import dataclass, field, replace


@dataclass
class Teacher:
    first_name: str
    last_name: str
    age: int
    email: str
    can_teach_subjects: set[str]
    assigned_subjects: set[str] = field(default_factory=set)


def create_schedule(subjects, teachers):
    """Повертає список викладачів із призначеннями або None, якщо це неможливо."""
    remaining = set(subjects)
    available = list(teachers)
    schedule = []

    while remaining:
        if not available:
            return None

        # Вибираємо найбільше покриття; за рівності — молодшого.
        best = min(
            available,
            key=lambda t: (-len(t.can_teach_subjects & remaining), t.age),
        )
        covered = best.can_teach_subjects & remaining
        if not covered:
            return None

        # Копія не змінює початкові дані і дозволяє повторний виклик.
        schedule.append(replace(best, assigned_subjects=covered))
        remaining -= covered
        available.remove(best)

    return schedule


def sample_data():
    subjects = {'Математика', 'Фізика', 'Хімія', 'Інформатика', 'Біологія'}
    teachers = [
        Teacher('Олександр', 'Іваненко', 45, 'o.ivanenko@example.com', {'Математика', 'Фізика'}),
        Teacher('Марія', 'Петренко', 38, 'm.petrenko@example.com', {'Хімія'}),
        Teacher('Сергій', 'Коваленко', 50, 's.kovalenko@example.com', {'Інформатика', 'Математика'}),
        Teacher('Наталія', 'Шевченко', 29, 'n.shevchenko@example.com', {'Біологія', 'Хімія'}),
        Teacher('Дмитро', 'Бондаренко', 35, 'd.bondarenko@example.com', {'Фізика', 'Інформатика'}),
        Teacher('Олена', 'Гриценко', 42, 'o.grytsenko@example.com', {'Біологія'}),
    ]
    return subjects, teachers


def print_schedule(schedule):
    if schedule is None:
        print("Неможливо покрити всі предмети наявними викладачами.")
        return
    print("Розклад занять:")
    for teacher in schedule:
        print(f"{teacher.first_name} {teacher.last_name}, {teacher.age} років, email: {teacher.email}")
        print(f"  Викладає предмети: {', '.join(sorted(teacher.assigned_subjects))}")
    print(f"Усього викладачів: {len(schedule)}")


if __name__ == '__main__':
    subjects, teachers = sample_data()
    print_schedule(create_schedule(subjects, teachers))
