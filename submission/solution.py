"""solution.py — функции модели и численные методы (требование условия).

Здесь только вычислительные функции. Вызовы для варианта 3, вывод таблиц
и построение графиков — в experiments.py. Численные методы интегрирования
реализовать самостоятельно: готовые интеграторы вместо собственной реализации
не использовать (main.tex, «Требования к выполнению»).

Файл общий: каждый добавляет функции в свой блок и не меняет чужие.
В experiments.py вызывать через `import solution` и `solution.<имя>`,
чтобы не конфликтовать в строках импорта.
"""

# ======================================================================
# Блок D (Филиппов Андрей) — квадратуры, разделы 1–2
# Что реализовать (main.tex: 192–247 — двойные, 409–435 — тройные):
#   * метод средних прямоугольников для двойного интеграла;
#   * метод трапеций для двойного интеграла;
#   * трёхмерная формула средних прямоугольников;
#   * аналитические значения интегралов и объёмов варианта 3 для сравнения.
# ======================================================================


# ======================================================================
# Блок A (Плешнев Арсений) — модель сервиса, п. 3.1 и 3.4
#   * T(lambda, c, mu), q*, s, rho; частные производные, эластичности;
#   * Phi(c1, c2), её аналитический градиент, c_i*, u0*, k*;
#   * численные частные производные и градиент (разности) — п. 3.5.1
#     (ими пользуется и блок C).
# ======================================================================


# ======================================================================
# Блок B (Попадюк Евгений) — прогнозы и устойчивость, п. 3.2–3.3
#   * прогнозы Тейлора 1–3 порядков по трафику и 2-го порядка по двум переменным;
#   * равновесие (q*, c*), матрица Якоби, собственные числа, A, k*.
# ======================================================================


def delay_forecast(spare, traffic_step, order, *, mu=0, resource_step=0):
    """Полином Тейлора задержки по изменению нагрузки, в секундах."""
    if spare <= 0 or order < 0:
        raise ValueError("Нужны положительный запас и неотрицательный порядок")
    ratio = (traffic_step - mu * resource_step) / spare
    polynomial = 1.0
    for _ in range(order):
        polynomial = 1 + ratio * polynomial
    return polynomial / spare


def regulator_linearization(traffic, mu, target, gain):
    """Матрица Якоби, собственные числа и порог затухающих колебаний."""
    from cmath import sqrt

    a = regulator_a(traffic, target)
    rate = mu * target
    jacobian = ((-a, -rate), (gain * a / rate, 0.0))
    root = sqrt(a * (a - 4 * gain))
    eigenvalues = ((-a - root) / 2, (-a + root) / 2)
    return jacobian, eigenvalues, a / 4


# ======================================================================
# Блок C (Дучин Кирилл) — симулятор и оптимизация, п. 3.5.3–3.6
#   * шаг метода Эйлера для системы модели;
#   * обнаружение колебаний (флаппинга);
#   * градиентный спуск с постоянным/убывающим шагом, проверка допустимости;
#   * симулятор с переменным трафиком lambda(t) и задержкой tau;
#   * средние затраты и оптимизация настроек (u0, k).
# Общая схема центральных разностей п. 3.5.1 используется в обоих спусках.
# ======================================================================

from array import array
from collections import deque
from itertools import repeat
from math import isfinite, sqrt


def regulator_equilibrium(traffic, mu, target):
    return target / (1 - target), traffic / (mu * target)


def regulator_a(traffic, target):
    return traffic * (1 - target) ** 2 / target


