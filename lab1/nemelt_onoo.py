class Stack:
    def __init__(self):
        self._list = []

    def push(self, element):
        self._list.append(element)

    def pop(self):
        if self.is_empty():
            return None
        return self._list.pop()

    def top(self):
        if self.is_empty():
            return None
        return self._list[-1]

    def __len__(self):
        return len(self._list)

    def is_empty(self):
        return len(self._list) == 0

    def __str__(self):
        return 'Stack: ' + str(self._list)

# Туршилт
stack = Stack()
stack.push('T1')
stack.push('T2')
stack.push('T3')

print('stack:', stack)
print('stack.is_empty():', stack.is_empty())
print('stack.length():', len(stack))
print('stack.top():', stack.top())
print('stack.pop():', stack.pop())
print('stack:', stack)
