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


def midpoint_rule(function, limits, n):
    """Составная формула средних прямоугольников в 2D или 3D."""
    import numpy as np

    steps = [(upper - lower) / n for lower, upper in limits]
    axes = [lower + (np.arange(n) + 0.5) * step
            for (lower, _), step in zip(limits, steps)]
    nodes = np.meshgrid(*axes, indexing="ij", sparse=True)
    values = np.broadcast_to(function(*nodes), (n,) * len(limits))
    return float(np.prod(steps) * np.sum(values))


def trapezoid_2d(function, limits, n):
    """Составная формула трапеций с весами узлов по двум осям."""
    import numpy as np

    (a, b), (c, d) = limits
    x = np.linspace(a, b, n + 1)[:, None]
    y = np.linspace(c, d, n + 1)[None, :]
    weights = np.ones(n + 1)
    weights[[0, -1]] = 0.5
    return float((b-a) * (d-c) / n**2
                 * np.sum(weights[:, None] * weights[None, :] * function(x, y)))


def exact_integral_11(a, b):
    return a*b*(a*a/3 + a*b/4 + b*b/3)


def exact_integral_12(a, b):
    return a*b*(a+b)/6


def exact_integral_21(a, b, c):
    return a*b*c*(a*a+b*b+c*c)/3


def exact_integral_22(radius, height):
    from math import pi
    return pi*(radius**2*(height+height**2/2)/2 + height*radius**4/4)


def exact_integral_23(radius):
    from math import pi
    return 2*pi*radius**5/15


# ======================================================================
# Блок A (Плешнев Арсений) — модель сервиса, п. 3.1 и 3.4
#   * T(lambda, c, mu), q*, s, rho; частные производные, эластичности;
#   * Phi(c1, c2), её аналитический градиент, c_i*, u0*, k*;
#   * численные частные производные и градиент (разности) — п. 3.5.1
#     (ими пользуется и блок C).
# ======================================================================

from math import sqrt


def steady_state(traffic, mu, resource):
    """Равновесие при фиксированном ресурсе: (q*, T, s, rho)."""
    spare = mu * resource - traffic
    if spare <= 0:
        raise ValueError('Запас мощности должен быть положительным')
    rho = traffic / (mu * resource)
    return rho / (1 - rho), 1 / spare, spare, rho


def delay(traffic, resource, mu):
    """Задержка в равновесии T = 1/s, с; s = mu*c - lambda."""
    return 1 / (mu * resource - traffic)


def delay_partials(traffic, mu, resource):
    """Аналитические производные задержки (T_lambda, T_c, T_mu) в рабочей точке."""
    spare = mu * resource - traffic
    return 1 / spare ** 2, -mu / spare ** 2, -resource / spare ** 2


def elasticities(traffic, mu, resource):
    """Эластичности задержки (E_lambda, E_c) в рабочей точке."""
    queue, current, spare, rho = steady_state(traffic, mu, resource)
    by_traffic, by_resource, _ = delay_partials(traffic, mu, resource)
    return traffic / current * by_traffic, resource / current * by_resource


def partial(function, point, index, step, central=True):
    """Численная частная производная по координате index.

    central=True — центральная разность (порядок h^2), иначе односторонняя (порядок h).
    """
    plus, minus = list(point), list(point)
    plus[index] += step
    if central:
        minus[index] -= step
        return (function(*plus) - function(*minus)) / (2 * step)
    return (function(*plus) - function(*minus)) / step


def numerical_gradient(function, point, step, central=True):
    """Численный градиент; step — число или шаги по координатам."""
    steps = step if isinstance(step, (tuple, list)) else [step] * len(point)
    return tuple(partial(function, point, index, h, central)
                 for index, h in enumerate(steps))


def stage_cost(resource, traffic, mu, a, b):
    """Затраты одного звена: Phi_i(c_i) = a*c_i + b*lambda/(mu*c_i - lambda)."""
    return a * resource + b * traffic / (mu * resource - traffic)


def cost_partials(point, traffic, capacities, a, b):
    """Аналитический градиент Phi(c1, c2): a - b*lambda*mu_i/s_i^2."""
    return tuple(a - b * traffic * mu / (mu * resource - traffic) ** 2
                 for mu, resource in zip(capacities, point))


def flapping_threshold(traffic, target):
    """Порог колебаний из п. 3.3: (A, k*), A = lambda*(1-u0)^2/u0, k* = A/4."""
    big_a = traffic * (1 - target) ** 2 / target
    return big_a, big_a / 4


def constrained_split_closed(traffic, capacities, total):
    """Распределение при c1 + c2 = N в замкнутой форме.

    Условие mu1/s1^2 = mu2/s2^2 равносильно (c1 - R1)/(c2 - R2) = sqrt(mu2/mu1).
    """
    first, second = (traffic / mu for mu in capacities)
    ratio = sqrt(capacities[1] / capacities[0])
    second += (total - first - second) / (1 + ratio)
    return total - second, second


def constrained_split_numeric(traffic, capacities, total, a, b, tolerance=1e-12):
    """То же численно: бисекция корня Phi_c1(c1) - Phi_c2(N - c1) на интервале (R1, N - R2)."""
    def difference(first):
        gradient = cost_partials((first, total - first), traffic, capacities, a, b)
        return gradient[0] - gradient[1]

    lower, upper = traffic / capacities[0], total - traffic / capacities[1]
    if lower >= upper:
        raise ValueError('N <= R1 + R2: допустимого распределения нет')
    while upper - lower > tolerance:
        middle = (lower + upper) / 2
        if difference(middle) > 0:
            upper = middle
        else:
            lower = middle
    return (lower + upper) / 2, total - (lower + upper) / 2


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
