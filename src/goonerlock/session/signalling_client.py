"""
WebSocket signalling client.
Connects to the Replit-hosted signalling server for auth, pairing, and presence.
"""

from __future__ import annotations

from __future__ import annotations

import json
import asyncio
import threading
from typing import Callable

try:
    from PyQt5.QtCore import QObject, pyqtSignal
except Exception:  # pragma: no cover - headless recovery tests
    class QObject:
        pass

    def pyqtSignal(*_args, **_kwargs):
        class _Signal:
            def connect(self, *_args, **_kwargs):
                return None

            def emit(self, *_args, **_kwargs):
                return None

        return _Signal()

SIGNAL_URL = 'wss://api.goonerlock.com/ws'
REGISTER_URL = 'https://api.goonerlock.com/register'
RECONNECT_SECS = 5


class SignallingSignals(QObject):
    """Qt signals emitted by the signalling client."""
    connected = pyqtSignal()
    disconnected = pyqtSignal()
    auth_ok = pyqtSignal(list)            # online_partners
    auth_error = pyqtSignal(str)          # reason
    token_refreshed = pyqtSignal(str)    # new_token
    pair_request = pyqtSignal(str, str)   # dom_username, dom_public_key
    partner_online = pyqtSignal(str)      # username
    partner_offline = pyqtSignal(str)     # username
    unpaired = pyqtSignal(str)            # by_username
    session_command = pyqtSignal(str, dict)  # command_type, payload
    pairing_code_result = pyqtSignal(bool, str, str)  # success, domUsername, reason
    pairing_approved = pyqtSignal(str)    # domUsername
    pairing_denied = pyqtSignal(str)      # domUsername
    group_join_result = pyqtSignal(bool, str, str)  # success, domUsername, reason
    group_lobby_closed = pyqtSignal()
    kicked_from_lobby = pyqtSignal()
    group_session_starting = pyqtSignal(str, dict)  # domUsername, config
    session_restored = pyqtSignal(str)               # domUsername


