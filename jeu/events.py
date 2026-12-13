from collections import defaultdict

class EventBus:
    def __init__(self):
        self._subscribers = defaultdict(list)

    def subscribe(self, event_type, callback):
        self._subscribers[event_type].append(callback)

    def unsubscribe(self, event_type, callback):
        if callback in self._subscribers[event_type]:
            self._subscribers[event_type].remove(callback)

    def publish(self, event_type, **data):
        for callback in list(self._subscribers[event_type]):
            callback(**data)

class Journal:

    def __init__(self, bus):
        self.lines = []
        self._read = 0
        bus.subscribe("message", self.on_message)

    def on_message(self, text):
        self.lines.append(text)

    def unread(self):
        new = self.lines[self._read:]
        self._read = len(self.lines)
        return new

class Purse:

    def __init__(self, bus, hero):
        self.hero = hero
        self.bus = bus
        bus.subscribe("death", self.on_death)

    def on_death(self, character):
        if not character.is_hero and character.gold:
            self.hero.gold += character.gold
            self.bus.publish("message", text=f"  +{character.gold} or")

class ScoreTracker:

    def __init__(self, bus):
        self.score = 0
        self.kills = 0
        bus.subscribe("death", self.on_death)
        bus.subscribe("wave_cleared", self.on_wave_cleared)

    def on_death(self, character):
        if not character.is_hero:
            self.score += character.xp
            self.kills += 1

    def on_wave_cleared(self, number):
        self.score += 10 * number