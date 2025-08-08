# scheduler.py
import heapq

class TaskScheduler:
    def __init__(self):
        self.queue = []

    def add_task(self, task):
        heapq.heappush(self.queue, (task['priority'], task))

    def get_next_task(self):
        if self.queue:
            return heapq.heappop(self.queue)[1]
        return None
