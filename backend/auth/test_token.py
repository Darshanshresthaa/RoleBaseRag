""" Test token creation  just a rough file to test JWT token"""

import pprint
from backend.auth.token import create_access_token,decode_access_token

token = create_access_token(user_id=1)

print("Generated Token")
pprint.pprint(token)

print("=="*20)

decoded_value = decode_access_token(token=token)


print("Decoded Value")
pprint.pprint(decoded_value)