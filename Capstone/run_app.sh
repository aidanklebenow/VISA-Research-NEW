#!/usr/bin/env bash
set +x
set -e
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

if [[ "${CAPSTONE_SKIP_LOCAL_ENV:-0}" != 1 && -f .env ]]; then
    set -a
    source .env
    set +a
fi

python="$HOME/.venvs/capstone/bin/python"
if [[ ! -x "$python" ]]; then
    printf '%s\n' 'Set up ~/.venvs/capstone using the README before launching.' >&2
    exit 1
fi

if [[ -z "${SSL_CERT_FILE:-}" ]]; then
    SSL_CERT_FILE="$("$python" -m certifi)"
    export SSL_CERT_FILE
fi

exec "$python" -m streamlit run app.py "$@"
