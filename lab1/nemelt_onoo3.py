listOne = [3, 6, 9, 12, 15, 18, 21]
listTwo = [4, 8, 12, 16, 20, 24, 28]

# listOne-ийн сондгой индекс элементийг сонгох
odd_index_elements = listOne[1::2]  # 1, 3, 5 ... индексүүд

# listTwo-ийн тэг элементийг сонгох
even_elements_listTwo = [x for x in listTwo if x % 2 == 0]

# Гуравдахь жагсаалт
third_list = odd_index_elements + even_elements_listTwo
print("Third list:", third_list)
