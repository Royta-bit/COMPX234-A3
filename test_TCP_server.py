import socket
import time
import threading
from datetime import datetime

tuple_space={}
tuple_space_lock=threading.Lock()

stats={
    "total_clients":0,
    "total_operations":0,
    "total_puts":0,
    "total_reads":0,
    "total_gets":0,
    "total_errors":0
}
stats_lock=threading.Lock()

#calculate the average sizes of the tuple key value
def cal_size():
    with tuple_space_lock:
        if len(tuple_space)==0:
            return 0,0,0
    
    total_tuple_size=0
    total_key_size=0
    total_value_size=0

    for key,value in tuple_space.items():
        total_key_size += len(key)
        total_value_size += len(value)
        total_tuple_size += len(key) + len(value)

    num_tuples = len(tuple_space)

    return (total_tuple_size / num_tuples, 
        total_key_size / num_tuples, 
        total_value_size / num_tuples)

def server_summary():
    while True:
        time.sleep(10)
        with tuple_space_lock:
            num_tuples = len(tuple_space)
            avg_tuple, avg_key, avg_value = cal_size()
        
        with stats_lock:
            print(f"\n{'-'*30}")
            print(f"[{datetime.now().strftime('%H:%M:%S')}] SERVER SUMMARY")
            print(f"  Tuples in space: {num_tuples}")
            print(f"  Avg tuple size: {avg_tuple:.2f} chars")
            print(f"  Avg key size: {avg_key:.2f} chars")
            print(f"  Avg value size: {avg_value:.2f} chars")
            print(f"  Total clients connected: {stats['total_clients']}")
            print(f"  Total operations: {stats['total_operations']}")
            print(f"    - READs: {stats['total_reads']}")
            print(f"    - GETs: {stats['total_gets']}")
            print(f"    - PUTs: {stats['total_puts']}")
            print(f"  Total errors: {stats['total_errors']}")
            print(f"{'-'*30}\n")

def handle_client():
