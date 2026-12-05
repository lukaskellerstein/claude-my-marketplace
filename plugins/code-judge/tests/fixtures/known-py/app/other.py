def total_again(items):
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
