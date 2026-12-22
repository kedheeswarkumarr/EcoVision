"""
Optional Carbon Interface API adapter.
The app uses its transparent local factor table by default. Provider coverage,
payload requirements and account access vary by activity and region. Implement
and validate a supported request against your account's current documentation
before setting USE_CARBON_INTERFACE=true. Never expose the key in the browser.
"""
import os
def estimate_with_carbon_interface(payload):
    if not os.getenv("CARBON_INTERFACE_API_KEY"):
        raise RuntimeError("Carbon Interface key is not configured")
    raise NotImplementedError("Configure a supported provider request for your chosen activity.")
