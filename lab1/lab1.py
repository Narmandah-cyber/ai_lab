import random

# Өрөөний онцлогуудын жагсаалт
features = ['food', 'bed', 'toy', 'empty']


# Өрөө үүсгэх функц
def generate_rooms(n):
    return [random.choice(features) for _ in range(n)]


# Нохой агент
class Dog:
    def __init__(self, lives):
        self.lives = lives
        self.has_eaten = False
        self.has_played = False

    def enter_room(self, room):
        # Хоосон өрөө дараалж орох бол үхнэ
        if room == 'empty' and not (self.has_eaten or self.has_played):
            print("Dog entered empty room without prior activity. Dog dies.")
            self.lives -= 1
            return False

        # Өрөөний онцлогуудыг шалгах
        if room == 'food':
            self.has_eaten = True
            self.has_played = False
        elif room == 'toy':
            if not self.has_eaten:
                print("Dog tried to play without eating. Dog dies.")
                self.lives -= 1
                return False
            self.has_played = True
        elif room == 'bed':
            if not self.has_eaten:
                print("Dog tried to sleep without eating. Dog dies.")
                self.lives -= 1
                return False
            self.has_played = False
            self.has_eaten = False
        else:  # empty
            self.has_played = False
            self.has_eaten = False

        return True


# Симуляц хийх функц
def simulate_dog(n_rooms, dog_lives):
    dog = Dog(dog_lives)
    rooms = generate_rooms(n_rooms)
    print("Initial rooms:", rooms)

    while dog.lives > 0:
        for i, room in enumerate(rooms):
            print(f"Dog enters room {i + 1} ({room})")
            alive = dog.enter_room(room)
            if not alive:
                print(f"Dog has {dog.lives} lives left.")
                break

        if dog.lives <= 0:
            print("Dog died. Restarting simulation...")
            dog = Dog(dog_lives)

        # Өрөөнүүдийн онцлог санамсаргүй өөрчлөгдөж байна
        rooms = generate_rooms(n_rooms)
        print("Rooms reshuffled:", rooms)


# Жишээ ажиллуулалт
simulate_dog(n_rooms=5, dog_lives=1)
