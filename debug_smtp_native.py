import smtplib
import socket
import ssl
import os
import sys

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

# Monkey patch socket create_connection to force IPv4
socket.create_connection = create_connection_ipv4

username = "bhuvaneswarib811@gmail.com"
password = "pcdb mozu tzzi ftmg".replace(" ", "")

print(f"DEBUG: Starting Native SMTP Test (IPv4 Forced)...")
print(f"DEBUG: User: {username}")

try:
    print("DEBUG: Connecting to smtp.gmail.com:587...")
    # Increase timeout to 30 seconds
    server = smtplib.SMTP('smtp.gmail.com', 587, timeout=30)
    server.set_debuglevel(1)
    
    print("DEBUG: EHLO...")
    server.ehlo()
    
    print("DEBUG: STARTTLS...")
    server.starttls()
    
    print("DEBUG: EHLO (Again)...")
    server.ehlo()
    
    print("DEBUG: Logging in...")
    server.login(username, password)
    
    print("DEBUG: Sending mail...")
    msg = f"Subject: Native Test\n\nIt works!"
    server.sendmail(username, username, msg)
    
    print("DEBUG: Quit...")
    server.quit()
    print("SUCCESS: Native SMTP Email Sent!")
    
except Exception as e:
    print("\nFAILURE:")
    print(e)
    input("Press Enter to exit...")
