# p2p.py for CSCI 351 Data Comms & Networking Project
# Authors: Kashyap Bendapudi (ksb4864@rit.edu)
#          Mathew Prokuda (mlp1769@rit.edu)

import asyncio
import json
import os
import socket
import threading
import time
import hashlib
from pathlib import Path

from kademlia.network import Server
FILE_PORT          = 12345
DHT_PORT           = 8468
DISCOVERY_PORT     = 12346
BROADCAST_INTERVAL = 15
CHUNK_SIZE         = 1024

known_peers: dict = {}
peers_lock = threading.Lock()

def get_local_ip():
    """
    Get the local IP address of the machine by connecting to a public DNS server.
    """
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    finally:
        s.close()

def handle_client(conn):
    """
    Handles incoming TCP connections for file requests:
    -The server runs this module as a continuous loop that listens for incoming messages from a client.
    
    -The client can send two types of messages: a request for the list of files the server has, or a request for a specific file. If the client requests the list of files, the server responds with a comma-separated list of filenames located in the "data" directory. If the client requests a specific file, the server checks if the file exists in the "data" directory. If it does, it sends an "EXISTS" message followed by the file size, and then streams the file contents in chunks. If the file does not exist, it sends an "ERR" message. The connection remains open for multiple requests until the client disconnects.
    
    -The server only shares files that are located in the "data" directory, which is a subdirectory of the working directory where the p2p.py file is located.
    
    -The second request type is a request for a specific file. The client sends the filename as a message, and the server checks if that file exists in the "data" directory. If it does, the server responds with an "EXISTS" message followed by the file size, and then streams the file contents in chunks. If the file does not exist, the server responds with an "ERR" message. The connection remains open for multiple requests until the client disconnects.
    """
    while True:

        response = conn.recv(CHUNK_SIZE).decode('utf-8')
        #if response is a request for files
        if response.startswith("SEND ME YOUR FILES"):

            # list files in data directory
            data_dir = Path.cwd() / "data"
            dir_list = os.listdir(data_dir)

            msg = "MY FILES ,"
            for dataFile in dir_list:
                msg += str(dataFile) + ","

            # send list files to client
            conn.send(msg.encode('utf-8'))


        else:
            if not response:
                break
            file_path = Path.cwd() / "data" / response
            if os.path.isfile(file_path):
                # Compute checksum first
                hash_function = hashlib.new("sha256")
                with open(file_path, 'rb') as f:
                    for chunk in iter(lambda: f.read(65536), b""):
                        hash_function.update(chunk)
                checksum = hash_function.hexdigest()

                # Send EXISTS, filesize, and checksum all in one message
                filesize = os.path.getsize(file_path)
                conn.send(b"EXISTS " + str(filesize).encode('utf-8') + b" " + checksum.encode('utf-8')+ b"\n")
                with open(file_path, 'rb') as f:
                    #send the file
                    bytes_read = f.read(CHUNK_SIZE)
                    while bytes_read:
                        conn.send(bytes_read)
                        bytes_read = f.read(CHUNK_SIZE)


                print(f"Sent: {response}")


            else:
                # File not found -- send error and keep the connection open for next request
                conn.send(b"ERR")
    conn.close()


def start_server(host='0.0.0.0', port=FILE_PORT):
    """
    This function starts the TCP server that listens for incoming requests from clients.
    
    It creates a socket and binds it to the specified host and port.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((host, port))
    sock.listen(5)
    print(f"Listening on {host}:{port}")
    while True:
        conn, addr = sock.accept()
        print(f"Connected by {addr}")
        threading.Thread(target=handle_client, args=(conn,), daemon=True).start()

def request_list_of_files(host, port=FILE_PORT):
    """
    This module is used for requesting the list of files that a peer has.

    This is where the client sends the "SEND ME YOUR FILES" message to the server, which is then handled by the handle_client function.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((host, port))

    sock.sendall(("SEND ME YOUR FILES").encode('utf-8'))
    response = sock.recv(CHUNK_SIZE).decode('utf-8')

    if response.startswith("MY FILES"):
        list_of_files = response.split(",")
        del list_of_files[-1]
        del list_of_files[0]
        print("\tfiles: ")
        for file in list_of_files:
            print("\t\t"+str(file))

        sock.close()
        return True
    else:
        sock.close()
        return False

