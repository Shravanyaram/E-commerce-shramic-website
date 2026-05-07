import redis

print("Connecting...")

r = redis.Redis(
    host='localhost',
    port=6379,
    socket_connect_timeout=5
)

try:
    print("Ping:", r.ping())
except Exception as e:
    print("Error:", e)