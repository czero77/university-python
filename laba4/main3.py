import random
import logging

N = 10
MIN_NUMBER = -100
MAX_NUMBER = 100

logging.basicConfig(level=logging.INFO, format="%(name)s: %(asctime)s %(levelname)s: %(message)s", datefmt="%H:%M:%S")


def generate_random_numbers(n, lower_bound, upper_bound):
    if n <= 0 or lower_bound > upper_bound:
        return []
    return [random.randint(lower_bound, upper_bound) for _ in range(n)]


def check_integer_divisibility(divisors):
    dividend = 42
    log = logging.getLogger("check_number_divisibility")
    for x in divisors:
        try:
            if dividend % x == 0:
                log.info(
                    f"42 делится на {x} без остатка с результатом: {dividend // x}."
                )
            else:
                log.warning(
                    f"42 делится на {x} с остатком с результатом: {dividend // x}."
                )
        except ZeroDivisionError:
            log.error(
                "Среди делителей встретился ноль."
            )


generated_numbers = generate_random_numbers(N, MIN_NUMBER, MAX_NUMBER)
check_integer_divisibility(generated_numbers)


check_integer_divisibility([0])  # Проверка деления на ноль
