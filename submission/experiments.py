"""experiments.py — вычисления на данных варианта 3 и построение графиков.

Требование условия: в solution.py — функции модели и численные методы,
здесь — их вызовы для своего варианта, вывод таблиц и сохранение рисунков.

Запуск (из папки submission, с активированным .venv):
    python experiments.py 2.2      # одна часть (номер = номер задания в отчёте)
    python experiments.py          # все реализованные части

Правила:
  * каждая часть — отдельная функция task_<номер>; добавляй только свои;
  * функции модели и методов вызывать через `import solution` (solution.<имя>);
  * рисунки сохранять в figures/ с префиксом номера задания (2-2-error.pdf);
  * незаполненная часть помечена NotImplementedError — она пропускается с пометкой.
"""

import os
import sys

# Единая логарифмическая сетка шагов для численных производных (п. 3.1 и 3.5.1).
DIFFERENCE_STEPS = (-12, 2, 561)


def _difference_scan(solution, function, point, index, exact, central=True):
    """Перебор общей сетки шагов: шаги, оценки, ошибки и индекс минимума."""
    import numpy as np

    steps = np.logspace(*DIFFERENCE_STEPS)
    estimates = np.array([
        solution.partial(function, point, index, h, central) for h in steps
    ])
    errors = np.abs(estimates - exact)
    return steps, estimates, errors, int(np.argmin(errors))


def _sci_label(step):
    """Подпись шага в едином научном формате с русской десятичной запятой."""
    from math import floor, log10

    exponent = floor(log10(abs(step)))
    mantissa = step / 10 ** exponent
    if round(mantissa, 1) >= 10:
        mantissa /= 10
        exponent += 1
    text = f'{mantissa:.1f}'.replace('.', '{,}')
    return f'$h \\approx {text} \\cdot 10^{{{exponent}}}$'


# Блок D. Параметры варианта 3 из приложения А.
_A, _B, _C = 2, 3, 1
_R, _H = 1, 3
_N2 = (4, 8, 16, 32, 64)
_N3 = (8, 16, 32, 64)


def _plot_d_error(path, series, length, exact):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FixedLocator, FuncFormatter, MaxNLocator, NullFormatter

    def format_decimal(value, _position=None):
        return f"{value:.8f}".rstrip("0").rstrip(".").replace(".", ",")

    fig, (results, errors) = plt.subplots(
        1, 2, figsize=(8.6, 2.55), sharex=True, layout="constrained"
    )
    steps = set()
    for label, rows in series.items():
        h, values = zip(*[(length/n, value) for n, value, _, _ in rows])
        line, = results.semilogx(h, values, "o-", label=label, markersize=4)
        steps.update(h)
        valid = [(length/n, error) for n, _, error, _ in rows
                 if error > 1e-14 * abs(exact)]
        if valid:
            h, error = zip(*valid)
            errors.loglog(h, error, "o-", color=line.get_color(), markersize=4)

    comparison = "=" if float(exact).is_integer() else "≈"
    results.axhline(exact, color="0.28", linestyle="--", linewidth=1.1,
                    label=f"Точное I {comparison} {format_decimal(exact)}")
    results.set(title="Вычисленный и точный интеграл", ylabel="$I_n$")
    errors.set(title="Абсолютная ошибка", ylabel=r"$|I_n-I|$")
    results.yaxis.set_major_locator(MaxNLocator(nbins=5))
    if steps:
        results.xaxis.set_major_locator(FixedLocator(sorted(steps)))
    decimal_label = FuncFormatter(format_decimal)
    for ax in (results, errors):
        ax.set_xlabel("$h$")
        ax.tick_params(labelsize=8)
        ax.xaxis.set_major_formatter(decimal_label)
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.yaxis.set_major_formatter(decimal_label)
        ax.yaxis.set_minor_formatter(NullFormatter())
        ax.grid(which="major", alpha=0.28)
    fig.legend(*results.get_legend_handles_labels(), loc="outside lower center",
               ncols=3, fontsize=9, frameon=False)
    fig.savefig(path)
    plt.close(fig)


def _region_d_2d(path, vertices, title):
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(4.5, 3.1), layout="constrained")
    xs, ys = zip(*(vertices + [vertices[0]]))
    ax.fill(xs, ys, alpha=0.2)
    ax.plot(xs, ys, "o-")
    for x, y in vertices:
        ax.annotate(f"({x}, {y})", (x, y), xytext=(4, 4), textcoords="offset points")
    ax.set(xlabel="$x$", ylabel="$y$", title=title, aspect="equal")
    ax.margins(0.13)
    ax.grid(alpha=0.3)
    fig.savefig(path)
    plt.close(fig)


