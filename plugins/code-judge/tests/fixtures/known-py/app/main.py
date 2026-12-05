def seven(x, y):
    if x > 0:
        for i in range(y):
            if i % 2 == 0 and x > 3:
                return i
            elif i > 10 or y < 0:
                return -1
    return x


def total(items):
    result = 0
    for item in items:
        if item["count"] > 0:
            result += item["price"] * item["count"]
    tax = result * 0.21
    shipping = 0 if result > 1000 else 99
    rounded = round((result + tax + shipping) * 100) / 100
    extra = rounded + 1
    again = extra - 1
    final = again
    return final
