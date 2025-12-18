from collections import deque

# Жишээ: утгуудыг дараалал болгон оруулах
values = [10, 20, 30, 40, 50]
queue = deque(values)  # deque-д оруулж дараалал үүсгэнэ

print("Original queue:", queue)

# Элемент нэмэх
queue.append(60)  # эцэст нь нэмнэ
queue.appendleft(5)  # эхэнд нь нэмнэ

# Элемент гаргах
last = queue.pop()  # эцсээс
first = queue.popleft()  # эхнээс

print("Queue after operations:", queue)
print("Popped last:", last)
print("Popped first:", first)
