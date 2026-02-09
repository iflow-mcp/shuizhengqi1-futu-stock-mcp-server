#!/usr/bin/env python3
"""Add timeout to OpenQuoteContext initialization"""

with open('/app/auto-mcp-upload/data/6127/src/futu_stock_mcp_server/server.py', 'r') as f:
    lines = f.readlines()

# Find line 581 (0-indexed: 580)
# Original: quote_ctx = OpenQuoteContext(host=host, port=port)
if 'quote_ctx = OpenQuoteContext(host=host, port=port)' in lines[580]:
    # Replace with timeout version
    lines[580] = '        # Initialize quote context with 3 second timeout\n'
    lines.insert(581, '        from threading import Timer\n')
    lines.insert(582, '        def timeout_handler():\n')
    lines.insert(583, '            raise TimeoutError("Connection timeout to Futu OpenD")\n')
    lines.insert(584, '        timer = Timer(3.0, timeout_handler)\n')
    lines.insert(585, '        timer.start()\n')
    lines.insert(586, '        try:\n')
    lines.insert(587, '            quote_ctx = OpenQuoteContext(host=host, port=port)\n')
    lines.insert(588, '        finally:\n')
    lines.insert(589, '            timer.cancel()\n')

    with open('/app/auto-mcp-upload/data/6127/src/futu_stock_mcp_server/server.py', 'w') as f:
        f.writelines(lines)
    print("Successfully added timeout handling")
else:
    print("Error: Could not find the target line")
    print(f"Line 580: {lines[580].strip()}")