"""Check authentication, identity, quotas, and available devices.

Requires: pip install -r qnexus/requirements.txt
First run of qnx.login() opens a browser for verification; tokens are then
cached in ~/.qnx/auth so later runs are non-interactive.
"""

import qnexus as qnx
from qnexus.models import IssuerEnum

# --- Authentication -------------------------------------------------------
if not qnx.auth.is_logged_in():
    qnx.login()  # prints a URL + code; complete in browser

me = qnx.users.get_self()
print(f"Logged in as: {me.display_name}  (id={me.id})")
print(f"Refresh token expires in {qnx.auth.get_token_expiry() / 86400:.1f} days")

# --- Quotas (free-tier usage meters; HQC balances live in the web UI) -----
print("\nQuotas:")
print(qnx.quotas.get_all().df().to_string())

# --- Devices --------------------------------------------------------------
# Quantinuum systems: device_name suffix determines billing!
#   H2-1 (hardware, HQC) | H2-1E (emulator, HQC-equiv) | H2-1SC (checker, free)
devices = qnx.devices.get_all(issuers=[IssuerEnum.QUANTINUUM, IssuerEnum.QULACS])
df = devices.df()
print("\nQuantinuum + Qulacs devices:")
print(df[["backend_name", "device_name", "nexus_hosted"]].to_string())

syntax_checkers = sorted(
    n for n in df["device_name"].dropna() if n.endswith("SC")
)
print(f"\nFree syntax checkers on this account: {syntax_checkers}")