def _plot_d_rectangle_cells(prefix, function, a, b, n):
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.patches import Rectangle
    from matplotlib.ticker import FuncFormatter

    hx, hy = a/n, b/n
    xs = np.linspace(0, a, n+1)
    ys = np.linspace(0, b, n+1)
    blue, edge, orange = "#80b5df", "#31658b", "#f5ab5b"
    fmt = FuncFormatter(lambda value, _: f"{value:g}".replace(".", ","))

    fig, ax = plt.subplots(figsize=(3.6, 3.25), layout="constrained")
    ax.add_patch(Rectangle((0, 0), a, b, facecolor=blue, alpha=0.25))
    ax.add_patch(Rectangle((0, 0), hx, hy, facecolor=orange))
    ax.vlines(xs, 0, b, color=edge, lw=0.9)
    ax.hlines(ys, 0, a, color=edge, lw=0.9)
    ax.plot(hx/2, hy/2, "o", ms=4, color="#8c430e")
    ax.set(xlabel="$x$", ylabel="$y$", aspect="equal",
           xlim=(-0.09*a, 1.09*a), ylim=(-0.05*b, 1.05*b),
           xticks=xs, yticks=ys)
    ax.xaxis.set_major_formatter(fmt)
    ax.yaxis.set_major_formatter(fmt)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(prefix + "-region.pdf")
    plt.close(fig)

    x, y = (grid.ravel() for grid in np.meshgrid(xs[:-1], ys[:-1]))
    heights = function(x+hx/2, y+hy/2)
    fig = plt.figure(figsize=(4.8, 3.25))
    ax = fig.add_axes((0.04, 0.13, 0.87, 0.84), projection="3d", proj_type="ortho")
    ax.bar3d(x, y, np.zeros_like(heights), hx, hy, heights,
             color=[orange] + [blue]*(len(heights)-1),
             edgecolor=edge, linewidth=0.5, shade=True)
    ax.set(xlim=(0, a), ylim=(0, b), zlim=(0, 1.08*max(heights)),
           xticks=[0, a/2, a], yticks=[0, b/2, b], zticks=[0, 5, 10, 15])
    ax.set_xlabel("$x$", labelpad=0)
    ax.set_ylabel("$y$", labelpad=0)
    ax.set_zlabel("$z$", labelpad=2)
    ax.xaxis.set_major_formatter(fmt)
    ax.yaxis.set_major_formatter(fmt)
    ax.tick_params(pad=0, labelsize=9)
    ax.set_box_aspect((a, b, 2.8))
    ax.view_init(elev=27, azim=-56)
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.pane.set_facecolor("white")
    fig.savefig(prefix + "-columns.pdf")
    plt.close(fig)