def simulate_euler(traffic, mu, target, gain, dt, steps, initial, *,
                   delay_steps=0, weights=(1.0, 1.0), record_every=1):
    """Явный Эйлер с постоянной предысторией, равной initial.

    traffic — число или последовательность левых значений на шагах.
    record_every=0 оставляет только средние затраты и экстремумы.
    """
    q, c = initial
    a, b = weights
    times, queues, resources = (array('d') for _ in range(3))
    if record_every:
        times.append(0.0)
        queues.append(q)
        resources.append(c)
    if not (0 < target < 1 and gain > 0 and dt > 0 and steps > 0
            and delay_steps >= 0 and isfinite(q + c) and q >= 0 and c > 0):
        raise ValueError('Недопустимые параметры моделирования')

    previous_queues = deque(repeat(q, delay_steps))
    inputs = repeat(traffic, steps) if isinstance(traffic, (int, float)) else traffic
    c_factor = dt * gain
    service_factor = dt * mu
    first_cost = a * c + b * q
    total = first_cost / 2
    min_q = max_q = q
    min_c = c
    next_record = record_every
    n = 0
    for n, arrivals in enumerate(inputs, 1):
        utilization = q / (1 + q)
        delayed_utilization = utilization
        if delay_steps:
            past_q = previous_queues.popleft()
            previous_queues.append(q)
            delayed_utilization = past_q / (1 + past_q)
        q, c = (q + dt * arrivals - service_factor * c * utilization,
                c + c_factor * c * (delayed_utilization / target - 1))
        if not (q >= 0 and c > 0 and isfinite(q + c)):
            raise ValueError(f'Траектория вышла из допустимой области на шаге {n}')
        if q < min_q:
            min_q = q
        if q > max_q:
            max_q = q
        if c < min_c:
            min_c = c
        cost = a * c + b * q
        total += cost
        if n == next_record or (record_every and n == steps):
            times.append(n * dt)
            queues.append(q)
            resources.append(c)
            next_record += record_every
        if n == steps:
            break

    if n != steps:
        raise ValueError('Недостаточно значений трафика для заданной сетки')
    mean_cost = (total - cost / 2) / steps
    return times, queues, resources, mean_cost, (min_q, max_q, min_c)


def alternating_extrema(series, equilibrium, tolerance):
    """Три чередующихся экстремума по разные стороны уровня равновесия."""
    sign = count = 0
    for left, value, right in zip(series, series[1:], series[2:]):
        deviation = value - equilibrium
        if deviation > tolerance and left < value >= right and sign != 1:
            sign = 1
            count += 1
        elif deviation < -tolerance and left > value <= right and sign != -1:
            sign = -1
            count += 1
        if count == 3:
            return True
    return False


def bisect_threshold(predicate, lower, upper, tolerance):
    """Интервал перехода от False к True при увеличении аргумента."""
    if predicate(lower) or not predicate(upper):
        raise ValueError('Границы не охватывают порог')
    while upper - lower > tolerance:
        middle = (lower + upper) / 2
        if predicate(middle):
            upper = middle
        else:
            lower = middle
    return lower, upper


def two_stage_cost(point, traffic, capacities, a, b):
    margins = [mu * resource - traffic for mu, resource in zip(capacities, point)]
    if min(margins) <= 0:
        return float('inf')
    return a * sum(point) + b * traffic * sum(1 / margin for margin in margins)


def optimal_resource(traffic, mu, a, b):
    load = traffic / mu
    return load + sqrt(b * load / a)


def central_gradient(function, point, steps):
    """Центральные разности по координатам, схема п. 3.5.1."""
    derivatives = []
    for index, step in enumerate(steps):
        plus, minus = list(point), list(point)
        plus[index] += step
        minus[index] -= step
        derivatives.append((function(tuple(plus)) - function(tuple(minus))) / (2 * step))
    return tuple(derivatives)


def descend(function, initial, diff_steps, step_rule, tolerance, limit, *, backtrack=False):
    """Спуск в координатах function; inf помечает недопустимую точку."""
    point = tuple(initial)
    value = function(point)
    if not isfinite(value):
        raise ValueError('Недопустимая начальная точка спуска')
    path, values = [point], [value]
    for iteration in range(limit + 1):
        gradient = central_gradient(function, point, diff_steps)
        if not all(map(isfinite, gradient)):
            raise ValueError('Окрестность точки спуска недопустима')
        if max(map(abs, gradient)) <= tolerance:
            return path, values, gradient
        if iteration == limit:
            break

        step = step_rule(iteration)
        for _ in range(20 if backtrack else 1):
            candidate = tuple(x - step * derivative for x, derivative in zip(point, gradient))
            candidate_value = function(candidate)
            allowed = (value - 1e-4 * step * sum(g ** 2 for g in gradient)
                       if backtrack else value + 1e-12)
            if isfinite(candidate_value) and candidate_value <= allowed:
                break
            step /= 2
        else:
            raise ValueError('Не найден допустимый шаг, уменьшающий затраты')
        point, value = candidate, candidate_value
        path.append(point)
        values.append(value)
    raise ValueError(f'Спуск не достиг допуска за {limit} обновлений: {point}, градиент {gradient}')
