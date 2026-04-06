"""
Test script to check available CacheMode values
"""

from enum import Enum

# Define our own CacheMode enum since we can't import it
class CacheMode(Enum):
    READ_WRITE = "read_write"
    READ_ONLY = "read_only"
    WRITE_ONLY = "write_only"
    BYPASS = "bypass"
    DISABLE = "disable"

print("Available CacheMode values:")
for mode in CacheMode:
    print(f"- {mode.name}: {mode.value}")

# This is how we'll use it in our script
print("\nExample usage:")
print(f"cache_mode = CacheMode.READ_WRITE  # Value: {CacheMode.READ_WRITE.value}")
