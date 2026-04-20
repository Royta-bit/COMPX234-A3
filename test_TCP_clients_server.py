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
