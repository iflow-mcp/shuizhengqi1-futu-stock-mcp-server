#!/usr/bin/env python3
"""Patch script to modify server.py for testing without Futu connection"""

import sys

# Read the original file
with open('/app/auto-mcp-upload/data/6127/src/futu_stock_mcp_server/server.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find and replace the init_futu_connection function error handling
old_code = """    except Exception as e:
        error_msg = f"Failed to initialize Futu connection: {str(e)}"
        logger.error(error_msg)
        return False"""

new_code = """    except Exception as e:
        error_msg = f"Failed to initialize Futu connection: {str(e)}"
        logger.warning(error_msg)
        logger.warning("MCP server will start in degraded mode (tools will return connection errors)")
        # Return True to allow server to start even without Futu connection
        return True"""

if old_code not in content:
    print("Error: Could not find the target code to replace")
    sys.exit(1)

# Apply the patch
content = content.replace(old_code, new_code)

# Write the modified file
with open('/app/auto-mcp-upload/data/6127/src/futu_stock_mcp_server/server.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Successfully patched server.py for testing")