import threading, time

class EventDispatcher:
    def __init__(self):
        self.events = {}
        self.oneshot_events = {}

    def dispatch(self, type: str, *args, **kwargs):
        if type not in self.events and type not in self.oneshot_events:
            return "NONE_DISPATCHED"
        if type in self.events:
            for listener in self.events[type]:
                listener(*args, **kwargs)
        if type in self.oneshot_events:
            for listener in self.oneshot_events[type].copy():
                listener(*args, **kwargs)
                self.oneshot_events[type].pop(0)

    def wait_for(self, type: str, stop_on: threading.Event | None = None):
        m = threading.Event()
        aargs = []
        akwargs = {}
        @self.on_oneshot(type)
        def key_press_listener(*args, **kwargs):
            nonlocal aargs, akwargs
            m.set()
            aargs, akwargs = args, kwargs
        if stop_on:
            while not m.is_set() and not stop_on.is_set():
                pass
        else:
            m.wait()
        return aargs, akwargs

    def on_oneshot(self, type: str):
        def wrap(func):
            if type not in self.oneshot_events:
                self.oneshot_events[type] = []
            self.oneshot_events[type].append(func)

        return wrap

    def on(self, type: str):
        def wrap(func):
            if type not in self.events:
                self.events[type] = []
            self.events[type].append(func)

        return wrap