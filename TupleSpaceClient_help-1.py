import socket
import sys
import os

def main():
    if len(sys.argv) != 4:
        print("Usage: python tuple_space_client.py <server-hostname> <server-port> <input-file>")
        sys.exit(1)

    hostname = sys.argv[1]
    port = int(sys.argv[2])
    input_file_path = sys.argv[3]

    if not os.path.exists(input_file_path):
        print(f"Error: Input file '{input_file_path}' does not exist.")
        sys.exit(1)

    with open(input_file_path, 'r') as file:
        lines = file.readlines()

    # TASK 1: Create a TCP/IP socket and connect it to the server.
    # Hint: socket.socket(socket.AF_INET, socket.SOCK_STREAM) creates the socket.
    # Then call sock.connect((hostname, port)) to connect.
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((hostname, port))

    try:
        for line in lines:
            line = line.strip()
            if not line:
                continue

            parts = line.split(" ", 2)
            cmd = parts[0]
            message = ""

            # TASK 2: Build the protocol message string to send to the server.
            # Format:  "NNN X key"        for READ / GET
            #          "NNN P key value"   for PUT
            # where NNN is the total message length as a zero-padded 3-digit number,
            # X is "R" for READ and "G" for GET.
            # Hint: for READ/GET, size = 6 + len(key). For PUT, size = 7 + len(key) + len(value).
            # Reject lines with invalid format or key+" "+value > 970 chars.
            if cmd not in ("READ", "GET", "PUT"):
                print(f"{line}: ERR invalid command")
                continue

            if cmd in ("READ", "GET"):
                if len(parts) != 2:
                    print(f"{line}: ERR missing key")
                    continue
                key = parts[1]
                if not key or len(key) > 999:
                    print(f"{line}: ERR invalid key")
                    continue
                msg_body = f"R {key}" if cmd == "READ" else f"G {key}"
                total_len = 3 + 1 + len(msg_body)   # NNN + space + body
                if total_len > 999:
                    print(f"{line}: ERR message too long")
                    continue
                message = f"{total_len:03d} {msg_body}"

            else:  # PUT
                if len(parts) < 3:
                    print(f"{line}: ERR missing value")
                    continue
                key = parts[1]
                value = parts[2]
                if len(key) > 999 or len(value) > 999:
                    print(f"{line}: ERR key or value too long")
                    continue
                if len(key) + len(value) + 1 > 970:
                    print(f"{line}: ERR combined key+value length exceeds 970")
                    continue
                msg_body = f"P {key} {value}"
                total_len = 3 + 1 + len(msg_body)
                if total_len > 999:
                    print(f"{line}: ERR message too long")
                    continue
                message = f"{total_len:03d} {msg_body}"

            # Send the message
            sock.sendall(message.encode())

            # TASK 3: Send the message to the server, then receive the response.
            # - Send:    sock.sendall(message.encode())
            # - Receive: first read 3 bytes to get the response size (like the server does).
            #            Then read the remaining (size - 3) bytes to get the response body.
            len_data = b""
            while len(len_data) < 3:
                chunk = sock.recv(3 - len(len_data))
                if not chunk:
                    raise socket.error("Connection closed by server")
                len_data += chunk
            resp_len = int(len_data.decode())
            # Read the response body (length = resp_len - 3)
            remaining = resp_len - 3
            response_buffer = b""
            while len(response_buffer) < remaining:
                chunk = sock.recv(remaining - len(response_buffer))
                if not chunk:
                    raise socket.error("Connection closed while reading response body")
                response_buffer += chunk

            response = response_buffer.decode().strip()
            print(f"{line}: {response}")

    except (socket.error, ValueError) as e:
        print(f"Error: {e}")
        sys.exit(1)
    finally:
        # TASK 4: Close the socket when done (already called for you — explain why
        # finally: is the right place to do this even if an error occurs above).
        """occurred in the 'try' block or not. This ensures the socket is always closed,
        preventing resource leaks even if an error(like network failure, malformed response,
        or KeyboardInterrupt) interrupts the normal flow. Without this, the socket might 
        remain open, consuming system resources until the program exits or the OS garbage collects it."""
        
        sock.close()

if __name__ == "__main__":
    main()