def request_file(host='localhost', port=FILE_PORT, filename=''):
    """
    The client uses this function to request specific files from it's peers.

    The client sends the filename as a message to the server with the defined usage above.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((host, port))
    file_save_as = str(filename)
    sock.sendall(filename.encode('utf-8'))
    header = b""
    while not header.endswith(b"\n"):
        header += sock.recv(1)
    response = header.decode('utf-8').strip()

    if response.startswith("EXISTS"):
        filesize = int(response.split()[1])
        print(f"File exists, size: {filesize} bytes")

        # get checksum from server
        checksum_from_server = response.split()[2]

        with open(f"{os.getcwd()}\\data\\{file_save_as}", 'wb') as f:
            bytes_received = 0
            while bytes_received < filesize:
                bytes_read = sock.recv(CHUNK_SIZE)
                if not bytes_read:
                    break
                f.write(bytes_read)
                bytes_received += len(bytes_read)

        f.close()

        hash_function = hashlib.new("sha256")
        with open(f"{os.getcwd()}\\data\\{file_save_as}", 'rb') as f:
            for chunk in iter(lambda: f.read(65536), b""):
                hash_function.update(chunk)
        my_checksum = hash_function.hexdigest()


        # check file integrity
        if(str(my_checksum)!=str(checksum_from_server)):
            print(f"The file \"{file_save_as}\" was corrupted during download.")
            if os.path.exists(f"{os.getcwd()}\\data\\{file_save_as}"):
                os.remove(f"{os.getcwd()}\\data\\{file_save_as}")
            sock.close()
            return False

        print(f"Downloaded: {file_save_as}")

        sock.close()
        return True
    else:
        print("File does not exist.")
        sock.close()
        return False


def get_broadcast_address(local_ip):
    """
    This function calculates the broadcast address for the local network by taking the local IP address and replacing the last octet with 255.
    
    This is what allows the application to broadcast messages to all devices on that network.
    """
    parts = local_ip.split('.')
    parts[3] = '255'
    return '.'.join(parts)


async def dht_bootstrap(dht_node, peer_ip, peer_port):
    """
    This is an asynchronous function that bootstraps the DHT node by connecting to a known peer's IP and DHT port.

    We use the Kademlia library for the DHT implmentation.
    """
    print(f"[DHT] Bootstrapping via {peer_ip}:{peer_port} ...")
    await dht_node.bootstrap([(peer_ip, peer_port)])
    print("[DHT] Bootstrap complete.")


def broadcast_presence(local_ip):
    """
    The function continuously broadcasts the local machine's presence on the network by sending a UDP message to the broadcast address every BROADCAST_INTERVAL seconds.     
    """
    broadcast_addr = get_broadcast_address(local_ip)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    msg = json.dumps({
        "type":     "BROADCAST",
        "ip":       local_ip,
        "dht_port": DHT_PORT,
    }).encode("utf-8")
    while True:
        sock.sendto(msg, (broadcast_addr, DISCOVERY_PORT))
        #print(f"[Discovery] Broadcasting to {broadcast_addr}:{DISCOVERY_PORT}")
        time.sleep(BROADCAST_INTERVAL)


def listen_for_peers(local_ip, dht_node, dht_loop):
    """
    The function listens for incoming UDP messages that are being broadcast.

    When it receives a message, it checks if the message is a broadcast message and if the peer IP is not the same as the local IP. 
    
    If it's a new peer, it adds the peer to the known_peers dictionary and bootstraps the DHT node with that peer's IP and DHT port.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("", DISCOVERY_PORT))
    sock.settimeout(1.0)
    print(f"[Discovery] Listening for peers on UDP :{DISCOVERY_PORT}")
    while True:
        try:
            data, _ = sock.recvfrom(65535)
            msg = json.loads(data.decode("utf-8"))
            if msg.get("type") != "BROADCAST":
                continue
            peer_ip   = str(msg.get("ip"))

            peer_port = int(msg.get("dht_port", DHT_PORT))
            if not peer_ip or peer_ip == local_ip:
                continue
            with peers_lock:
                is_new = peer_ip not in known_peers
                known_peers[peer_ip] = time.time()
            if is_new:
                print(f"\n[Discovery] New peer: {peer_ip}")
                asyncio.run_coroutine_threadsafe(
                    dht_bootstrap(dht_node, peer_ip, peer_port), dht_loop
                )
        except socket.timeout:
            pass
        except Exception:
            pass


async def start_dht():
    """
    This is an asynchronous function that starts the DHT server on the specified port.
    """
    dht = Server()
    await dht.listen(DHT_PORT)
    print(f"[DHT] Listening on port {DHT_PORT}")
    return dht


def start_discovery(local_ip):
    """
    This function starts the dicovery process by creating an event loop for the DHT and starting two threads:

    1. A thread for broadcasting the local machine's presence on the network.
    
    2. A thread for listening for incoming broadcast messages from other peers.
    """
    loop = asyncio.SelectorEventLoop()
    asyncio.set_event_loop(loop)
    dht_node = loop.run_until_complete(start_dht())
    threading.Thread(target=broadcast_presence, args=(local_ip,), daemon=True).start()
    threading.Thread(target=listen_for_peers, args=(local_ip, dht_node, loop), daemon=True).start()
    loop.run_forever()

def cli():
    """
    The Command Line Interface Function:

    It allows the user to interact with the app by typing the following commands:
    
        1. "peers" to list discovered peers and their files.
    
        2. "request <filename>" to download a file from a peer.
    
        3. "quit" to exit the application.
    """
    print("\nCommands:")
    print("  peers                               -- list discovered peers")
    print("  request <filename>.<filetype>       -- download a file from a peer")
    print("  quit                                -- exit\n")

    while True:
        try:
            line = input("> ").strip()
        except (KeyboardInterrupt, EOFError):
            break

        if not line:
            continue

        parts = line.split()
        cmd   = parts[0].lower()

        if cmd == "peers":
            with peers_lock:
                snapshot = dict(known_peers)
            if not snapshot:
                print("  No peers discovered yet.")
            else:
                for ip in snapshot:
                    print(f"peer: {ip}")
                    request_list_of_files(ip)


        elif cmd == "request":
            if len(parts) < 2:
                print("  Usage: request <filename>")
                continue
            for peer in known_peers.keys():
                print('peer: ' + str(peer))
                if request_file(str(peer), filename=parts[1]):
                    print("request successful!")
                    break


        elif cmd == "quit":
            break

        else:
            print(f"  Unknown command: '{cmd}'")



def main():
    """
    The main function which initializes our application using the local IP address.

    Then starts the two threads, for starting discovery and starting the server. After which it starts the CLI.
    """
    local_ip = get_local_ip()
    print(f"[*] Local IP : {local_ip}")
    threading.Thread(target=start_discovery, args=(local_ip,), daemon=True).start()
    threading.Thread(target=start_server, daemon=True).start()
    time.sleep(0.5)

    cli()
    print("[*] Stopped.")


if __name__ == "__main__":
    main()
