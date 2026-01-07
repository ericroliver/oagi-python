# Deploying to Remote Container on proto.dpsol.com

## Version Information
This deployment contains version **0.13.1** with the wait action fix.

## Step 1: Build the Wheel Package Locally
```bash
cd /Users/eo/code/oagi-python

# Install build tools if not already installed
pip install build

# Build the wheel (creates oagi_core-0.13.1-py3-none-any.whl)
python -m build --wheel

# Verify the version
ls -la dist/oagi_core-0.13.1-py3-none-any.whl
```

## Step 2: Copy Wheel to Remote Host
```bash
# Copy the wheel file to the remote server
scp dist/oagi_core-*.whl proto.dpsol.com:/tmp/

# Or if you need to specify a user:
scp dist/oagi_core-*.whl user@proto.dpsol.com:/tmp/
```

## Step 3: Install in Remote Container

### Option A: Install in Running Container via SSH (Recommended)
```bash
# SSH into the remote host and install in the container
ssh proto.dpsol.com

# On the remote host, find your container
docker ps

# Copy wheel into container
docker cp /tmp/oagi_core-0.13.1-py3-none-any.whl <container-name>:/tmp/

# IMPORTANT: Uninstall old version first, then install new one
docker exec <container-name> bash -c "pip3 uninstall -y oagi-core && \
                                       pip3 install --break-system-packages --no-cache-dir /tmp/oagi_core-0.13.1-py3-none-any.whl && \
                                       rm /tmp/oagi_core-0.13.1-py3-none-any.whl"

# Clean up on host
rm /tmp/oagi_core-0.13.1-py3-none-any.whl

# Verify the version
docker exec <container-name> oagi version
```

### Option B: One-liner from Local Machine
```bash
# Build, copy, and install in one command sequence
cd /Users/eo/code/oagi-python && \
python -m build --wheel && \
WHEEL_FILE=$(ls dist/oagi_core-0.13.1-py3-none-any.whl) && \
scp "$WHEEL_FILE" proto.dpsol.com:/tmp/ && \
ssh proto.dpsol.com "docker cp /tmp/oagi_core-0.13.1-py3-none-any.whl <container-name>:/tmp/ && \
                      docker exec <container-name> bash -c 'pip3 uninstall -y oagi-core && pip3 install --break-system-packages --no-cache-dir /tmp/oagi_core-0.13.1-py3-none-any.whl' && \
                      docker exec <container-name> rm /tmp/oagi_core-0.13.1-py3-none-any.whl && \
                      rm /tmp/oagi_core-0.13.1-py3-none-any.whl && \
                      docker exec <container-name> oagi version"
```

### Option C: Using Docker Context (if configured)
```bash
# If you have a docker context set up for the remote host
docker context create proto --docker "host=ssh://proto.dpsol.com"
docker context use proto

# Then copy and install
WHEEL_FILE=$(ls dist/oagi_core-*.whl | tail -n 1)
docker cp "$WHEEL_FILE" <container-name>:/tmp/
docker exec <container-name> pip3 install --break-system-packages --force-reinstall /tmp/$(basename $WHEEL_FILE)
docker exec <container-name> rm /tmp/$(basename $WHEEL_FILE)

# Switch back to local context
docker context use default
```

## Step 4: Verify the Fix
```bash
ssh proto.dpsol.com "docker exec <container-name> python3 -c '
from oagi.types import Action, ActionType
import time
from unittest.mock import patch

# Test that wait action uses the argument
print(\"Testing wait action...\")
with patch(\"time.sleep\") as mock_sleep:
    from oagi.handler.pyautogui_action_handler import PyautoguiActionHandler
    handler = PyautoguiActionHandler()
    action = Action(type=ActionType.WAIT, argument=\"15000\", count=1)
    handler([action])
    
    called_with = mock_sleep.call_args[0][0]
    if called_with == 15.0:
        print(f\"✓ Wait action fix verified! Slept for {called_with} seconds\")
    else:
        print(f\"✗ Wait action NOT fixed. Slept for {called_with} seconds instead of 15.0\")
'"
```

## Step 5: Restart Container (if needed)
```bash
# If the changes don't take effect, restart the container
ssh proto.dpsol.com "docker restart <container-name>"
```

## Troubleshooting

### If container name is unknown:
```bash
ssh proto.dpsol.com "docker ps --format '{{.Names}}\t{{.Image}}'"
```

### If you need to check current oagi version:
```bash
ssh proto.dpsol.com "docker exec <container-name> pip3 show oagi-core"
```

### If installation fails due to permissions:
```bash
# Try without --break-system-packages flag
ssh proto.dpsol.com "docker exec <container-name> pip3 install --force-reinstall /tmp/oagi_core-*.whl"
```
