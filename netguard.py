"""Forwarding proxy that keeps the test browser away from private addresses.

Every connection passes through here, including the ones made by redirects.
The address that is checked is the same address that gets connected to.
"""
import asyncio
import contextlib
import ipaddress
import socket
from urllib.parse import urlsplit


def public(ip):
    address = ipaddress.ip_address(ip.split("%")[0])
    return address.is_global and not address.is_multicast


async def connect(host, port):
    loop = asyncio.get_running_loop()
    found = await loop.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    ips = [item[4][0] for item in found]
    if not ips or not all(public(ip) for ip in ips):
        raise PermissionError(host)
    for ip in ips:
        with contextlib.suppress(OSError, asyncio.TimeoutError):
            return await asyncio.wait_for(asyncio.open_connection(ip, port), 10)
    raise OSError("Could not connect")


async def pipe(reader, writer):
    try:
        while data := await reader.read(65536):
            writer.write(data)
            await writer.drain()
    except OSError:
        pass
    finally:
        writer.close()


async def handle(reader, writer):
    try:
        head = (await reader.readuntil(b"\r\n\r\n")).decode("latin-1")
        lines = head.split("\r\n")
        method, target, version = lines[0].split(" ", 2)
        tunnel = method == "CONNECT"
        url = urlsplit("//" + target if tunnel else target)
        port = url.port or (443 if tunnel else 80)
        remote_reader, remote_writer = await connect(url.hostname, port)
        if tunnel:
            writer.write(b"HTTP/1.1 200 Connection established\r\n\r\n")
        else:
            path = (url.path or "/") + ("?" + url.query if url.query else "")
            skip = ("connection:", "proxy-connection:")
            kept = [x for x in lines[1:] if x and not x.lower().startswith(skip)]
            request = [f"{method} {path} {version}", *kept, "Connection: close"]
            remote_writer.write(("\r\n".join(request) + "\r\n\r\n").encode("latin-1"))
        await asyncio.gather(pipe(reader, remote_writer), pipe(remote_reader, writer))
    except PermissionError:
        writer.write(b"HTTP/1.1 403 Forbidden\r\nX-User-Zero: blocked\r\n"
                     b"Content-Length: 7\r\nConnection: close\r\n\r\nBlocked")
    except (OSError, ValueError, asyncio.IncompleteReadError, asyncio.LimitOverrunError):
        writer.write(b"HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\n\r\n")
    finally:
        writer.close()


@contextlib.asynccontextmanager
async def guarded(enabled):
    """Yield proxy settings for Playwright, or None when local scans are allowed."""
    if not enabled:
        yield None
        return
    server = await asyncio.start_server(handle, "127.0.0.1", 0)
    try:
        yield {"server": f"http://127.0.0.1:{server.sockets[0].getsockname()[1]}"}
    finally:
        server.close()
