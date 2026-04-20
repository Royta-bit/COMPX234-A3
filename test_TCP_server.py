import socket
import time
import threading
from datetime import time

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