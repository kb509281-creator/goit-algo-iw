"""Навчальний приклад: три методи локальної оптимізації функції Сфери."""
import math
import random


def sphere_function(x):
    return sum(xi ** 2 for xi in x)


def _validate(bounds, iterations, epsilon):
    if not bounds or any(lo > hi for lo, hi in bounds):
        raise ValueError("Некоректні межі")
    if iterations < 0 or epsilon <= 0:
        raise ValueError("iterations має бути >= 0, epsilon > 0")


def _random_point(bounds):
    return [random.uniform(lo, hi) for lo, hi in bounds]


def _clamp(value, bound):
    lo, hi = bound
    return min(hi, max(lo, value))


def _accept_small_change(old, new, old_value, new_value, epsilon):
    return abs(old_value - new_value) < epsilon or math.dist(old, new) < epsilon


def hill_climbing(func, bounds, iterations=1000, epsilon=1e-6):
    _validate(bounds, iterations, epsilon)
    point = _random_point(bounds)
    value = func(point)
    step = max(hi - lo for lo, hi in bounds) / 4

    for _ in range(iterations):
        # Оглядаємо всіх сусідів і беремо найкращого.
        if step < epsilon:
            break
        best_point, best_value = point, value
        for i, bound in enumerate(bounds):
            for direction in (-1, 1):
                neighbor = point.copy()
                neighbor[i] = _clamp(point[i] + direction * step, bound)
                candidate = func(neighbor)
                if candidate < best_value:
                    best_point, best_value = neighbor, candidate

        if best_value >= value:
            step *= 0.5
            continue

        converged = _accept_small_change(point, best_point, value, best_value, epsilon)
        point, value = best_point, best_value
        if converged:
            break
    return point, value


def random_local_search(func, bounds, iterations=1000, epsilon=1e-6):
    _validate(bounds, iterations, epsilon)
    point = _random_point(bounds)
    value = func(point)
    radius = max(hi - lo for lo, hi in bounds) / 2
    failures = 0

    for _ in range(iterations):
        if radius < epsilon:
            break
        neighbor = [
            _clamp(x + random.uniform(-radius, radius), bound)
            for x, bound in zip(point, bounds)
        ]
        candidate = func(neighbor)

        if candidate < value:
            converged = _accept_small_change(point, neighbor, value, candidate, epsilon)
            point, value = neighbor, candidate
            failures = 0
            if converged:
                break
        else:
            failures += 1
            if failures >= 12:
                radius *= 0.5
                failures = 0
    return point, value


def simulated_annealing(func, bounds, iterations=1000, temp=1000,
                        cooling_rate=0.95, epsilon=1e-6):
    _validate(bounds, iterations, epsilon)
    if temp <= 0 or not 0 < cooling_rate < 1:
        raise ValueError("temp > 0 та 0 < cooling_rate < 1")
    point = _random_point(bounds)
    value = func(point)
    best_point, best_value = point.copy(), value
    initial_radius = max(hi - lo for lo, hi in bounds) / 2

    for _ in range(iterations):
        if temp < epsilon:
            break
        # Розмір околу поступово зменшується разом з температурою.
        radius = initial_radius * math.sqrt(temp / (temp + 1))
        neighbor = [
            _clamp(x + random.uniform(-radius, radius), bound)
            for x, bound in zip(point, bounds)
        ]
        candidate = func(neighbor)
        delta = candidate - value

        # Гірший сусід іноді приймається, щоб вийти з локального мінімуму.
        if delta < 0 or random.random() < math.exp(-delta / temp):
            old_point, old_value = point, value
            point, value = neighbor, candidate
            if value < best_value:
                best_point, best_value = point.copy(), value
                if _accept_small_change(old_point, point, old_value, value, epsilon):
                    break
        temp *= cooling_rate
    return best_point, best_value


if __name__ == '__main__':
    bounds = [(-5, 5), (-5, 5)]
    for name, algorithm in [
        ("Hill Climbing", hill_climbing),
        ("Random Local Search", random_local_search),
        ("Simulated Annealing", simulated_annealing),
    ]:
        random.seed(42)  # Для відтворюваного порівняння.
        solution, value = algorithm(sphere_function, bounds)
        print(f"{name}:\nРозв'язок: {solution}  Значення: {value:.10g}\n")
