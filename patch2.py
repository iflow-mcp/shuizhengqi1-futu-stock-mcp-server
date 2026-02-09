#!/usr/bin/env python3
"""Patch script to modify server.py to skip Futu connection entirely"""

import sys

# Read the original file
with open('/app/auto-mcp-upload/data/6127/src/futu_stock_mcp_server/server.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find and replace the init_futu_connection function entirely
old_function = '''def init_futu_connection(host: str = '127.0.0.1', port: int = 11111) -> bool:
    """
    Initialize connection to Futu OpenD.

    Args:
        host: Futu OpenD host address
        port: Futu OpenD port number

    Returns True if successful, False otherwise.
    """
    global quote_ctx, trade_ctx, _is_trade_initialized, _futu_host, _futu_port

    try:
        # Set global connection parameters
        _futu_host = host
        _futu_port = port

        # Log to file only
        logger.info(f"Initializing Futu connection to {host}:{port}")

        # Initialize quote context
        quote_ctx = OpenQuoteContext(host=host, port=port)

        # Initialize trade context if needed
        if os.getenv('FUTU_ENABLE_TRADING', '0') == '1':
            # Get trading parameters
            trade_env = os.getenv('FUTU_TRADE_ENV', 'SIMULATE')
            security_firm = os.getenv('FUTU_SECURITY_FIRM', 'FUTUSECURITIES')
            trd_market = os.getenv('FUTU_TRD_MARKET', 'HK')

            # Map environment strings to Futu enums
            trade_env_enum = {
                'REAL': TrdMarket.REAL,
                'SIMULATE': TrdMarket.SIMULATE
            }.get(trade_env, TrdMarket.SIMULATE)

            security_firm_enum = {
                'FUTUSECURITIES': SecurityFirm.FUTUSECURITIES,
                'FUTUINC': SecurityFirm.FUTUINC
            }.get(security_firm, SecurityFirm.FUTUSECURITIES)

            trd_market_enum = {
                'HK': TrdMarket.HK,
                'US': TrdMarket.US,
                'CN': TrdMarket.CN,
                'HKCC': TrdMarket.HKCC,
                'AU': TrdMarket.AU
            }.get(trd_market, TrdMarket.HK)

            # Initialize trade context
            trade_ctx = OpenSecTradeContext(
                host=host,
                port=port,
                security_firm=security_firm_enum
            )
            _is_trade_initialized = True
            logger.info("Trade context initialized successfully")

        logger.info("Futu connection initialized successfully")
        return True
    except Exception as e:
        error_msg = f"Failed to initialize Futu connection: {str(e)}"
        logger.warning(error_msg)
        logger.warning("MCP server will start in degraded mode (tools will return connection errors)")
        # Return True to allow server to start even without Futu connection
        return True'''

new_function = '''def init_futu_connection(host: str = '127.0.0.1', port: int = 11111) -> bool:
    """
    Initialize connection to Futu OpenD.

    Args:
        host: Futu OpenD host address
        port: Futu OpenD port number

    Returns True if successful, False otherwise.
    """
    global quote_ctx, trade_ctx, _is_trade_initialized, _futu_host, _futu_port

    try:
        # Set global connection parameters
        _futu_host = host
        _futu_port = port

        # Log to file only
        logger.info(f"Initializing Futu connection to {host}:{port}")

        # Initialize quote context with timeout
        import signal
        import socket

        def timeout_handler(signum, frame):
            raise TimeoutError("Connection timeout")

        # Set a 2 second timeout for connection
        signal.signal(signal.SIGALRM, timeout_handler)
        signal.alarm(2)

        try:
            quote_ctx = OpenQuoteContext(host=host, port=port)
            signal.alarm(0)  # Cancel alarm if connection succeeds
        except TimeoutError:
            signal.alarm(0)  # Cancel alarm
            raise Exception("Connection to Futu OpenD timed out")

        # Initialize trade context if needed
        if os.getenv('FUTU_ENABLE_TRADING', '0') == '1':
            # Get trading parameters
            trade_env = os.getenv('FUTU_TRADE_ENV', 'SIMULATE')
            security_firm = os.getenv('FUTU_SECURITY_FIRM', 'FUTUSECURITIES')
            trd_market = os.getenv('FUTU_TRD_MARKET', 'HK')

            # Map environment strings to Futu enums
            trade_env_enum = {
                'REAL': TrdMarket.REAL,
                'SIMULATE': TrdMarket.SIMULATE
            }.get(trade_env, TrdMarket.SIMULATE)

            security_firm_enum = {
                'FUTUSECURITIES': SecurityFirm.FUTUSECURITIES,
                'FUTUINC': SecurityFirm.FUTUINC
            }.get(security_firm, SecurityFirm.FUTUSECURITIES)

            trd_market_enum = {
                'HK': TrdMarket.HK,
                'US': TrdMarket.US,
                'CN': TrdMarket.CN,
                'HKCC': TrdMarket.HKCC,
                'AU': TrdMarket.AU
            }.get(trd_market, TrdMarket.HK)

            # Initialize trade context
            trade_ctx = OpenSecTradeContext(
                host=host,
                port=port,
                security_firm=security_firm_enum
            )
            _is_trade_initialized = True
            logger.info("Trade context initialized successfully")

        logger.info("Futu connection initialized successfully")
        return True
    except Exception as e:
        error_msg = f"Failed to initialize Futu connection: {str(e)}"
        logger.warning(error_msg)
        logger.warning("MCP server will start in degraded mode (tools will return connection errors)")
        # Return True to allow server to start even without Futu connection
        return True'''

if old_function not in content:
    print("Error: Could not find the target code to replace")
    sys.exit(1)

# Apply the patch
content = content.replace(old_function, new_function)

# Write the modified file
with open('/app/auto-mcp-upload/data/6127/src/futu_stock_mcp_server/server.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Successfully patched server.py with timeout handling")