class SignallingClient:
    """
    Async WebSocket client for the GoonerLock signalling server.
    Runs its own asyncio event loop in a background thread.
    """

    def __init__(self):
        self.signals = SignallingSignals()
        self._username: str = ''
        self._token: str = ''
        self._ws = None
        self._loop: asyncio.AbstractEventLoop | None = None
        self._thread: threading.Thread | None = None
        self._running = False
        self._reauth_attempted = False
        self._pending_messages: list[dict] = []

    def connect(self, username: str, token: str):
        """Start the signalling connection in a background thread."""
        self._username = username
        self._token = token
        self._running = True

        self._thread = threading.Thread(
            target=self._run_loop, daemon=True, name='signalling',
        )
        self._thread.start()

    def _run_loop(self):
        """Run asyncio event loop for WebSocket."""
        self._loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self._loop)
        self._loop.run_until_complete(self._connect_loop())

    async def _connect_loop(self):
        """Auto-reconnecting WebSocket connection loop."""
        try:
            import websockets
        except ImportError:
            print('[Signalling] websockets not installed')
            return

        while self._running:
            try:
                async with websockets.connect(SIGNAL_URL, open_timeout=10) as ws:
                    self._ws = ws
                    print(f'[Signalling] Connected to {SIGNAL_URL}')

                    # Authenticate
                    await self._send({
                        'type': 'auth',
                        'username': self._username,
                        'token': self._token,
                    })

                    self._reauth_attempted = False

                    # Message loop
                    async for raw in ws:
                        try:
                            msg = json.loads(raw)
                        except json.JSONDecodeError as e:
                            print(f'[Signalling] Malformed JSON: {e}')
                            continue

                        # Inline re-register on auth-error
                        if msg.get('type') == 'auth-error' and not self._reauth_attempted:
                            self._reauth_attempted = True
                            reason = msg.get('reason', 'Unknown')
                            print('[Signalling] Auth error: {} — re-registering inline'.format(reason))
                            self.signals.auth_error.emit(reason)
                            # Run synchronous register in executor to avoid blocking event loop
                            loop = asyncio.get_event_loop()
                            result = await loop.run_in_executor(None, self.register, self._username)
                            if result and result.get('token'):
                                self._token = result['token']
                                print('[Signalling] Re-registered, re-authing on same socket')
                                self.signals.token_refreshed.emit(self._token)
                                await self._send({
                                    'type': 'auth',
                                    'username': self._username,
                                    'token': self._token,
                                })
                            else:
                                print('[Signalling] Re-registration failed')
                            continue

                        await self._handle_message(msg)

            except Exception as e:
                print(f'[Signalling] Connection error: {e}')

            self._ws = None
            self.signals.disconnected.emit()

            if self._running:
                print(f'[Signalling] Reconnecting in {RECONNECT_SECS}s...')
                await asyncio.sleep(RECONNECT_SECS)

    async def _handle_message(self, msg: dict):
        """Route incoming signalling messages to Qt signals."""
        msg_type = msg.get('type', '')
        print(f'[Signalling] << {msg_type}')

        if msg_type == 'auth-ok':
            partners = msg.get('onlinePartners', [])
            self.signals.connected.emit()
            self.signals.auth_ok.emit(partners)
            # Flush any messages queued while disconnected
            if self._pending_messages:
                pending = self._pending_messages[:]
                self._pending_messages.clear()
                for queued in pending:
                    print('[Signalling] >> {} (flushed)'.format(queued.get('type', '?')))
                    await self._send(queued)

        elif msg_type == 'auth-error':
            reason = msg.get('reason', 'Unknown auth error')
            print('[Signalling] Auth error: {}'.format(reason))
            self.signals.auth_error.emit(reason)

        elif msg_type == 'pair-request':
            self.signals.pair_request.emit(
                msg.get('domUsername', ''),
                msg.get('domPublicKey', ''),
            )

        elif msg_type == 'partner-online':
            self.signals.partner_online.emit(msg.get('username', ''))

        elif msg_type == 'partner-offline':
            self.signals.partner_offline.emit(msg.get('username', ''))

        elif msg_type == 'unpaired':
            self.signals.unpaired.emit(msg.get('by', ''))

        elif msg_type in (
            'start-session', 'end-session', 'set-tile-size', 'get-state',
            'update-session',
        ):
            self.signals.session_command.emit(msg_type, msg)

        elif msg_type == 'webrtc-offer':
            self.signals.session_command.emit('webrtc-offer', msg)

        elif msg_type == 'webrtc-ice':
            self.signals.session_command.emit('webrtc-ice', msg)

        elif msg_type == 'session-restored':
            dom_username = msg.get('domUsername', '')
            if dom_username:
                self.signals.session_restored.emit(dom_username)

        # Pairing code flow
        elif msg_type == 'pairing-code-result':
            self.signals.pairing_code_result.emit(
                msg.get('success', False),
                msg.get('domUsername', ''),
                msg.get('reason', ''),
            )

        elif msg_type == 'pairing-approved':
            self.signals.pairing_approved.emit(msg.get('domUsername', ''))

        elif msg_type == 'pairing-denied':
            self.signals.pairing_denied.emit(msg.get('domUsername', ''))

        # Group lobby flow
        elif msg_type == 'group-join-result':
            self.signals.group_join_result.emit(
                msg.get('success', False),
                msg.get('domUsername', ''),
                msg.get('reason', ''),
            )

        elif msg_type == 'group-lobby-closed':
            self.signals.group_lobby_closed.emit()

        elif msg_type == 'kicked-from-lobby':
            self.signals.kicked_from_lobby.emit()

        elif msg_type == 'group-session-starting':
            self.signals.group_session_starting.emit(
                msg.get('domUsername', ''),
                msg.get('config', {}),
            )

        # New session command types (censor style, border, text)
        elif msg_type in (
            'set-censor-style', 'set-border-style', 'set-text-phrase',
        ):
            self.signals.session_command.emit(msg_type, msg)

    async def _send(self, msg: dict):
        """Send a JSON message over WebSocket."""
        ws = self._ws
        if ws:
            try:
                await ws.send(json.dumps(msg))
            except Exception as e:
                print(f'[Signalling] Send error: {e}')

    def send_message(self, msg: dict):
        """Thread-safe send from Qt thread. Queues if disconnected."""
        loop = self._loop
        ws = self._ws
        if loop and ws:
            print(f'[Signalling] >> {msg.get("type", "?")}')
            asyncio.run_coroutine_threadsafe(self._send(msg), loop)
        else:
            print(f'[Signalling] QUEUED (no connection): {msg.get("type", "?")}')
            self._pending_messages.append(msg)

    def send_pair_response(self, dom_username: str, approved: bool):
        """Respond to a pairing request."""
        self.send_message({
            'type': 'pair-response',
            'domUsername': dom_username,
            'approved': approved,
        })

    def send_unpair(self, partner_username: str):
        """Unpair from a dom."""
        self.send_message({
            'type': 'unpair',
            'partnerUsername': partner_username,
        })

    def send_webrtc_answer(self, dom_username: str, sdp: str):
        """Send a WebRTC answer back to a dom."""
        self.send_message({
            'type': 'webrtc-answer',
            'domUsername': dom_username,
            'subUsername': self._username,
            'sdp': sdp,
        })

    def send_webrtc_ice(self, dom_username: str, candidate: dict):
        """Send an ICE candidate to a dom."""
        self.send_message({
            'type': 'webrtc-ice',
            'domUsername': dom_username,
            'subUsername': self._username,
            'candidate': candidate,
        })

    def send_submit_pairing_code(self, code: str):
        """Submit a pairing code to the signalling server."""
        self.send_message({
            'type': 'submit-pairing-code',
            'code': code,
        })

    def send_join_group_lobby(self, code: str):
        """Join a group lobby by code."""
        self.send_message({
            'type': 'join-group-lobby',
            'code': code,
        })

    def send_leave_group_lobby(self):
        """Leave the current group lobby."""
        self.send_message({'type': 'leave-group-lobby'})

    def send_disconnect(self):
        """Notify server of intentional disconnect."""
        self.send_message({'type': 'sub-disconnect'})

    def disconnect(self):
        """Stop the signalling connection."""
        self._running = False
        if self._ws and self._loop:
            asyncio.run_coroutine_threadsafe(self._ws.close(), self._loop)
        if self._thread:
            self._thread.join(timeout=3)

    @staticmethod
    def register(username: str) -> dict | None:
        """
        Register a new sub username with the signalling server.
        Returns {'token': ..., 'username': ...} or None on failure.
        """
        import urllib.request
        import urllib.error

        data = json.dumps({
            'username': username,
            'publicKey': username,  # server does not use this field for auth
            'type': 'sub',
        }).encode()

        req = urllib.request.Request(
            REGISTER_URL,
            data=data,
            headers={'Content-Type': 'application/json'},
        )

        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                return json.loads(resp.read())
        except (urllib.error.URLError, json.JSONDecodeError) as e:
            print(f'[Signalling] Registration failed: {e}')
            return None
