# Задание 1


def move_zeros(numbers):
    result = []
    zeros = []

    for number in numbers:
        if number != 0:
            result.append(number)
        else:
            zeros.append(number)

    return result + zeros


# Задание 2


 def longest_increasing_run(numbers):
    best = 0
    current = 0

    for i in range(len(numbers)):
        if i == 0 or numbers[i] <= numbers[i-1]:
            current = 1
        else:
            current += 1

        best = max(best, current)

    return best


# Задание 5


class Stack:
    def init(self, iterable=()):
        self.items = list(iterable)

    def push(self, value):
        self.items.append(value)

    def pop(self):
        return self.items.pop()

    def peek(self):
        return self.items[-1]

    def len(self):
        return len(self.items)

    def bool(self):
        return bool(self.items)

    def contains(self, value):
        return value in self.items

    def repr(self):
        return f"Stack({self.items!r})"

    def iter(self):
        return StackIterator(self)


class StackIterator:
    def init(self, stack):
        self.stack = stack
        self.index = len(stack) - 1

    def iter(self):
        return self

    def next(self):
        if self.index < 0:
            raise StopIteration

        value = self.stack.items[self.index]
        self.index -= 1
        return value