def _region_d_3d(path, title, labels, surfaces=(), lines=(), radius=None, height=None):
    import matplotlib.pyplot as plt
    import numpy as np

    fig = plt.figure(figsize=(5.4, 3.8), layout="constrained")
    ax = fig.add_subplot(projection="3d")
    points = []
    for x, y, z in surfaces:
        ax.plot_surface(x, y, z, color="tab:blue", alpha=0.32)
        points.append(np.array([x.ravel(), y.ravel(), z.ravel()]))
    for line in lines:
        xyz = np.asarray(line).T
        ax.plot(*xyz, color="tab:blue", linewidth=1.2)
        points.append(xyz)
    ranges = np.concatenate(points, axis=1)
    spans = np.ptp(ranges, axis=1)
    for setlim, vals, span in zip((ax.set_xlim, ax.set_ylim, ax.set_zlim), ranges, spans):
        setlim(vals.min() - 0.06*span, vals.max() + 0.06*span)
    if radius is not None:
        ax.plot([0, radius], [0, 0], [0, 0], color="darkred", lw=2)
        ax.text(0.55, -0.14, 0.1, f"R = {radius}", color="darkred", fontsize=9)
        if height is not None:
            ax.set_yticks([0, radius/2, radius])
            ax.plot([-radius, -radius], [0, 0], [0, height], color="darkred", lw=2)
            ax.text(-1.1*radius, -0.12, height/2, f"H = {height}", ha="right", color="darkred")
            ax.text(0, 0, height/2, "y = 0", ha="center", color="black")
        else:
            ax.text(-0.45, -0.35, 0, "z = 0", ha="center", color="black")
    ax.set_box_aspect(spans)
    ax.set(xlabel=labels[0], ylabel=labels[1], zlabel=labels[2], title=title)
    ax.view_init(elev=25, azim=-55)
    fig.savefig(path, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def _d_rows(function, limits, exact, grids, rule):
    rows = []
    for n in grids:
        value = rule(function, limits, n)
        error = abs(value - exact)
        rows.append((n, value, error, error/abs(exact)))
    return rows


def _d_print(rows, exact, limits):
    print(f"Точное значение: {exact:.12g}")
    print("n | шаги сетки | численное значение | абсолютная ошибка | относительная ошибка")
    for n, value, error, relative in rows:
        steps = ", ".join(f"{(hi-lo)/n:.8g}" for lo, hi in limits)
        print(f"{n} | {steps} | {value:.12g} | {error:.8g} | {relative:.8g}")


def _d_run_2d(code, function, limits, exact):
    import solution

    series = {}
    for name, rule in (("Средние прямоугольники", solution.midpoint_rule),
                       ("Трапеции", solution.trapezoid_2d)):
        print(name)
        rows = _d_rows(function, limits, exact, _N2, rule)
        _d_print(rows, exact, limits)
        series[name] = rows
    prefix = f"figures/{code}"
    length = max(hi-lo for lo, hi in limits)
    _plot_d_error(prefix + "-error.pdf", series, length, exact)
    return series


def _d_run_3d(code, function, jacobian, limits, exact, exact_volume):
    import solution

    rows = _d_rows(function, limits, exact, _N3, solution.midpoint_rule)
    volumes = _d_rows(jacobian, limits, exact_volume, _N3, solution.midpoint_rule)
    print("Интеграл")
    _d_print(rows, exact, limits)
    print("Объём")
    _d_print(volumes, exact_volume, limits)
    _plot_d_error(f"figures/{code}-error.pdf", {"Средние прямоугольники": rows}, 1, exact)
    return rows, volumes


def task_1_1():
    """Двойной интеграл по прямоугольнику."""
    import solution

    a, b = _A, _B
    def f(x, y):
        return x*x + x*y + y*y

    _plot_d_rectangle_cells("figures/1-1", f, a, b, _N2[0])
    return _d_run_2d("1-1", f, ((0, a), (0, b)), solution.exact_integral_11(a, b))


def task_1_2():
    """Двойной интеграл по треугольнику после замены."""
    import solution

    a, b = _A, _B

    def g(xi, eta):
        x, y = a*xi, b*(1-xi)*eta
        return (x+y)*a*b*(1-xi)

    _region_d_2d("figures/1-2-region.pdf", [(0, 0), (a, 0), (0, b)], "Треугольник")
    return _d_run_2d("1-2", g, ((0, 1), (0, 1)), solution.exact_integral_12(a, b))


def task_2_1():
    """Тройной интеграл после поворота."""
    from itertools import product
    from math import cos, pi, sin
    import solution

    a, b, c = _A, _B, _C
    alpha = pi/3
    limits = ((0, a), (0, b), (0, c))
    rows = _d_run_3d("2-1", lambda u, v, w: u*u+v*v+w*w,
                     lambda u, v, w: 1, limits, solution.exact_integral_21(a, b, c), a*b*c)
    edges = [((a*u, b*v, c*w), (a*i, b*j, c*k))
             for u, v, w in product(range(2), repeat=3)
             for i, j, k in product(range(2), repeat=3)
             if (i-u)+(j-v)+(k-w) == 1 and abs(i-u)+abs(j-v)+abs(k-w) == 1]
    rotated = [[(u*cos(alpha)-v*sin(alpha), u*sin(alpha)+v*cos(alpha), w)
                for u, v, w in edge] for edge in edges]
    _region_d_3d("figures/2-1-region-old.pdf", "Исходная область", ("x", "y", "z"), lines=rotated)
    _region_d_3d("figures/2-1-region-new.pdf", "После поворота осей", ("u", "v", "w"), lines=edges)
    return rows


def task_2_2():
    """Тройной интеграл по половине цилиндра."""
    from math import pi
    import numpy as np
    import solution

    radius, height = _R, _H
    limits = ((0, radius), (0, pi), (0, height))
    rows = _d_run_3d("2-2", lambda r, theta, z: (1+r*r+z)*r,
                     lambda r, theta, z: r, limits,
                     solution.exact_integral_22(radius, height), pi*radius**2*height/2)
    theta, z = np.meshgrid(np.linspace(0, pi, 65), np.linspace(0, height, 12))
    r, t = np.meshgrid(np.linspace(0, radius, 16), np.linspace(0, pi, 65))
    xface, zface = np.meshgrid([-radius, radius], [0, height])
    surfaces = [(radius*np.cos(theta), radius*np.sin(theta), z),
                (r*np.cos(t), r*np.sin(t), np.zeros_like(r)),
                (r*np.cos(t), r*np.sin(t), np.full_like(r, height)),
                (xface, np.zeros_like(xface), zface)]
    _region_d_3d("figures/2-2-region.pdf", "Половина цилиндра: R = 1, H = 3",
                 ("x", "y", "z"), surfaces, radius=radius, height=height)
    return rows


def task_2_3():
    """Тройной интеграл по верхнему полушару."""
    from math import pi
    import numpy as np
    import solution

    radius = _R
    limits = ((0, radius), (0, 2*pi), (0, pi/2))
    rows = _d_run_3d("2-3", lambda r, theta, phi: r**4*np.cos(phi)**2*np.sin(phi),
                     lambda r, theta, phi: r*r*np.sin(phi), limits,
                     solution.exact_integral_23(radius), 2*pi*radius**3/3)
    theta, phi = np.meshgrid(np.linspace(0, 2*pi, 65), np.linspace(0, pi/2, 33))
    r, t = np.meshgrid(np.linspace(0, radius, 16), np.linspace(0, 2*pi, 65))
    surfaces = [(radius*np.sin(phi)*np.cos(theta), radius*np.sin(phi)*np.sin(theta),
                 radius*np.cos(phi)),
                (r*np.cos(t), r*np.sin(t), np.zeros_like(r))]
    _region_d_3d("figures/2-3-region.pdf", "Верхний полушар: R = 1",
                 ("x", "y", "z"), surfaces, radius=radius)
    return rows


def task_3_1():
    """3.1 Равновесие и чувствительность (A): значения q*, T, производных,
    эластичностей для таблиц сравнения; figures/3-1-levels.pdf."""
    import matplotlib.pyplot as plt
    import numpy as np
    import solution

    traffic, mu, resource = 600, 80, 8
    queue, current, spare, rho = solution.steady_state(traffic, mu, resource)
    print(f'rho={rho:.10g}, s={spare:g} запросов/с, q*={queue:.10g}, T={current:.10g} с')
    exact_partials = solution.delay_partials(traffic, mu, resource)
    for name, exact in zip(('T_lambda', 'T_c', 'T_mu'), exact_partials):
        print(f'{name}: аналитически {exact:.12g}')
    elastic = solution.elasticities(traffic, mu, resource)
    print(f'E_lambda={elastic[0]:.10g}, E_c={elastic[1]:.10g}')
    # независимая проверка производных: центральные разности по общей сетке
    # шагов с п. 3.5.1 и выбор шага с наименьшей ошибкой
    point = [traffic, resource, mu]
    for index, (name, exact) in enumerate(zip(('T_lambda', 'T_c', 'T_mu'), exact_partials)):
        steps, estimates, errors, best = _difference_scan(
            solution, solution.delay, point, index, exact)
        print(f'{name}: шаг {steps[best]:.6g}, численно {estimates[best]:.12g}, '
              f'абсолютная ошибка {errors[best]:.3g}, '
              f'относительная {errors[best] / abs(exact):.3g}')

    traffic_axis = np.linspace(400, 800, 601)
    resource_axis = np.linspace(4, 12, 601)
    grid_traffic, grid_resource = np.meshgrid(traffic_axis, resource_axis)
    grid_spare = mu * grid_resource - grid_traffic
    grid_delay = np.divide(1000, grid_spare, where=grid_spare > 0,
                           out=np.full(grid_spare.shape, np.nan))
    fig, axis = plt.subplots(figsize=(6.8, 4.4), layout='constrained')
    axis.fill_between(traffic_axis, resource_axis[0], traffic_axis / mu, color='0.85',
                      label='$s\\leq0$: равновесия нет')
    lines = axis.contour(grid_traffic, grid_resource, grid_delay,
                         levels=[5, 10, 25, 50, 100], colors='tab:blue')
    label_points = [(500, 8.75), (640, 9.25), (430, 5.875),
                    (540, 7.0), (490, 6.25)]
    axis.clabel(lines, fmt=lambda value: f'{value:g} мс',
                manual=label_points, fontsize=9)
    axis.annotate('', xy=(traffic + 2 * mu, resource + 2), xytext=(traffic, resource),
                  arrowprops={'arrowstyle': '->', 'color': 'tab:red'})
    axis.text(traffic + 2 * mu + 8, resource + 2 - 0.25,
              'направление $(\\mu,1)$:\n$T$ не меняется', color='tab:red', va='top')
    axis.plot(traffic, resource, 'o', color='tab:red',
              label='Рабочая точка $(600;\\,8)$: $T=25$ мс')
    axis.set(xlabel='Интенсивность трафика $\\lambda$, запросов/с',
             ylabel='Ресурс $c$, реплик', xlim=(400, 800), ylim=(4, 12))
    axis.grid(alpha=0.25)
    axis.legend(loc='upper left')
    fig.savefig('figures/3-1-levels.pdf', metadata={'CreationDate': None})
    plt.close(fig)


def task_3_2():
    """3.2 Пределы прогноза (B): прогнозы P1–P3 при h=s/2 и по двум
    переменным для таблиц сравнения."""
    import solution

    traffic, mu, resource = 600, 80, 8
    spare = mu * resource - traffic
    for h, dc, orders in [(spare / 2, 0, (1, 2, 3)), (20, 0.1, (2,))]:
        exact = 1 / (spare - h + mu * dc)
        print(f'h={h:g}, dc={dc:g}, T={exact:.12g} с')
        for n in orders:
            prediction = solution.delay_forecast(spare, h, n, mu=mu, resource_step=dc)
            error = abs(exact - prediction)
            print(f'P{n}={prediction:.12g} с, E={error:.12g} с, E/T={error/exact:.6%}')


def task_3_3():
    """3.3 Динамика регулятора (B): q*, c*, A, k* для u0=0.6/0.75/0.9."""
    import solution

    traffic, mu, gain = 600, 80, 10
    for target in (0.6, 0.75, 0.9):
        q, c = solution.regulator_equilibrium(traffic, mu, target)
        a = solution.regulator_a(traffic, target)
        matrix, roots, threshold = solution.regulator_linearization(traffic, mu, target, gain)
        print(f'u0={target}, q*={q:.10g}, c*={c:.10g}, A={a:.10g}, k*={threshold:.12g}')
        print(f'k={gain}, J={matrix}, nu={roots[0]:.8g}, {roots[1]:.8g}')


def task_3_4():
    """3.4 Оптимизация затрат (A): c_i*, Phi*, u0*, k*; распределение
    при ограничении c1+c2=N (численно)."""
    import solution

    traffic, mu, mu2, a, b, total, resource = 600, 80, 120, 1, 1, 16, 8
    capacities = (mu, mu2)
    c1_star, c2_star = (solution.optimal_resource(traffic, m, a, b) for m in capacities)
    phi_star = solution.two_stage_cost((c1_star, c2_star), traffic, capacities, a, b)
    u0_star = traffic / (mu * c1_star)
    big_a, k_star = solution.flapping_threshold(traffic, u0_star)
    print(f'c1*={c1_star:.12g}, c2*={c2_star:.12g}, сумма={c1_star + c2_star:.12g} (N={total})')
    gradient = solution.cost_partials((c1_star, c2_star), traffic, capacities, a, b)
    print(f'Phi*={phi_star:.12g}, grad Phi(c*)={gradient[0]:.3g}, {gradient[1]:.3g}')
    print(f'Phi1({resource})={solution.stage_cost(resource, traffic, mu, a, b):.12g}, '
          f'Phi1(c1*)={solution.stage_cost(c1_star, traffic, mu, a, b):.12g}')
    print(f'u0*={u0_star:.12g}, A={big_a:.12g}, k*={k_star:.12g}')
    numerical = solution.constrained_split_numeric(traffic, capacities, total, a, b)
    closed = solution.constrained_split_closed(traffic, capacities, total)
    print(f'при c1+c2=N: численно {numerical[0]:.12g}, {numerical[1]:.12g}; '
          f'формула {closed[0]:.12g}, {closed[1]:.12g}; '
          f'расхождение {abs(numerical[0] - closed[0]):.3g}')
    gradient = solution.cost_partials(numerical, traffic, capacities, a, b)
    print(f'сумма={sum(numerical):.12g}, запасы={mu * numerical[0] - traffic:.12g}, '
          f'{mu2 * numerical[1] - traffic:.12g}, '
          f'Phi={solution.two_stage_cost(numerical, traffic, capacities, a, b):.12g}, '
          f'grad Phi={gradient[0]:.12g}, {gradient[1]:.12g}')


def task_3_5_1():
    """3.5.1 Численные производные (A): ошибки разностей от шага, оптимальные
    шаги; figures/3-5-1-diff-error.pdf."""
    from math import sqrt
    import matplotlib.pyplot as plt
    import numpy as np
    import solution

    traffic, mu, resource = 600, 80, 8
    spare = mu * resource - traffic
    exact = solution.delay_partials(traffic, mu, resource)[0]
    machine_epsilon = np.finfo(float).eps
    point = [traffic, resource, mu]
    fig, axis = plt.subplots(figsize=(7, 4.2), layout='constrained')
    annotations = {
        False: ((0.48, 0.88), 'left'),
        True: ((0.72, 0.20), 'left'),
    }
    for (style, name, central) in (
        ('-', 'Односторонняя разность', False),
        ('--', 'Центральная разность', True),
    ):
        steps, values, errors, best = _difference_scan(
            solution, solution.delay, point, 0, exact, central=central)
        print(f'{name}: шаг {steps[best]:.6g}, оценка {values[best]:.12g}, '
              f'минимальная ошибка {errors[best]:.6g}, '
              f'относительная {errors[best] / exact:.3g}')
        axis.loglog(steps, errors, style, linewidth=1.8, label=name)
        axis.plot(steps[best], errors[best], 'o', color='tab:red')
        text_position, alignment = annotations[central]
        axis.annotate(_sci_label(steps[best]), xy=(steps[best], errors[best]),
                      xytext=text_position, textcoords='axes fraction',
                      ha=alignment, va='center', color='tab:red',
                      arrowprops={'arrowstyle': '->', 'color': 'tab:red',
                                  'linewidth': 0.8})
    print(f'точное T_lambda={exact:.12g}; оценки масштаба оптимального шага: '
          f's*sqrt(eps)={spare * sqrt(machine_epsilon):.3g}, '
          f's*eps^(1/3)={spare * machine_epsilon ** (1 / 3):.3g}')
    axis.set(xlabel='Шаг $h$, запросов/с',
             ylabel='Абсолютная ошибка $\\partial T/\\partial\\lambda$, с')
    axis.grid(True, which='both', alpha=0.25)
    axis.legend(loc='upper left')
    fig.savefig('figures/3-5-1-diff-error.pdf', metadata={'CreationDate': None})
    plt.close(fig)


def task_3_5_2():
    """3.5.2 Ошибки прогнозов Тейлора (B): от h вплоть до s;
    figures/3-5-2-taylor-error.pdf."""
    import matplotlib.pyplot as plt
    import numpy as np
    import solution

    spare = 80 * 8 - 600
    h = np.arange(1, 400) / 10
    exact = 1 / (spare - h)
    fig, axis = plt.subplots(figsize=(7, 3.8), layout='constrained')
    for n, style in enumerate(('-', '--', '-.'), 1):
        error = np.abs(exact - solution.delay_forecast(spare, h, n))
        expected = exact * (h / spare) ** (n + 1)
        np.testing.assert_allclose(error, expected, rtol=1e-12, atol=1e-14)
        print(f'P{n}: E(20)={error[199]:.9g}, E(39.9)={error[-1]:.9g} с, '
              f'max |E - E_теор|={np.max(np.abs(error - expected)):.3g} с')
        axis.semilogy(h, error, style, linewidth=1.8, label=f'$P_{n}$')
    axis.axvline(spare, color='0.4', linestyle=':', label='$s=40$')
    axis.set(xlabel='Приращение трафика h, запросов/с',
             ylabel='Абсолютная ошибка, с', xlim=(0, 41))
    axis.grid(alpha=0.25)
    axis.legend(loc='lower right', ncol=2)
    fig.savefig('figures/3-5-2-taylor-error.pdf', metadata={'CreationDate': None})
    plt.close(fig)


def task_3_5_3():
    """3.5.3. Граница устойчивости явного Эйлера для быстрой моды."""
    from math import hypot, sqrt

    import matplotlib.pyplot as plt
    import solution

    traffic, mu, target, gain = 600.0, 80.0, 0.75, 10.0
    q_star, c_star = solution.regulator_equilibrium(traffic, mu, target)
    a = solution.regulator_a(traffic, target)
    root = sqrt(a*a - 4*gain*a)
    slow, fast = (-a + root) / 2, (-a - root) / 2
    dt_critical = min(2 / abs(slow), 2 / abs(fast))
    dq = 0.001
    initial = q_star + dq, c_star - dq * (a + fast) / (mu * target)

    def trajectory(dt, steps):
        return solution.simulate_euler(traffic, mu, target, gain, dt, steps, initial)[:3]

    def grows(dt):
        _, qs, cs = trajectory(dt, 40)

        def distance(n):
            return hypot(qs[n] - q_star, cs[n] - c_star)

        return max(distance(39), distance(40)) > max(distance(19), distance(20))

    lower, upper = solution.bisect_threshold(grows, 0.045, 0.063, 1e-7)
    threshold = (lower + upper) / 2
    print(f'A={a:g}, nu=({slow:.9f}, {fast:.9f}), начальная точка={initial}')
    print(f'Порог: [{lower:.9f}, {upper:.9f}] с; аналитика {dt_critical:.9f} с; '
          f'|разность|={abs(threshold - dt_critical):.3g} с')

    fig, axes = plt.subplots(2, 1, figsize=(7.1, 4.1), sharex=True, layout='constrained')
    for dt in (0.048, 0.060):
        times, qs, cs = trajectory(dt, int(1.0 / dt))
        label = f'Δt = {dt:.3f} с, |1 + Δtν| = {abs(1 + dt*fast):.3f}'
        axes[0].plot(times, qs, '.-', label=label)
        axes[1].plot(times, cs, '.-')
    for axis, equilibrium, label in zip(axes, (q_star, c_star), ('$q(t)$', '$c(t)$')):
        axis.axhline(equilibrium, color='0.45', linewidth=0.8, linestyle=':')
        axis.set_ylabel(label)
        axis.grid(alpha=0.2)
    axes[0].legend(loc='upper left', fontsize=8)
    axes[1].set_xlabel('$t$, с')
    fig.savefig('figures/3-5-3-trajectories.pdf')
    plt.close(fig)


def task_3_5_4():
    """3.5.4. Порог наблюдаемых затухающих колебаний на двух сетках."""
    import solution

    traffic, mu = 600.0, 80.0
    for target in (0.6, 0.75, 0.9):
        q_star, c_star = solution.regulator_equilibrium(traffic, mu, target)
        initial = q_star + 0.001, c_star
        a = solution.regulator_a(traffic, target)
        threshold = a / 4
        print(f'u0={target:.2f}: A={a:.9f}, k*={threshold:.9f}, T={80/a:.9f} с')
        for scaled_dt in (0.02, 0.01):
            dt = scaled_dt / a
            steps = round(80 / scaled_dt)

            def oscillates(gain):
                _, _, resource, _, _ = solution.simulate_euler(
                    traffic, mu, target, gain, dt, steps, initial)
                return solution.alternating_extrema(resource, c_star, 1e-9)

            lower, upper = solution.bisect_threshold(
                oscillates, 0.8 * threshold, 1.8 * threshold, 1e-4 * threshold)
            print(f'  Δt={dt:.9g} с, k ∈ [{lower:.8f}, {upper:.8f}], '
                  f'наблюд. {upper:.6f}, разность {upper - threshold:.6f}')


def task_3_5_5():
    """3.5.5. Два правила шага для оптимизации ресурса двух звеньев."""
    import matplotlib.pyplot as plt
    import numpy as np
    import solution

    traffic, capacities, a, b = 600.0, (80.0, 120.0), 1.0, 1.0
    limits = tuple(traffic / mu for mu in capacities)
    initial = (10.0, 10.0)
    if any(x <= bound for x, bound in zip(initial, limits)):
        initial = tuple(bound + 1 for bound in limits)
    exact = tuple(solution.optimal_resource(traffic, mu, a, b) for mu in capacities)

    def cost(point):
        return solution.two_stage_cost(point, traffic, capacities, a, b)

    print(f'Старт: {initial}, Φ={cost(initial):.12f}; минимум {exact}, Φ*={cost(exact):.12f}')
    print(f'Аналитические ограничения по ресурсу: {limits}')
    first, second = np.meshgrid(np.linspace(8.7, 11.6, 150), np.linspace(6.0, 10.6, 150))
    costs = (a * (first + second) + b * traffic * (
        1 / (capacities[0] * first - traffic) + 1 / (capacities[1] * second - traffic)))
    fig, axis = plt.subplots(figsize=(6.3, 4.55), layout='constrained')
    levels = cost(exact) + np.array([0.03, 0.12, 0.30, 0.65, 1.1, 1.55, 2.2, 3.0])
    contours = axis.contour(first, second, costs, levels=levels, colors='0.55', linewidths=0.8)
    axis.clabel(contours, fontsize=8, fmt='%.2f')
    schedules = (('Постоянный', lambda _: 0.2, 'o'),
                 ('Убывающий', lambda j: 0.4 / (1 + 0.01*j), 's'))
    for name, schedule, marker in schedules:
        path, values, gradient = solution.descend(cost, initial, (1e-5, 1e-5),
                                                   schedule, 1e-7, 10000)
        point = path[-1]
        error = max(abs(x - y) for x, y in zip(point, exact))
        cost_error = abs(values[-1] - cost(exact))
        min_margin = min(mu*x - traffic for p in path for mu, x in zip(capacities, p))
        max_increase = max(0, max(y - x for x, y in zip(values, values[1:])))
        print(f'{name}: n={len(path) - 1}, c1={point[0]:.10f}, c2={point[1]:.10f}, '
              f'Φ={values[-1]:.12f}, Δc={error:.4g}, δc={error/max(exact):.4g}, '
              f'ΔΦ={cost_error:.4g}, δΦ={cost_error/cost(exact):.4g}, '
              f'|grad|∞={max(map(abs, gradient)):.4g}, min(s)={min_margin:.6f}, '
              f'рост Φ ≤ {max_increase:.3g}')
        # Отметки первых итераций показывают различие шагов, линии содержат весь путь.
        axis.plot(*zip(*path), '-', marker=marker, markevery=[1, 2, 4, 8, 15, 25],
                  markersize=3.5, label=name)
    axis.scatter(*initial, color='black', s=22, zorder=5, label='Старт')
    axis.scatter(*exact, color='black', s=80, marker='*', zorder=5, label='Аналитический минимум')
    axis.set(xlabel='$c_1$', ylabel='$c_2$', xlim=(8.7, 11.6), ylim=(6, 10.6))
    axis.legend(loc='upper right', fontsize=8)
    fig.savefig('figures/3-5-5-paths.pdf')
    plt.close(fig)


def task_3_6():
    """3.6. Суточная симуляция, спуск по настройкам и проверка сгущением сетки."""
    from functools import lru_cache

    import matplotlib.pyplot as plt
    import numpy as np
    import solution

    traffic, mu, a, b = 600.0, 80.0, 1.0, 1.0
    day, delay, dt = 86400, 0.06, 0.01
    baseline_target = traffic / (mu * solution.optimal_resource(traffic, mu, a, b))
    baseline_gain = solution.regulator_a(traffic, baseline_target) / 4
    initial = solution.regulator_equilibrium(traffic, mu, baseline_target)
    gain_scale = 100000.0

    def traffic_at(times):
        return traffic * (1 + 0.2 * np.sin(2*np.pi*times/day)
                          + 0.2 * ((43200 <= times) & (times < 43800)))

    def daily_inputs(grid_step):
        steps = round(day / grid_step)
        times = np.arange(steps, dtype=float) * grid_step
        return steps, memoryview(traffic_at(times))

    def peak_radius(target, gain, grid_step, delay_steps):
        # Замораживаем трафик в девяти точках диапазона. Многочлен множителей Эйлера
        # для задержанной линеаризации: z^m(z-1)(z-1+hA)+h^2 k A.
        radii = []
        for flow in np.linspace(480, 720, 9):
            h_a = grid_step * solution.regulator_a(flow, target)
            polynomial = [1, h_a - 2, 1 - h_a] + [0] * (delay_steps - 1) + [grid_step*gain*h_a]
            radii.append(max(abs(np.roots(polynomial))))
        return max(radii)

    def evaluator(grid_step, steps, arrivals):
        delay_steps = round(delay / grid_step)

        def run(target, gain, record_every=0):
            if not (0 < target < 1 and gain > 0):
                raise ValueError('Недопустимые настройки регулятора')
            radius = peak_radius(target, gain, grid_step, delay_steps)
            if radius >= 1:
                raise ValueError('Численная линеаризация при фиксированном трафике неустойчива')
            result = solution.simulate_euler(arrivals, mu, target, gain, grid_step,
                                              steps, initial, delay_steps=delay_steps,
                                              weights=(a, b), record_every=record_every)
            return result, radius

        return run

    steps, arrivals = daily_inputs(dt)
    run = evaluator(dt, steps, arrivals)

    @lru_cache(maxsize=None)
    def cost(target, gain):
        try:
            return run(target, gain)[0][3]
        except ValueError:
            return float('inf')

    def settings(point):
        return baseline_target + point[0], baseline_gain + gain_scale * point[1]

    def scaled_cost(point):
        return cost(*settings(point))

    print('Суточная симуляция и градиентный спуск...', flush=True)
    path, values, gradient = solution.descend(scaled_cost, (0.0, 0.0),
                                              (1e-5, 0.10/gain_scale), lambda _: 0.005,
                                              7e-5, 25, backtrack=True)
    before, after = settings(path[0]), settings(path[-1])
    print(f'Старт: u0={before[0]:.10f}, k={before[1]:.8f}, Φ̄={values[0]:.12f}')
    print(f'Итог: u0={after[0]:.10f}, k={after[1]:.8f}, Φ̄={values[-1]:.12f}; '
          f'итераций {len(path) - 1}, градиент в масштабированных координатах {gradient}')
    print(f'Снижение Φ̄={values[0] - values[-1]:.10g}, '
          f'{100*(values[0] - values[-1])/values[0]:.8g} %', flush=True)
    deltas = []
    finest = None
    for grid_step in (dt, dt/2, dt/4):
        if grid_step == dt:
            evaluate = run
        else:
            evaluate = evaluator(grid_step, *daily_inputs(grid_step))
        current = []
        for name, point in (('старт', before), ('итог', after)):
            result, radius = evaluate(*point, record_every=round(1/grid_step))
            _, _, _, mean, bounds = result
            current.append(mean)
            print(f'Δt={grid_step:g}, {name}: Φ̄={mean:.12f}, '
                  f'ρmax={radius:.6f}, (q_min, q_max, c_min)={bounds}', flush=True)
        if deltas:
            print(f'  изменение Φ̄: {max(abs(x - y) for x, y in zip(current, deltas)):.10g}')
        deltas = current
        finest = result

    print('Построение линий уровня...', flush=True)
    targets = np.linspace(baseline_target - 0.0005, baseline_target + 0.0007, 9)
    gains = np.linspace(5, 17, 11)
    surface = np.array([[cost(float(u), float(k)) for u in targets] for k in gains])
    excess = 1e6 * (surface - values[-1])
    fig, axis = plt.subplots(figsize=(6.5, 4.35), layout='constrained')
    contours = axis.contour(targets, gains, np.ma.masked_invalid(excess),
                            levels=[0.35, 0.7, 1.2, 2, 4, 8, 16, 25], cmap='viridis')
    axis.clabel(contours, fontsize=8, fmt='%g')
    axis.plot(*zip(*(settings(point) for point in path)), 'o-', color='tab:red',
              markersize=3, label='Градиентный спуск')
    axis.scatter(*before, marker='s', label='Исходные', zorder=4)
    axis.scatter(*after, marker='*', s=65, label='Найденные', zorder=4)
    axis.ticklabel_format(useOffset=False, axis='x')
    axis.set(xlabel='$u_0$', ylabel='$k$, 1/с',
             title=r'Уровни $10^6(\overline{\Phi}-\overline{\Phi}_{\mathrm{итог}})$')
    axis.legend(loc='upper left', fontsize=8)
    fig.savefig('figures/3-6-levels.pdf')
    plt.close(fig)

    times, queues, resources = map(np.asarray, finest[:3])
    fig, axes = plt.subplots(3, 1, figsize=(7.1, 4.7), sharex=True, layout='constrained')
    for axis, data, label in zip(axes, (traffic_at(times), queues, resources),
                                 ('$\\lambda(t)$, 1/с', '$q(t)$', '$c(t)$')):
        axis.plot(times / 3600, data, linewidth=1)
        axis.axvspan(12, 43800/3600, color='tab:orange', alpha=0.22)
        axis.set_ylabel(label)
        axis.grid(alpha=0.2)
    axes[-1].set(xlabel='$t$, ч', xlim=(0, 24), xticks=range(0, 25, 4))
    fig.savefig('figures/3-6-dynamics.pdf')
    plt.close(fig)


def _tasks():
    """Реестр частей: имя task_2_2 -> номер '2.2'. Новые функции подхватываются сами."""
    return {
        name[len("task_"):].replace("_", "."): fn
        for name, fn in sorted(globals().items())
        if name.startswith("task_") and callable(fn)
    }


def main(argv):
    os.makedirs("figures", exist_ok=True)
    tasks = _tasks()
    codes = argv[1:]
    unknown = [c for c in codes if c not in tasks]
    if unknown:
        print("Неизвестные номера: " + ", ".join(unknown))
        print("Доступные: " + ", ".join(tasks))
        return 1
    for code in codes or list(tasks):
        print(f"=== {code} ===")
        try:
            tasks[code]()
        except NotImplementedError:
            print(f"[{code}] ещё не реализовано")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
