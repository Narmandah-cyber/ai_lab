import random


# 1. Үндсэн объект болон Агентын ангиуд (Заавар дээрх суурь)
class Object:
    def __repr__(self):
        return '<%s>' % getattr(self, '__name__', self.__class__.__name__)

    def is_alive(self):
        return hasattr(self, 'alive') and self.alive


class Agent(Object):
    def __init__(self, program=None):
        self.alive = True
        self.performance = 0
        if program:
            self.program = program


# 2. Энгийн рефлекс агент (Simple Reflex Agent)
def SimpleReflexVacuumAgent():
    """Одоогийн төлөв байдалд үндэслэн үйлдэл хийдэг агент"""

    def program(percept):
        location, status = percept
        if status == 'Dirty':
            return 'Suck'
        elif location == (0, 0):
            return 'Right'
        elif location == (1, 0):
            return 'Left'

    return Agent(program)


# 3. Орчны анги (Vacuum Environment)
class VacuumEnvironment:
    def __init__(self):
        self.objects = []
        self.agents = []
        # Хоёр байршил дахь төлөв: Clean эсвэл Dirty
        self.status = {
            (0, 0): random.choice(['Clean', 'Dirty']),
            (1, 0): random.choice(['Clean', 'Dirty'])
        }

    def percept(self, agent):
        """Агент өөрийн байршил болон тэр хэсгийн төлөвийг мэдэрнэ"""
        return (agent.location, self.status[agent.location])

    def execute_action(self, agent, action):
        """Агентын үйлдлээс хамаарч орчинд гарах өөрчлөлт"""
        if action == 'Right':
            agent.location = (1, 0)
            agent.performance -= 1  # Хөдөлгөөн бүрт оноо хасагдана
        elif action == 'Left':
            agent.location = (0, 0)
            agent.performance -= 1
        elif action == 'Suck':
            if self.status[agent.location] == 'Dirty':
                self.status[agent.location] = 'Clean'
                agent.performance += 10  # Цэвэрлэвэл оноо нэмэгдэнэ

    def add_object(self, object, location=None):
        object.location = location or (0, 0)
        self.objects.append(object)
        if isinstance(object, Agent):
            self.agents.append(object)

    def step(self):
        """Нэг алхам ажиллуулах"""
        for agent in self.agents:
            if agent.is_alive():
                percept = self.percept(agent)
                action = agent.program(percept)
                print(f"Агент {agent.location} байршилд {percept[1]} төлөвийг мэдэрч, {action} үйлдэл хийлээ.")
                self.execute_action(agent, action)

    def run(self, steps=5):
        """Өгөгдсөн алхамаар ажиллуулах"""
        for i in range(steps):
            print(f"--- Алхам {i + 1} ---")
            self.step()
            print(f"Одоогийн орчны төлөв: {self.status}")


if __name__ == "__main__":
    env = VacuumEnvironment()

    agent = SimpleReflexVacuumAgent()

    env.add_object(agent, location=(0, 0))

    print(f"Эхлэх үеийн орчны төлөв: {env.status}")

    env.run(5)

    print(f"\nАгентын эцсийн гүйцэтгэлийн оноо: {agent.performance}")