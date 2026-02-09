#!/usr/bin/env python3
"""Use signal for timeout"""

with open('/app/auto-mcp-upload/data/6127/src/futu_stock_mcp_server/server.py', 'r') as f:
    lines = f.readlines()

# Find the timeout code and replace it
new_code = '''        # Initialize quote context with signal-based timeout
        import signal

        def timeout_handler(signum, frame):
            raise TimeoutError("Connection timeout to Futu OpenD")

        # Set old signal handler
        old_handler = signal.signal(signal.SIGALRM, timeout_handler)

        try:
            # Set 3 second timeout
            signal.alarm(3)
            quote_ctx = OpenQuoteContext(host=host, port=port)
            signal.alarm(0)  # Cancel alarm
        finally:
            # Restore old signal handler
            signal.signal(signal.SIGALRM, old_handler)'''

# Find the timeout block
start_idx = None
end_idx = None
for i, line in enumerate(lines):
    if 'from threading import Timer' in line:
        start_idx = i
    if start_idx and 'timer.cancel()' in line:
        end_idx = i + 1
        break

if start_idx and end_idx:
    # Replace the old timeout code
    lines[start_idx:end_idx] = [new_code + '\n']

    with open('/app/auto-mcp-upload/data/6127/src/futu_stock_mcp_server/server.py', 'w') as f:
        f.writelines(lines)
    print("Successfully replaced timeout handling with signal")
else:
    print("Error: Could not find timeout code to replace")