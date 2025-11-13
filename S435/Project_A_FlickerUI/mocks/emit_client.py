import httpx
import time
import json

def emit(server_url, events, latency_ms=30, jitter_ms=5, drop_rate=0.0):
    payload = {
        'events': events,
        'latency_ms': latency_ms,
        'jitter_ms': jitter_ms,
        'drop_rate': drop_rate
    }
    res = httpx.post(server_url + '/mock/emit', json=payload)
    print(res.text)

if __name__ == '__main__':
    import sys
    if len(sys.argv) < 2:
        print('usage: emit_client.py http://localhost:8000')
    else:
        events = [
            {'action': 'cursor_move', 'user': 'alice', 'pos': 15},
            {'action': 'edit_start', 'user': 'alice', 'pos': 15},
            {'action': 'cursor_move', 'user': 'alice', 'pos': 20},
            {'action': 'edit_end', 'user': 'alice', 'pos': 20}
        ]
        emit(sys.argv[1], events)
