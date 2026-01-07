import smtplib
import socket

# Force IPv4
def create_connection_ipv4(address, timeout=socket._GLOBAL_DEFAULT_TIMEOUT, source_address=None):
    host, port = address
    err = None
    for res in socket.getaddrinfo(host, port, socket.AF_INET, socket.SOCK_STREAM):
        af, socktype, proto, canonname, sa = res
        sock = None
        try:
            sock = socket.socket(af, socktype, proto)
            if timeout is not socket._GLOBAL_DEFAULT_TIMEOUT:
                sock.settimeout(timeout)
            if source_address:
                sock.bind(source_address)
            sock.connect(sa)
            return sock
        except socket.error as _:
            err = _
            if sock is not None:
                sock.close()
    if err is not None:
        raise err
    else:
        raise socket.error("getaddrinfo returns an empty list")

socket.create_connection = create_connection_ipv4

print("DEBUG: Testing connection to smtp.gmail.com on Port 2525 (Alternative Port)...")

try:
    server = smtplib.SMTP('smtp.gmail.com', 587) # Gmail doesn't support 2525 officially, but let's re-verify 587 with a simpler script first.
    # Wait, Gmail supports 587, 465, and 25 (usually blocked). 
    # Some sources say Gmail does NOT support 2525.
    # Alternatives: try 'smtp.gmail.com' on 25.
    
    # Actually, let's try to ping port 587 specifically with a socket connect to see if it's open.
    pass
except Exception as e:
    pass

# Redoing script to just test socket connectivity to various ports.
import socket

ports_to_test = [587, 465, 25, 2525]
host = "smtp.gmail.com"

print(f"Testing connectivity to {host}...")

for port in ports_to_test:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(5)
    result = sock.connect_ex((host, port))
    if result == 0:
        print(f"Port {port}: OPEN - Connection Successful")
    else:
        print(f"Port {port}: CLOSED/BLOCKED - Error Code {result}")
    sock.close()
