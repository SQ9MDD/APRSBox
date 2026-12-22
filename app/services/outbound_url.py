from __future__ import annotations

import errno
import http.client
import ipaddress
import os
import re
import socket
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import (
    HTTPDefaultErrorHandler,
    HTTPErrorProcessor,
    HTTPHandler,
    HTTPSHandler,
    HTTPRedirectHandler,
    OpenerDirector,
    Request,
)

_ALLOWED_SCHEMES = frozenset({"http", "https"})
_ALWAYS_BLOCKED_NETWORKS = (
    ipaddress.ip_network("169.254.169.254/32"),
    ipaddress.ip_network("fd00:ec2::254/128"),
)
_TEMPLATE_TOKEN_RE = re.compile(r"\{\s*[^{}\s]+\s*\}")
_TRUTHY_VALUES = frozenset({"1", "true", "yes", "on"})


class OutboundUrlError(ValueError):
    """Raised when an outbound URL violates the egress policy."""


class OutboundConnectionError(OSError):
    """Raised when a validated host resolves to a disallowed address."""


def _env_flag(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return str(raw).strip().lower() in _TRUTHY_VALUES


def _allow_private_outbound() -> bool:
    return _env_flag("APRSBOX_OUTBOUND_ALLOW_PRIVATE", default=False)


def _allowlist_entries() -> list[str]:
    raw = os.getenv("APRSBOX_OUTBOUND_ALLOWED_HOSTS", "")
    return [entry.strip() for entry in str(raw or "").split(",") if entry.strip()]


def _normalize_host(host: str) -> str:
    return str(host or "").strip().strip("[]").rstrip(".").casefold()


def _ip_from_text(value: object) -> ipaddress.IPv4Address | ipaddress.IPv6Address | None:
    text = str(value or "").strip().split("%", 1)[0]
    if text.startswith("[") and text.endswith("]"):
        text = text[1:-1]
    try:
        address = ipaddress.ip_address(text)
    except ValueError:
        return None
    if isinstance(address, ipaddress.IPv6Address) and address.ipv4_mapped is not None:
        return address.ipv4_mapped
    return address


def _is_always_blocked_address(address: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    return any(address in network for network in _ALWAYS_BLOCKED_NETWORKS)


def _is_public_address(address: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    if _is_always_blocked_address(address):
        return False
    return bool(
        address.is_global
        and not address.is_private
        and not address.is_loopback
        and not address.is_link_local
        and not address.is_multicast
        and not address.is_reserved
        and not address.is_unspecified
    )


def _entry_matches_host(entry: str, host: str) -> bool:
    normalized_entry = _normalize_host(entry)
    if not normalized_entry:
        return False
    if "/" in normalized_entry:
        return False
    return normalized_entry == host


def _entry_matches_address(entry: str, address: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    text = str(entry or "").strip()
    if not text:
        return False
    if "/" in text:
        try:
            network = ipaddress.ip_network(text, strict=False)
        except ValueError:
            return False
        return address in network
    entry_address = _ip_from_text(text)
    return entry_address is not None and entry_address == address


def _host_is_explicitly_allowed(host: str) -> bool:
    normalized_host = _normalize_host(host)
    if _allow_private_outbound():
        return True
    return any(_entry_matches_host(entry, normalized_host) for entry in _allowlist_entries())


def _address_is_explicitly_allowed(address: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    if _allow_private_outbound():
        return True
    return any(_entry_matches_address(entry, address) for entry in _allowlist_entries())


def _assert_destination_allowed(host: str, address: ipaddress.IPv4Address | ipaddress.IPv6Address) -> None:
    if _is_always_blocked_address(address):
        raise OutboundConnectionError(
            f"Outbound destination {address} is blocked by the SSRF protection policy."
        )
    if _is_public_address(address):
        return
    if _host_is_explicitly_allowed(host) or _address_is_explicitly_allowed(address):
        return
    raise OutboundConnectionError(
        "Outbound destination "
        f"{host} ({address}) is not publicly routable and is blocked by the SSRF protection policy. "
        "Configure APRSBOX_OUTBOUND_ALLOWED_HOSTS or APRSBOX_OUTBOUND_ALLOW_PRIVATE to allow it explicitly."
    )


def _validate_parsed_url(text: str, *, label: str) -> tuple[str, int | None]:
    if not text:
        raise OutboundUrlError(f"{label} is required.")
    if any(ord(char) <= 0x20 or ord(char) == 0x7F for char in text):
        raise OutboundUrlError(f"{label} must not contain whitespace or control characters.")
    if "\\" in text:
        raise OutboundUrlError(f"{label} must not contain backslashes.")
    try:
        parsed = urlsplit(text)
        hostname = parsed.hostname
        port = parsed.port
    except ValueError as exc:
        raise OutboundUrlError(f"{label} is invalid: {exc}") from exc
    scheme = str(parsed.scheme or "").lower()
    if scheme not in _ALLOWED_SCHEMES:
        raise OutboundUrlError(f"{label} must use http or https.")
    if not hostname:
        raise OutboundUrlError(f"{label} must include a host.")
    if parsed.username is not None or parsed.password is not None:
        raise OutboundUrlError(f"{label} must not include embedded credentials.")
    if port is not None and not 1 <= int(port) <= 65535:
        raise OutboundUrlError(f"{label} contains an invalid port.")
    host = _normalize_host(hostname)
    if not host:
        raise OutboundUrlError(f"{label} must include a host.")
    if host in {"localhost", "localhost.localdomain"} and not _host_is_explicitly_allowed(host):
        raise OutboundUrlError(f"{label} must not target loopback host {host}.")
    literal_address = _ip_from_text(host)
    if literal_address is not None:
        if _is_always_blocked_address(literal_address):
            raise OutboundUrlError(f"{label} targets a blocked address ({literal_address}).")
        if not _is_public_address(literal_address) and not (
            _host_is_explicitly_allowed(host) or _address_is_explicitly_allowed(literal_address)
        ):
            raise OutboundUrlError(
                f"{label} targets a non-public address ({literal_address}) blocked by the SSRF protection policy."
            )
    return host, port


def validate_http_url_static(value: object, *, label: str = "URL") -> str:
    text = str(value or "").strip()
    _validate_parsed_url(text, label=label)
    return text


def validate_http_url_template(value: object, *, label: str = "URL template") -> str:
    text = str(value or "").strip()
    if not text:
        raise OutboundUrlError(f"{label} is required.")
    # Replace tile placeholders with inert values before checking the URL
    # structure. Placeholders with spaces (e.g. "{ z }") are valid in map
    # templates, so validation happens on the rendered preview instead.
    preview = _TEMPLATE_TOKEN_RE.sub("1", text)
    _validate_parsed_url(preview, label=label)
    return text


def resolve_outbound_addresses(host: str, port: int | None) -> list[tuple[int, int, int, tuple[object, ...]]]:
    normalized_host = _normalize_host(host)
    if not normalized_host:
        raise OutboundConnectionError("Outbound host is empty.")
    literal_address = _ip_from_text(normalized_host)
    if literal_address is not None:
        _assert_destination_allowed(normalized_host, literal_address)
        family = socket.AF_INET6 if literal_address.version == 6 else socket.AF_INET
        address_tuple: tuple[object, ...]
        if family == socket.AF_INET:
            address_tuple = (str(literal_address), int(port or 0))
        else:
            address_tuple = (str(literal_address), int(port or 0), 0, 0)
        return [(family, socket.SOCK_STREAM, socket.IPPROTO_TCP, address_tuple)]

    try:
        infos = socket.getaddrinfo(
            normalized_host,
            port,
            family=socket.AF_UNSPEC,
            type=socket.SOCK_STREAM,
            proto=socket.IPPROTO_TCP,
        )
    except socket.gaierror as exc:
        raise OutboundConnectionError(f"Could not resolve outbound host {host}: {exc}") from exc

    resolved: list[tuple[int, int, int, tuple[object, ...]]] = []
    seen: set[tuple[object, ...]] = set()
    for family, socktype, proto, _canonname, sockaddr in infos:
        address = _ip_from_text(sockaddr[0])
        if address is None:
            continue
        _assert_destination_allowed(normalized_host, address)
        key = (family, tuple(sockaddr))
        if key in seen:
            continue
        seen.add(key)
        resolved.append((family, socktype, proto, sockaddr))
    if not resolved:
        raise OutboundConnectionError(f"Outbound host {host} did not resolve to any usable address.")
    return resolved


def _create_validated_socket(
    host: str,
    port: int,
    timeout: object,
    source_address: tuple[str, int] | None,
) -> socket.socket:
    addresses = resolve_outbound_addresses(host, port)
    last_error: OSError | None = None
    for family, socktype, proto, sockaddr in addresses:
        sock = socket.socket(family, socktype, proto)
        try:
            if timeout is not None and timeout is not socket._GLOBAL_DEFAULT_TIMEOUT:
                sock.settimeout(timeout)  # type: ignore[arg-type]
            if source_address:
                sock.bind(source_address)
            sock.connect(sockaddr)
            try:
                sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            except OSError as exc:
                if exc.errno != errno.ENOPROTOOPT:
                    raise
            return sock
        except OSError as exc:
            last_error = exc
            sock.close()
    if last_error is not None:
        raise last_error
    raise OutboundConnectionError(f"Could not connect to outbound host {host}.")


class _SafeHTTPConnection(http.client.HTTPConnection):
    def connect(self) -> None:
        self.sock = _create_validated_socket(
            self.host,
            self.port,
            self.timeout,
            self.source_address,
        )
        if self._tunnel_host:
            self._tunnel()


class _SafeHTTPSConnection(http.client.HTTPSConnection):
    def connect(self) -> None:
        self.sock = _create_validated_socket(
            self.host,
            self.port,
            self.timeout,
            self.source_address,
        )
        server_hostname = self._tunnel_host if self._tunnel_host else self.host
        self.sock = self._context.wrap_socket(self.sock, server_hostname=server_hostname)


class _SafeHTTPHandler(HTTPHandler):
    def http_open(self, req):  # type: ignore[no-untyped-def]
        return self.do_open(_SafeHTTPConnection, req)


class _SafeHTTPSHandler(HTTPSHandler):
    def https_open(self, req):  # type: ignore[no-untyped-def]
        return self.do_open(_SafeHTTPSConnection, req, context=self._context)


class _SafeRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[no-untyped-def]
        try:
            validate_http_url_static(newurl, label="Redirect URL")
        except OutboundUrlError as exc:
            raise URLError(str(exc)) from exc
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def safe_urlopen(
    url: str | Request,
    data: bytes | None = None,
    timeout: float | object = socket._GLOBAL_DEFAULT_TIMEOUT,
    *,
    context: object | None = None,
    **kwargs: object,
) -> object:
    """Open an HTTP(S) URL while enforcing the outbound egress policy.

    Only http:// and https:// are supported. Every connection and redirect is
    validated after DNS resolution and connects directly to the checked IP
    address, preventing access to loopback, private, link-local, Docker bridge
    and cloud metadata destinations unless explicitly allowlisted.
    """
    if isinstance(url, Request):
        request = url
    else:
        request = Request(url, data=data)
    try:
        validate_http_url_static(request.full_url)
    except OutboundUrlError as exc:
        raise URLError(str(exc)) from exc

    opener = OpenerDirector()
    opener.add_handler(_SafeHTTPHandler())
    opener.add_handler(_SafeHTTPSHandler(context=context))
    opener.add_handler(_SafeRedirectHandler())
    opener.add_handler(HTTPDefaultErrorHandler())
    opener.add_handler(HTTPErrorProcessor())
    return opener.open(request, timeout=timeout)  # type: ignore[arg-type]
