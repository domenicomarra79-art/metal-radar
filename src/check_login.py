"""Check the Spotify credentials only: no playlist access, no secret values printed."""
import hashlib
import os
import re
import sys

import requests

TOKEN_URL = 'https://accounts.spotify.com/api/token'


def describe(name):
    """Print yes/no facts about a secret's shape and return it stripped."""
    raw = os.environ.get(name, '')
    value = raw.strip().strip('"\'').strip()
    print(f'{name}: present={bool(raw)} stray_spaces_or_quotes={raw != value}')
    return raw, value


def request_token(client_id, client_secret, data):
    response = requests.post(TOKEN_URL, auth=(client_id, client_secret), data=data, timeout=30)
    try:
        payload = response.json()
    except ValueError:
        payload = {}
    detail = '' if response.ok else f"{payload.get('error')}: {payload.get('error_description')}"
    return response.ok, f'HTTP {response.status_code} {detail}'.strip()


def main():
    raw_id, client_id = describe('SPOTIFY_CLIENT_ID')
    raw_secret, client_secret = describe('SPOTIFY_CLIENT_SECRET')
    raw_refresh, _ = describe('SPOTIFY_REFRESH_TOKEN')
    for name, value in (('SPOTIFY_CLIENT_ID', client_id), ('SPOTIFY_CLIENT_SECRET', client_secret)):
        print(f'{name}: expected_format={bool(re.fullmatch(r"[0-9a-f]{32}", value))}')
    print(f'id_and_secret_are_identical={client_id == client_secret}')

    expected = os.environ.get('EXPECTED_CLIENT_ID_SHA256', '').strip()
    if expected:
        def matches(value):
            return hashlib.sha256(value.encode()).hexdigest() == expected
        print(f'client_id_is_the_expected_app={matches(client_id)}')
        print(f'client_id_pasted_in_secret_field={matches(client_secret)}')

    app_ok, detail = request_token(raw_id, raw_secret, {'grant_type': 'client_credentials'})
    print(f'App login (as stored): {detail}')
    if not app_ok and (raw_id, raw_secret) != (client_id, client_secret):
        print('App login (cleaned): ' + request_token(
            client_id, client_secret, {'grant_type': 'client_credentials'})[1])
    refresh_ok, detail = request_token(
        raw_id, raw_secret, {'grant_type': 'refresh_token', 'refresh_token': raw_refresh})
    print(f'Refresh token: {detail}')
    return 0 if app_ok and refresh_ok else 1


if __name__ == '__main__':
    sys.exit(main())
