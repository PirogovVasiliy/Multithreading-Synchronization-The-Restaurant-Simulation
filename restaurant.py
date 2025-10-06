import threading
import queue
import time
import random

CREATE_DELAY = 0.2
PROCESS_DELAY = 1.0
MIN_CLIENTS, MAX_CLIENTS = 5, 15
MIN_WAITERS, MAX_WAITERS = 2, 4

orders = queue.Queue()
restaurant_open = True
restaurant_lock = threading.Lock()

def prepare(min_clients, max_clients, min_waiters, max_waiters):
    
    num_clients = random.randint(min_clients, max_clients)
    clients = [f"Client_{i+1}" for i in range(num_clients)]

    num_waiters = random.randint(min_waiters, max_waiters)
    waiters = [f"Waiter_{i+1}" for i in range(num_waiters)]

    return clients, waiters

def client(name):
    global restaurant_open
    with restaurant_lock:
        if not restaurant_open:
            print(f"[CLIENT] {name} skipped: restaurant closed")
            return
        
    order = f"{name}-order"
    orders.put(order) 
    print(f"[CLIENT] {name} placed: {order}")

def waiter(name):
    global restaurant_open

    while True:
        try:
            order = orders.get(timeout=0.3)
        except queue.Empty:
            with restaurant_lock:
                open_now = restaurant_open
            if not open_now and orders.empty():
                break
            else:
                continue

        print(f"    [WAITER] {name} serving: {order}")
        time.sleep(PROCESS_DELAY)
        print(f"    [WAITER] {name} done:    {order}")

        orders.task_done()

if __name__ == "__main__":
    random.seed(time.time())

    clients, waiters = prepare(MIN_CLIENTS, MAX_CLIENTS, MIN_WAITERS, MAX_WAITERS)
    print(f"[MAIN] Clients: {clients}")
    print(f"[MAIN] Waiters: {waiters}")

    waiter_threads = []
    for w in waiters:
        t = threading.Thread(target=waiter, args=(w,))
        t.start()
        waiter_threads.append(t)

    print("--- Restaurant Open ---")

    client_threads = []
    for c in clients:
        t = threading.Thread(target=client, args=(c,))
        t.start()
        client_threads.append(t)
        time.sleep(CREATE_DELAY)

    for t in client_threads:
        t.join()

    with restaurant_lock:
        restaurant_open = False
    print("--- Restaurant Closed ---")

    orders.join()
    print("--- All placed orders served ---")

    for t in waiter_threads:
        t.join()

    print("--- Simulation finished ---")
